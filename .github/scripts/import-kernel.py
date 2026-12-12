#!/usr/bin/env python3
"""
Import linux-nabu package dynamically from Kumar-Jy/linux Release or CI Artifact.
"""
import argparse
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime

def parse_args():
    parser = argparse.ArgumentParser(description="Import linux-nabu package from Release or CI Artifact")
    parser.add_argument("--pkgver", default="latest", help="Target kernel pkgver (e.g. 7.3.1, 7.3, or 'latest')")
    parser.add_argument("--pkgbase", choices=("linux-nabu", "linux-nabu-rc"), default="linux-nabu", help="Expected package track; never rename stable binaries into RC packages")
    parser.add_argument("--pkgrel", type=int, default=0, help="Target pkgrel if new version (default: 0)")
    parser.add_argument("--repo", default="Kumar-Jy/linux", help="Upstream kernel repository")
    parser.add_argument("--branch", default="nabu/7.3.y", help="Upstream branch for CI runs")
    parser.add_argument("--db-url", default="https://github.com/Kumar-Jy/nabu-pkgs/releases/download/repo/nabu.db.tar.gz", help="Pacman database URL")
    parser.add_argument("--output-dir", required=True, help="Directory to save final packages")
    return parser.parse_args()

def get_headers():
    headers = {"User-Agent": "nabu-pkgs-ci/2.0"}
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers

def parse_iso_time(ts_str):
    try:
        return datetime.fromisoformat(ts_str.replace("Z", "+00:00")).timestamp()
    except Exception:
        return 0.0

def find_candidate(repo, branch, pkgver):
    headers = get_headers()
    is_latest = not pkgver or pkgver.lower() == "latest"

    # 1. Query GitHub Releases
    release_cand = None
    try:
        url = f"https://api.github.com/repos/{repo}/releases?per_page=30"
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req) as resp:
            releases = json.loads(resp.read().decode())
        for r in releases:
            if r.get("draft"):
                continue
            tag = r.get("tag_name", "")
            if not is_latest and pkgver not in tag:
                continue
            for a in r.get("assets", []):
                name = a.get("name", "")
                if "arch" in name and (is_latest or pkgver in name or "linux-nabu" in name) and name.endswith(".zip"):
                    release_cand = {
                        "type": "release",
                        "tag": tag,
                        "timestamp": parse_iso_time(a.get("updated_at") or a.get("created_at") or r.get("published_at", "")),
                        "date_str": a.get("updated_at") or a.get("created_at") or r.get("published_at", ""),
                        "download_url": a.get("browser_download_url"),
                        "name": name,
                    }
                    break
            if release_cand:
                break
    except Exception as e:
        print(f"Notice: Release search returned: {e}")

    # 2. Query GitHub Actions Artifacts
    artifact_cand = None
    try:
        runs_url = f"https://api.github.com/repos/{repo}/actions/runs?status=success&per_page=20"
        if branch:
            runs_url += f"&branch={urllib.parse.quote(branch, safe='')}"
        req = urllib.request.Request(runs_url, headers=headers)
        with urllib.request.urlopen(req) as resp:
            runs = json.loads(resp.read().decode()).get("workflow_runs", [])
        for run in runs:
            art_url = run.get("artifacts_url")
            if not art_url:
                continue
            art_req = urllib.request.Request(art_url, headers=headers)
            with urllib.request.urlopen(art_req) as resp2:
                arts = json.loads(resp2.read().decode()).get("artifacts", [])
            for a in arts:
                aname = a.get("name", "")
                if "arch" in aname and (is_latest or pkgver in aname or "linux-nabu" in aname):
                    artifact_cand = {
                        "type": "artifact",
                        "run_id": run.get("id"),
                        "artifact_id": a.get("id"),
                        "artifact_name": aname,
                        "timestamp": parse_iso_time(run.get("created_at", "")),
                        "date_str": run.get("created_at", ""),
                        "download_url": a.get("archive_download_url"),
                    }
                    break
            if artifact_cand:
                break
    except Exception as e:
        print(f"Notice: Action runs search returned: {e}")

    # 3. Select newest candidate
    if release_cand and artifact_cand:
        # Prefer official releases if matching requested version or newer/equal.
        # Release assets are hosted on GitHub Releases CDN and do not suffer from cross-repository CI token 401 errors.
        if is_latest or release_cand["tag"].lstrip("v").startswith(pkgver) or release_cand["timestamp"] >= artifact_cand["timestamp"]:
            print(f"Found both Release and Artifact. Preferring official Release ({release_cand['tag']}, date: {release_cand['date_str']})")
            return release_cand
        else:
            print(f"Found both Release and Artifact. Picking newer Artifact ({artifact_cand['date_str']} vs {release_cand['date_str']})")
            artifact_cand["fallback_release"] = release_cand
            return artifact_cand
    elif release_cand:
        print(f"Picking Release candidate ({release_cand['tag']}, date: {release_cand['date_str']})")
        return release_cand
    elif artifact_cand:
        print(f"Picking Action Artifact candidate ({artifact_cand['artifact_name']}, run: {artifact_cand['run_id']}, date: {artifact_cand['date_str']})")
        return artifact_cand
    else:
        print(f"ERROR: No release or action artifact found for version '{pkgver}' in {repo}")
        sys.exit(1)

