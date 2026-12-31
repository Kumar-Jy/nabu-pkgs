#!/usr/bin/env python3
"""Offline checks for stable/RC kernel import boundaries."""
import importlib.util
import argparse
import contextlib
import io
from pathlib import Path
import subprocess
import shutil
import tarfile
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location(
    "import_kernel", Path(__file__).with_name("import-kernel.py")
)
kernel = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kernel)


def package(directory, name, version, extra="", compression="xz"):
    path = Path(directory) / f"{name}-{version}-aarch64.pkg.tar.{compression}"
    data = (
        f"pkgname = {name}\npkgver = {version}\nbuilddate = 123\n"
        f"pkgdesc = Test fixture\narch = aarch64\nsize = 0\n{extra}"
    ).encode()
    archive = io.BytesIO()
    with tarfile.open(fileobj=archive, mode="w") as tf:
        entry = tarfile.TarInfo(".PKGINFO")
        entry.size = len(data)
        tf.addfile(entry, io.BytesIO(data))
    if compression == "zst":
        path.write_bytes(subprocess.check_output(["zstd", "-q", "-c"], input=archive.getvalue()))
    else:
        import lzma
        path.write_bytes(lzma.compress(archive.getvalue()))
    return str(path)


class ImportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def pair(self, base="linux-nabu-rc", version="7.4.rc6-0", compression="xz"):
        rc = base == "linux-nabu-rc"
        return [
            package(self.tmp.name, base, version, "conflict = linux-nabu\n" if rc else "", compression),
            package(self.tmp.name, base + "-headers", version, "conflict = linux-nabu-headers\n" if rc else "", compression),
        ]

    def test_rc_xz_and_zstd(self):
        for compression in ("xz", "zst"):
            with self.subTest(compression=compression):
                result = kernel.validate_packages(self.pair(compression=compression), "linux-nabu-rc", "7.4")
                self.assertEqual(set(result), {"linux-nabu-rc", "linux-nabu-rc-headers"})

    def test_stable(self):
        kernel.validate_packages(self.pair("linux-nabu", "7.3.8-0"), "linux-nabu", "7.3")

    def test_old_stable_named_rc_artifacts_rejected(self):
        with self.assertRaises(ValueError):
            kernel.validate_packages(self.pair("linux-nabu"), "linux-nabu-rc", "7.4")

    def test_rc_cannot_enter_stable_track(self):
        with self.assertRaises(ValueError):
            kernel.validate_packages(self.pair(), "linux-nabu", "7.3")

    def test_wrong_series_rejected(self):
        with self.assertRaises(ValueError):
            kernel.validate_packages(self.pair(version="7.40.rc1-0"), "linux-nabu-rc", "7.4")

    def test_final_release_allowed_on_rc_track(self):
        pkgs = kernel.validate_packages(self.pair(version="7.4.0-1"), "linux-nabu-rc", "7.4")
        self.assertEqual(set(pkgs), {"linux-nabu-rc", "linux-nabu-rc-headers"})

    def test_missing_headers_rejected(self):
        with self.assertRaises(ValueError):
            kernel.validate_packages(self.pair()[:1], "linux-nabu-rc", "7.4")

    def test_mismatched_headers_rejected(self):
        paths = self.pair()
        paths[1] = self.pair(version="7.4.rc5-0")[1]
        with self.assertRaises(ValueError):
            kernel.validate_packages(paths, "linux-nabu-rc", "7.4")

    def test_unsafe_rc_aliases_rejected(self):
        for key in ("provides", "replaces"):
            paths = self.pair()
            paths[0] = package(self.tmp.name, "linux-nabu-rc", "7.4.rc6-0", f"conflict = linux-nabu\n{key} = linux-nabu\n")
            with self.subTest(key=key), self.assertRaises(ValueError):
                kernel.validate_packages(paths, "linux-nabu-rc", "7.4")

    def test_rc_requires_conflict(self):
        paths = self.pair()
        paths[0] = package(self.tmp.name, "linux-nabu-rc", "7.4.rc6-0")
        with self.assertRaises(ValueError):
            kernel.validate_packages(paths, "linux-nabu-rc", "7.4")

    def test_db_lookup_matches_exact_name(self):
        archive = io.BytesIO()
        with tarfile.open(fileobj=archive, mode="w:gz") as tf:
            for name, version in (("linux-nabu-rc", "7.4.rc6-0"), ("linux-nabu-headers", "7.3.8-0"), ("linux-nabu", "7.3.8-0")):
                data = f"%NAME%\n{name}\n\n%VERSION%\n{version}\n".encode()
                entry = tarfile.TarInfo(f"{name}-{version}/desc")
                entry.size = len(data)
                tf.addfile(entry, io.BytesIO(data))
        with patch.object(kernel.urllib.request, "urlopen", return_value=io.BytesIO(archive.getvalue())):
            result = kernel.get_existing_db_pkg("https://example.invalid/db", "linux-nabu")
        self.assertEqual(result["NAME"], "linux-nabu")
        self.assertEqual(result["VERSION"], "7.3.8-0")

    def test_db_lookup_numeric_version_order(self):
        archive = io.BytesIO()
        with tarfile.open(fileobj=archive, mode="w:gz") as tf:
            for version in ("7.4.rc6-0", "7.4.rc10-0", "7.4.rc9-0"):
                data = f"%NAME%\nlinux-nabu-rc\n\n%VERSION%\n{version}\n".encode()
                entry = tarfile.TarInfo(f"linux-nabu-rc-{version}/desc")
                entry.size = len(data)
                tf.addfile(entry, io.BytesIO(data))
        with patch.object(kernel.urllib.request, "urlopen", return_value=io.BytesIO(archive.getvalue())):
            result = kernel.get_existing_db_pkg("https://example.invalid/db", "linux-nabu-rc")
        self.assertEqual(result["VERSION"], "7.4.rc10-0")

    def test_kernel_version_order(self):
        for older, newer in (
            ("7.4.rc6", "7.4.rc10"),
            ("7.4.rc10", "7.4"),
            ("7.4.rc10", "7.4.0"),
            ("7.3.9", "7.3.10"),
            ("7.3.10", "7.4.rc1"),
            ("7.4.1", "7.5.rc1"),
        ):
            with self.subTest(older=older, newer=newer):
                self.assertLess(kernel.version_key(older), kernel.version_key(newer))

    def run_import(self, candidate, existing, builddate=100):
        root = Path(self.tmp.name)
        source = root / "source"
        output = root / "output"
        source.mkdir()
        for suffix in ("", "-headers"):
            package(source, "linux-nabu-rc" + suffix, candidate,
                    f"conflict = linux-nabu{suffix}\nbuilddate = {builddate}\n")
        args = argparse.Namespace(
            pkgver="7.4", pkgbase="linux-nabu-rc", pkgrel=0,
            repo="example/linux", branch="nabu/7.4.y",
            db_url="https://example.invalid/db", output_dir=str(output),
        )
        def download(candidate, destination, *unused):
            for path in source.iterdir():
                shutil.copy2(path, Path(destination) / path.name)
        with patch.object(kernel, "parse_args", return_value=args), \
                patch.object(kernel, "find_candidate", return_value={}), \
                patch.object(kernel, "download_candidate", side_effect=download), \
                patch.object(kernel, "get_existing_db_pkg", return_value=existing), \
                contextlib.redirect_stdout(io.StringIO()):
            try:
                kernel.main()
            except SystemExit as exc:
                self.assertEqual(exc.code, 0)
        return list(output.glob("*.pkg.tar.*"))

    def test_import_skips_older_kernel(self):
        existing = {"base_ver": "7.4.rc10", "rel_num": 0}
        self.assertEqual(self.run_import("7.4.rc6-0", existing), [])

    def test_import_skips_older_same_version_build(self):
        existing = {"base_ver": "7.4.rc6", "rel_num": 1,
                    "SHA256SUM": "different", "BUILDDATE": "200"}
        self.assertEqual(self.run_import("7.4.rc6-0", existing), [])

    def test_import_accepts_newer_kernel(self):
        existing = {"base_ver": "7.4.rc6", "rel_num": 0}
        files = self.run_import("7.4.rc10-0", existing)
        self.assertEqual(len(files), 2)
        self.assertTrue(all("7.4.rc10-0" in path.name for path in files))


if __name__ == "__main__":
    unittest.main()