def download_candidate(cand, dest_dir, branch, repo="Kumar-Jy/linux"):
    os.makedirs(dest_dir, exist_ok=True)
    zip_dest = os.path.join(dest_dir, "kernel.zip")

    if cand["type"] == "release":
        download_url = cand.get("download_url")
        print(f"Downloading release asset from: {download_url}")
        res = subprocess.run(["curl", "-fSL", "-o", zip_dest, download_url], capture_output=True, text=True)
        if res.returncode == 0 and os.path.exists(zip_dest) and os.path.getsize(zip_dest) > 0:
            print("Downloaded release asset via curl.")
        else:
            print("curl fallback to urllib streaming...")
            req = urllib.request.Request(download_url, headers={"User-Agent": "nabu-pkgs-ci/2.0"})
            with urllib.request.urlopen(req) as resp, open(zip_dest, "wb") as out:
                shutil.copyfileobj(resp, out)
    else:
        # Artifact download
        downloaded = False
        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        if token:
            try:
                print("Attempting artifact download via GitHub API...")
                req = urllib.request.Request(cand["download_url"], headers={"Authorization": f"Bearer {token}", "User-Agent": "nabu-pkgs-ci/2.0"})
                with urllib.request.urlopen(req) as resp, open(zip_dest, "wb") as out:
                    shutil.copyfileobj(resp, out)
                downloaded = True
                print("Downloaded artifact via GitHub API.")
            except Exception as e:
                print(f"GitHub API download failed: {e}")

        if not downloaded:
            # Fallback 1: gh CLI
            try:
                print("Attempting artifact download via gh CLI...")
                cmd = ["gh", "run", "download", str(cand["run_id"]), "--repo", repo, "--name", cand["artifact_name"], "--dir", dest_dir]
                res = subprocess.run(cmd, capture_output=True, text=True)
                if res.returncode == 0:
                    print("Downloaded artifact via gh CLI.")
                    files = os.listdir(dest_dir)
                    zips = [f for f in files if f.endswith(".zip")]
                    if zips:
                        zip_dest = os.path.join(dest_dir, zips[0])
                        downloaded = True
                    elif any(f.endswith((".pkg.tar.xz", ".pkg.tar.zst")) for f in files):
                        downloaded = True
                else:
                    print(f"gh CLI download failed: {res.stderr.strip()}")
            except Exception as e:
                print(f"gh CLI not available: {e}")

        if not downloaded:
            # Fallback 2: nightly.link blob extraction
            try:
                print("Attempting artifact download via nightly.link...")
                target_branch = branch or "nabu/7.3.y"
                page_url = f"https://nightly.link/{repo}/workflows/pkgbuild/{urllib.parse.quote(target_branch, safe='')}/{cand['artifact_name']}"
                req = urllib.request.Request(page_url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req) as resp:
                    html = resp.read().decode("utf-8", errors="ignore")
                m = re.search(r'href=\"(https://[^\"]+blob\.core\.windows\.net[^\"]+)\"', html)
                if m:
                    blob_url = m.group(1).replace("&amp;", "&")
                    with urllib.request.urlopen(blob_url) as resp, open(zip_dest, "wb") as out:
                        shutil.copyfileobj(resp, out)
                    downloaded = True
                    print("Downloaded artifact via nightly.link blob URL.")
            except Exception as e:
                print(f"nightly.link download failed: {e}")

        if not downloaded and "fallback_release" in cand:
            print("Artifact download failed through all methods; falling back to official release...")
            fb = cand["fallback_release"]
            fb_url = fb.get("download_url")
            print(f"Downloading release asset from: {fb_url}")
            res = subprocess.run(["curl", "-fSL", "-o", zip_dest, fb_url], capture_output=True, text=True)
            if res.returncode == 0 and os.path.exists(zip_dest) and os.path.getsize(zip_dest) > 0:
                print("Downloaded fallback release asset via curl.")
                downloaded = True

        if not downloaded:
            print("ERROR: Failed to download candidate artifact through all methods.")
            sys.exit(1)

    if os.path.exists(zip_dest):
        print(f"Extracting {zip_dest}...")
        with zipfile.ZipFile(zip_dest) as zf:
            zf.extractall(dest_dir)
        os.remove(zip_dest)

def inspect_package(pkg_path):
    digest = hashlib.sha256()
    with open(pkg_path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    # Ubuntu's Python tarfile lacks zstd support; bsdtar handles both formats.
    metadata = subprocess.check_output(["bsdtar", "-xOf", pkg_path, ".PKGINFO"], text=True)
    info = {"sha256": digest.hexdigest()}
    for line in metadata.splitlines():
        if " = " not in line:
            continue
        k, v = line.split(" = ", 1)
        if k in ("pkgname", "pkgver"):
            info[k] = v
        elif k == "builddate":
            info[k] = int(v)
        elif k in ("provides", "replaces", "conflict"):
            info.setdefault(k, []).append(v)
    return info

def validate_packages(pkg_paths, pkgbase, pkgver):
    """Reject the wrong track/version before anything reaches the repository."""
    expected = {pkgbase, f"{pkgbase}-headers"}
    allowed = expected | ({"linux-nabu-uki"} if pkgbase == "linux-nabu" else set())
    packages = {}
    versions = set()
    for path in pkg_paths:
        info = inspect_package(path)
        name = info.get("pkgname", "")
        version = info.get("pkgver", "")
        if name not in allowed or name in packages:
            raise ValueError(f"Unexpected or duplicate package {name!r}; expected track {pkgbase}")
        if pkgver and pkgver != "latest" and not re.match(r"^" + re.escape(pkgver) + r"(?:[.\-]|$)", version):
            raise ValueError(f"Package {name} version {version!r} does not match {pkgver}")
        if pkgbase == "linux-nabu-rc" and not re.search(r"(?:[.\-])rc\d", version):
            raise ValueError(f"RC track requires a release candidate, got {version!r}")
        if pkgbase == "linux-nabu-rc":
            stable_name = "linux-nabu" if name == pkgbase else "linux-nabu-headers"
            conflicts = {re.split(r"[<>=]", value)[0] for value in info.get("conflict", [])}
            aliases = {re.split(r"[<>=]", value)[0] for key in ("provides", "replaces") for value in info.get(key, [])}
            if stable_name not in conflicts or aliases & {"linux-nabu", "linux-nabu-headers"}:
                raise ValueError(f"Unsafe RC metadata for {name}: must conflict with, not provide/replace stable")
        packages[name] = (path, info)
        versions.add(version)
    if not expected.issubset(packages) or len(versions) != 1:
        raise ValueError("Import requires matching kernel and headers packages")
    return packages

def version_key(ver):
    """Order Linux versions numerically, with RCs before their final release."""
    match = re.fullmatch(r"(.*?)(?:[.\-]rc(\d+))?", ver)
    base, rc = match.groups()
    release = tuple(
        (1, int(part)) if part.isdigit() else (0, part)
        for part in re.split(r"(\d+)", base)
        if part
    )
    return release, rc is None, int(rc) if rc is not None else 0

def get_existing_db_pkg(db_url, pkgname):
    try:
        req = urllib.request.Request(db_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req) as resp:
            db_bytes = resp.read()
        tf = tarfile.open(fileobj=io.BytesIO(db_bytes), mode="r:gz")
        best = None
        for m in tf.getmembers():
            if m.name.endswith("/desc") and m.name.startswith(f"{pkgname}-"):
                f = tf.extractfile(m)
                lines = f.read().decode("utf-8", errors="ignore").splitlines()
                entry = {}
                for i, line in enumerate(lines):
                    if line.startswith("%") and line.endswith("%") and i + 1 < len(lines):
                        k = line[1:-1]
                        entry[k] = lines[i+1]
                # Prefixes overlap: linux-nabu must not match headers or RC.
                if entry.get("NAME") != pkgname:
                    continue
                v = entry.get("VERSION", "")
                if "-" in v:
                    base_v, rel_v = v.rsplit("-", 1)
                else:
                    base_v, rel_v = v, "0"
                entry["base_ver"] = base_v
                try:
                    entry["rel_num"] = int(rel_v)
                except ValueError:
                    entry["rel_num"] = 0
                if best is None:
                    best = entry
                else:
                    if (version_key(base_v), entry["rel_num"]) > (version_key(best["base_ver"]), best["rel_num"]):
                        best = entry
        return best
    except Exception as e:
        print(f"Notice fetching db: {e}")
        return None

def main():
    args = parse_args()
    print(f"=== Checking kernel import for version filter '{args.pkgver}' ===")
    cand = find_candidate(args.repo, args.branch, args.pkgver)

    tmp_dir = tempfile.mkdtemp(prefix="kernel-import-")
    try:
        download_candidate(cand, tmp_dir, args.branch, args.repo)

        pkg_files = [f for f in os.listdir(tmp_dir) if f.endswith(".pkg.tar.xz") or f.endswith(".pkg.tar.zst")]
        if not pkg_files:
            print("ERROR: No .pkg.tar.* files found in downloaded archive.")
            sys.exit(1)

        print(f"Downloaded package files: {pkg_files}")

        packages = validate_packages(
            [os.path.join(tmp_dir, f) for f in pkg_files], args.pkgbase, args.pkgver
        )
        main_pkg_path, cand_info = packages[args.pkgbase]
        print(f"Candidate package: {cand_info}")

        existing_info = get_existing_db_pkg(args.db_url, args.pkgbase)
        print(f"Existing package in db: {existing_info}")

        cand_pkgver_full = cand_info.get("pkgver", "")
        if "-" in cand_pkgver_full:
            cand_base_ver, cand_rel_str = cand_pkgver_full.rsplit("-", 1)
            try:
                cand_rel = int(cand_rel_str)
            except ValueError:
                cand_rel = 0
        else:
            cand_base_ver = cand_pkgver_full
            cand_rel = 0

        is_new_build = False
        target_pkgrel = args.pkgrel if args.pkgrel > 0 else cand_rel

        if existing_info is None:
            print(f"No existing {args.pkgbase} in database. New build accepted.")
            is_new_build = True
            target_pkgrel = cand_rel
        elif version_key(cand_base_ver) < version_key(existing_info["base_ver"]):
            print(f"::notice::Ignoring older kernel {cand_base_ver}; repository already has {existing_info['base_ver']}.")
        elif cand_base_ver != existing_info.get("base_ver"):
            print(f"New base version detected ({cand_base_ver} vs existing {existing_info.get('base_ver')}). New build accepted.")
            is_new_build = True
            target_pkgrel = cand_rel
        else:
            # Same base version: verify build date and hash
            existing_sha256 = existing_info.get("SHA256SUM", "")
            existing_builddate = int(existing_info.get("BUILDDATE", 0))
            cand_sha256 = cand_info.get("sha256", "")
            cand_builddate = cand_info.get("builddate", 0)

            print(f"Comparing build date & hash for {cand_base_ver}:")
            print(f"  Existing db: sha256={existing_sha256}, builddate={existing_builddate}")
            print(f"  Candidate:   sha256={cand_sha256}, builddate={cand_builddate}")

            if cand_builddate < existing_builddate:
                print("::notice::Ignoring an older build of the same kernel version.")
            elif cand_sha256 == existing_sha256 and cand_builddate <= existing_builddate:
                print(f"::notice::Build verified: candidate SHA256 and build date match existing package in database ({existing_info.get('VERSION')}). No new build available. Skipping.")
                is_new_build = False
            else:
                is_new_build = True
                target_pkgrel = existing_info.get("rel_num", 0) + 1
                print(f"New build detected! Hash or build date differs from db. Auto-bumping pkgrel to {target_pkgrel}.")

        if not is_new_build:
            print("Nothing to build or update. Repository is up to date.")
            sys.exit(0)

        # Copy or repackage
        os.makedirs(args.output_dir, exist_ok=True)
        for f in pkg_files:
            src_path = os.path.join(tmp_dir, f)
            info = inspect_package(src_path)
            pkgname = info.get("pkgname", "")
            ext = ".pkg.tar.xz" if f.endswith(".pkg.tar.xz") else ".pkg.tar.zst"

            if target_pkgrel == cand_rel:
                dest_path = os.path.join(args.output_dir, f)
                print(f"Copying {f} as-is to {dest_path}...")
                shutil.copy2(src_path, dest_path)
            else:
                new_pkgver = f"{cand_base_ver}-{target_pkgrel}"
                new_filename = f"{pkgname}-{new_pkgver}-aarch64{ext}"
                dest_path = os.path.join(args.output_dir, new_filename)
                print(f"Repackaging {f} -> {dest_path} with pkgver={new_pkgver}...")

                repack_dir = tempfile.mkdtemp(prefix=f"repack-{pkgname}-")
                try:
                    subprocess.run(["bsdtar", "-xf", src_path, "-C", repack_dir], check=True)
                    pkginfo_path = os.path.join(repack_dir, ".PKGINFO")
                    if os.path.exists(pkginfo_path):
                        with open(pkginfo_path, "r") as pf:
                            c = pf.read()
                        c = re.sub(r"^pkgver = .*", f"pkgver = {new_pkgver}", c, flags=re.MULTILINE)
                        with open(pkginfo_path, "w") as pf:
                            pf.write(c)

                    buildinfo_path = os.path.join(repack_dir, ".BUILDINFO")
                    if os.path.exists(buildinfo_path):
                        with open(buildinfo_path, "r") as bf:
                            c = bf.read()
                        c = re.sub(r"^pkgver = .*", f"pkgver = {new_pkgver}", c, flags=re.MULTILINE)
                        with open(buildinfo_path, "w") as bf:
                            bf.write(c)

                    # Regenerate .MTREE
                    mtree_path = os.path.join(repack_dir, ".MTREE")
                    if os.path.exists(mtree_path):
                        os.remove(mtree_path)
                    entries = [e for e in os.listdir(repack_dir) if e != ".MTREE"]
                    subprocess.run(
                        ["bsdtar", "-czf", ".MTREE", "--format=mtree",
                         "--options=!all,use-set,type,uid,gid,mode,time,size,md5,sha256,link"] + entries,
                        cwd=repack_dir, check=True
                    )

                    tar_entries = [".PKGINFO"]
                    if os.path.exists(os.path.join(repack_dir, ".BUILDINFO")):
                        tar_entries.append(".BUILDINFO")
                    tar_entries.append(".MTREE")
                    tar_entries.extend([e for e in os.listdir(repack_dir) if e not in [".PKGINFO", ".BUILDINFO", ".MTREE"]])

                    if ext == ".pkg.tar.zst":
                        compress_cmd = ["zstd", "-T0", "-19", "-c"]
                    else:
                        compress_cmd = ["xz", "-T0", "-c"]

                    p1 = subprocess.Popen(["tar", "-cf", "-"] + tar_entries, cwd=repack_dir, stdout=subprocess.PIPE)
                    with open(dest_path, "wb") as out_f:
                        p2 = subprocess.Popen(compress_cmd, stdin=p1.stdout, stdout=out_f)
                        p1.stdout.close()
                        p2.communicate()
                        if p2.returncode != 0:
                            raise RuntimeError(f"Compression failed with exit code {p2.returncode}")
                finally:
                    shutil.rmtree(repack_dir, ignore_errors=True)

        print(f"Successfully processed packages for {cand_base_ver}-{target_pkgrel}:")
        for out_file in os.listdir(args.output_dir):
            out_p = os.path.join(args.output_dir, out_file)
            with open(out_p, "rb") as output:
                digest = hashlib.file_digest(output, "sha256").hexdigest()
            print(f"  {out_file} ({os.path.getsize(out_p)} bytes, sha256={digest})")

        # Export kernel version to GITHUB_OUTPUT if available
        github_output = os.environ.get("GITHUB_OUTPUT")
        if github_output and os.path.exists(github_output):
            with open(github_output, "a") as f:
                f.write(f"kernel_version={cand_base_ver}-{target_pkgrel}\n")
                f.write(f"kernel_tag={cand.get('tag', '')}\n")

    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

if __name__ == "__main__":
    main()
