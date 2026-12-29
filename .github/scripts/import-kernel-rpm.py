#!/usr/bin/env python3
"""
Import linux-nabu Fedora .rpm packages dynamically from Kumar-Jy/linux releases
or CI artifacts.

Supports pinning to a specific workflow run/commit and verifying the exact
kernel release so separate kernel tracks such as 7.4 can never pick up the wrong kernel.
"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
import zipfile


def parse_args():
    parser = argparse.ArgumentParser(description="Import kernel .rpm packages for nabu Fedora repo")
    parser.add_argument("--repo", default="Kumar-Jy/linux", help="GitHub repository (owner/repo)")
    parser.add_argument("--branch", default="", help="Optional kernel branch for CI runs (e.g. nabu/7.3.y)")
    parser.add_argument("--pkgver", default="7.3", help="Version substring or 'latest' (default: 7.3)")
    parser.add_argument("--output-dir", required=True, help="Directory where .rpm files should be saved")
    parser.add_argument("--run-id", type=int, default=None, help="Pin to one GitHub Actions workflow run ID")
    parser.add_argument("--commit", default="", help="Require the workflow run head commit (full SHA)")
    parser.add_argument("--expect-kernel-release", default="", help="Require this exact kernel uname release (e.g. 7.4.0-krjy)")
    return parser.parse_args()


def get_headers():
    headers = {"User-Agent": "nabu-fedora-repo/1.0", "Accept": "application/vnd.github+json"}
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def parse_iso_time(ts_str):
    try:
        return datetime.datetime.fromisoformat(ts_str.replace("Z", "+00:00")).timestamp()
    except Exception:
        return 0.0


def api_get_json(url, headers):
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())


def track_package_name(pkgver):
    m = re.match(r"^(\d+)\.(\d+)", (pkgver or "").strip())
    if not m:
        return ""
    return f"linux-nabu-{m.group(1)}{m.group(2)}"


def artifact_matches(name, pkgver):
    if pkgver.lower() == "latest":
        return re.fullmatch(r"pkg-linux-nabu-\d+-.+-fedora", name) is not None
    track = track_package_name(pkgver)
    if track:
        return name.startswith(f"pkg-{track}-") and name.endswith("-fedora")
    return name.startswith("pkg-linux-nabu-") and name.endswith("-fedora")


def release_asset_matches(name, pkgver):
    if not name.endswith("-fedora.zip") or not name.startswith("linux-nabu-"):
        return False
    if pkgver.lower() == "latest":
        return True
    return name.startswith(f"linux-nabu-{pkgver}")


def make_artifact_candidate(repo, run, artifact):
    return {
        "type": "artifact",
        "run_id": run.get("id"),
        "head_sha": run.get("head_sha", ""),
        "artifact_id": artifact.get("id"),
        "artifact_name": artifact.get("name", ""),
        "timestamp": parse_iso_time(artifact.get("updated_at") or artifact.get("created_at") or run.get("created_at", "")),
        "date_str": artifact.get("updated_at") or artifact.get("created_at") or run.get("created_at", ""),
        "download_url": artifact.get("archive_download_url")
        or f"https://api.github.com/repos/{repo}/actions/artifacts/{artifact.get('id')}/zip",
    }


def find_pinned_artifact(repo, run_id, branch, pkgver, commit, headers):
    print(f"Checking pinned workflow run {run_id} in {repo}...")
    try:
        run = api_get_json(f"https://api.github.com/repos/{repo}/actions/runs/{run_id}", headers)
    except Exception as e:
        print(f"ERROR: unable to read workflow run {run_id}: {e}", file=sys.stderr)
        return None

    if run.get("status") != "completed" or run.get("conclusion") != "success":
        print(
            f"ERROR: workflow run {run_id} is not a successful completed run "
            f"(status={run.get('status')}, conclusion={run.get('conclusion')})",
            file=sys.stderr,
        )
        return None
    if branch and run.get("head_branch") and run.get("head_branch") != branch:
        print(
            f"ERROR: workflow run {run_id} is for branch {run.get('head_branch')}, expected {branch}",
            file=sys.stderr,
        )
        return None
    if commit and run.get("head_sha") != commit:
        print(
            f"ERROR: workflow run {run_id} head commit is {run.get('head_sha')}, expected {commit}",
            file=sys.stderr,
        )
        return None

    try:
        arts = api_get_json(
            f"https://api.github.com/repos/{repo}/actions/runs/{run_id}/artifacts?per_page=100", headers
        ).get("artifacts", [])
    except Exception as e:
        print(f"ERROR: unable to list artifacts for workflow run {run_id}: {e}", file=sys.stderr)
        return None

    matching = []
    for a in arts:
        name = a.get("name", "")
        if not artifact_matches(name, pkgver):
            continue
        if a.get("expired"):
            print(f"::warning::Matching artifact {name} from run {run_id} is expired")
            continue
        matching.append(a)
    if not matching:
        names = ", ".join(sorted(a.get("name", "?") for a in arts)) or "(none)"
        print(
            f"ERROR: no non-expired Fedora artifact matching {pkgver} in run {run_id}; available: {names}",
            file=sys.stderr,
        )
        return None

    matching.sort(key=lambda a: parse_iso_time(a.get("updated_at") or a.get("created_at") or ""))
    artifact = matching[-1]
    print(
        f"Pinned run {run_id} (commit {run.get('head_sha')}) artifact: "
        f"{artifact.get('name')} (id {artifact.get('id')})"
    )
    return make_artifact_candidate(repo, run, artifact)


def find_candidate(repo, branch, pkgver, commit, headers):
    is_latest = not pkgver or pkgver.lower() == "latest"

    # 1. Query GitHub Releases
    release_cand = None
    if not commit:
        try:
            releases = api_get_json(f"https://api.github.com/repos/{repo}/releases?per_page=30", headers)
            for r in releases:
                if r.get("draft"):
                    continue
                tag = r.get("tag_name", "")
                if not is_latest and pkgver not in tag:
                    continue
                for a in r.get("assets", []):
                    name = a.get("name", "")
                    if release_asset_matches(name, pkgver):
                        release_cand = {
                            "type": "release",
                            "tag": tag,
                            "timestamp": parse_iso_time(
                                a.get("updated_at") or a.get("created_at") or r.get("published_at", "")
                            ),
                            "date_str": a.get("updated_at") or a.get("created_at") or r.get("published_at", ""),
                            "download_url": a.get("browser_download_url"),
                            "asset_name": name,
                        }
                        break
                if release_cand:
                    break
        except Exception as e:
            print(f"Notice: Releases search returned: {e}", file=sys.stderr)

    # 2. Query GitHub Actions Artifacts
    artifact_cand = None
    try:
        runs_url = f"https://api.github.com/repos/{repo}/actions/runs?status=success&per_page=20"
        if branch:
            runs_url += f"&branch={urllib.parse.quote(branch, safe='')}"
        runs = api_get_json(runs_url, headers).get("workflow_runs", [])
        for run in runs:
            if run.get("conclusion") not in (None, "success"):
                continue
            if commit and run.get("head_sha") != commit:
                continue
            arts_url = run.get("artifacts_url") or (
                f"https://api.github.com/repos/{repo}/actions/runs/{run.get('id')}/artifacts"
            )
            arts = api_get_json(f"{arts_url}?per_page=100", headers).get("artifacts", [])
            matches = [
                a
                for a in arts
                if artifact_matches(a.get("name", ""), pkgver) and not a.get("expired")
            ]
            if matches:
                matches.sort(key=lambda a: parse_iso_time(a.get("updated_at") or a.get("created_at") or ""))
                artifact_cand = make_artifact_candidate(repo, run, matches[-1])
                break
    except Exception as e:
        print(f"Notice: Actions runs search returned: {e}", file=sys.stderr)

    # 3. Choose candidate
    if release_cand and artifact_cand:
        if is_latest or release_cand["tag"].lstrip("v").startswith(pkgver) or release_cand["timestamp"] >= artifact_cand["timestamp"]:
            print(
                f"Found both Release and Artifact. Preferring official Release "
                f"({release_cand['tag']}, date: {release_cand['date_str']})"
            )
            return release_cand
        print(f"Found both Release and Artifact. Picking newer Artifact ({artifact_cand['date_str']} vs {release_cand['date_str']})")
        artifact_cand["fallback_release"] = release_cand
        return artifact_cand
    if release_cand:
        print(f"Picked Release candidate: {release_cand['asset_name']} ({release_cand['tag']}, date: {release_cand['date_str']})")
        return release_cand
    if artifact_cand:
        print(
            f"Picked Action Artifact candidate: {artifact_cand['artifact_name']} "
            f"(run: {artifact_cand['run_id']}, commit: {artifact_cand.get('head_sha')}, date: {artifact_cand['date_str']})"
        )
        return artifact_cand

    print(f"ERROR: No release or CI artifact found for version '{pkgver}' in {repo}", file=sys.stderr)
    return None


def curl_download(url, dest, token=""):
    cmd = ["curl", "-fSL", "--retry", "5", "--retry-delay", "2", "-o", dest]
    if token:
        cmd += ["-H", f"Authorization: Bearer {token}"]
    cmd.append(url)
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0 and os.path.exists(dest) and os.path.getsize(dest) > 0:
        return True
    return False


def download_artifact(cand, dest_dir, branch, repo):
    run_id = cand["run_id"]
    artifact_name = cand["artifact_name"]
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    dest_zip = os.path.join(dest_dir, "download.zip")

    # 1. gh CLI extracts the artifact archive directly into dest_dir.
    try:
        cmd = [
            "gh",
            "run",
            "download",
            str(run_id),
            "--repo",
            repo,
            "--name",
            artifact_name,
            "--dir",
            dest_dir,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0 and any(
            f.endswith(".rpm") for _, _, files in os.walk(dest_dir) for f in files
        ):
            print(f"Downloaded artifact via gh CLI from run {run_id}.")
            return True
        if res.returncode != 0:
            detail = (res.stderr or res.stdout or "").strip().splitlines()
            if detail:
                print(f"Notice: gh artifact download failed: {detail[-1]}", file=sys.stderr)
    except Exception as e:
        print(f"gh CLI artifact download failed: {e}", file=sys.stderr)

    # 2. GitHub API artifact archive (requires a token with access to the repo).
    download_url = cand.get("download_url") or (
        f"https://api.github.com/repos/{repo}/actions/artifacts/{cand.get('artifact_id')}/zip"
    )
    print(f"Trying GitHub API artifact download: {download_url}")
    try:
        headers = get_headers()
        req = urllib.request.Request(download_url, headers=headers)
        with urllib.request.urlopen(req) as resp, open(dest_zip, "wb") as out:
            shutil.copyfileobj(resp, out)
        if os.path.exists(dest_zip) and os.path.getsize(dest_zip) > 0:
            print("Downloaded artifact via GitHub API.")
            return True
    except Exception as e:
        print(f"GitHub API artifact download failed: {e}", file=sys.stderr)
    if curl_download(download_url, dest_zip, token):
        print("Downloaded artifact via curl API.")
        return True

    # 3. nightly.link public artifact mirror for this exact run, then legacy branch URL.
    nightly_urls = [
        f"https://nightly.link/{repo}/actions/runs/{run_id}/{urllib.parse.quote(artifact_name, safe='')}.zip"
    ]
    if branch:
        nightly_urls.append(
            f"https://nightly.link/{repo}/workflows/pkgbuild/{urllib.parse.quote(branch, safe='')}/{urllib.parse.quote(artifact_name, safe='')}.zip"
        )
    for page_url in nightly_urls:
        try:
            print(f"Attempting artifact download via nightly.link: {page_url}")
            if curl_download(page_url, dest_zip) and zipfile.is_zipfile(dest_zip):
                print("Downloaded artifact via nightly.link.")
                return True
            req = urllib.request.Request(page_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req) as resp:
                html = resp.read().decode("utf-8", errors="ignore")
            m = re.search(r'href="([^"]+\.zip[^"]*)"', html)
            if m and curl_download(m.group(1), dest_zip) and zipfile.is_zipfile(dest_zip):
                print("Downloaded artifact page target via nightly.link.")
                return True
        except Exception as e:
            print(f"nightly.link download failed: {e}", file=sys.stderr)

    # 4. Fallback to an official release only for non-pinned dynamic imports.
    if cand.get("fallback_release"):
        print("Artifact download failed through all methods; falling back to official release...")
        fb_url = cand["fallback_release"].get("download_url")
        if fb_url and curl_download(fb_url, dest_zip) and zipfile.is_zipfile(dest_zip):
            print("Downloaded fallback release asset via curl.")
            return True
    return False


def download_release(cand, dest_dir, repo):
    dest_zip = os.path.join(dest_dir, "download.zip")
    download_url = cand.get("download_url")
    print(f"Downloading from: {download_url}")

    tag = cand.get("tag")
    asset_name = cand.get("asset_name")
    if tag and asset_name:
        res = subprocess.run(
            ["gh", "release", "download", tag, "--repo", repo, "-p", asset_name, "-O", dest_zip],
            capture_output=True,
            text=True,
        )
        if res.returncode == 0 and os.path.exists(dest_zip) and os.path.getsize(dest_zip) > 0:
            print(f"Downloaded {os.path.getsize(dest_zip)} bytes via gh release download.")
            return True

    if curl_download(download_url, dest_zip):
        print(f"Downloaded {os.path.getsize(dest_zip)} bytes via curl.")
        return True

    req = urllib.request.Request(download_url, headers={"User-Agent": "nabu-fedora-repo/1.0"})
    with urllib.request.urlopen(req) as resp, open(dest_zip, "wb") as out:
        shutil.copyfileobj(resp, out)
    return os.path.exists(dest_zip) and os.path.getsize(dest_zip) > 0


def download_candidate(cand, dest_dir, branch, repo):
    if cand["type"] == "release":
        return download_release(cand, dest_dir, repo)
    return download_artifact(cand, dest_dir, branch, repo)


def collect_and_validate_rpms(download_dir, extract_dir, expect_release):
    os.makedirs(extract_dir, exist_ok=True)
    for dirpath, _, files in os.walk(download_dir):
        for fname in files:
            path = os.path.join(dirpath, fname)
            if fname.lower().endswith(".zip") and zipfile.is_zipfile(path):
                with zipfile.ZipFile(path) as zf:
                    for member in zf.namelist():
                        if member.endswith(".rpm"):
                            out_path = os.path.join(extract_dir, os.path.basename(member))
                            with zf.open(member) as src, open(out_path, "wb") as dst:
                                shutil.copyfileobj(src, dst)
            elif fname.endswith(".rpm"):
                shutil.copy2(path, os.path.join(extract_dir, fname))

    rpms = sorted(f for f in os.listdir(extract_dir) if f.endswith(".rpm"))
    if not rpms:
        print("ERROR: No .rpm files found in downloaded artifact/release", file=sys.stderr)
        return None

    kernel_rpms = [f for f in rpms if re.match(r"^kernel-[0-9].*\.aarch64\.rpm$", f)]
    if not kernel_rpms:
        print(f"ERROR: downloaded archive has no kernel main RPM; files: {', '.join(rpms)}", file=sys.stderr)
        return None

    if expect_release:
        expected_token = expect_release.replace("-", "_")
        matching = [f for f in kernel_rpms if f.startswith(f"kernel-{expected_token}-")]
        if not matching:
            print(
                f"ERROR: expected kernel release {expect_release} "
                f"(kernel-{expected_token}-*.aarch64.rpm) but found: {', '.join(kernel_rpms)}",
                file=sys.stderr,
            )
            return None
        kernel_rpms = matching
    if len(kernel_rpms) != 1:
        print(f"ERROR: expected exactly one kernel RPM, found: {', '.join(kernel_rpms)}", file=sys.stderr)
        return None

    kernel_rpm = kernel_rpms[0]
    base = kernel_rpm[len("kernel-") : -len(".aarch64.rpm")]
    required = [
        kernel_rpm,
        f"kernel-devel-{base}.aarch64.rpm",
        f"kernel-headers-{base}.aarch64.rpm",
    ]
    missing = [name for name in required if name not in rpms]
    if missing:
        print(
            f"ERROR: downloaded Fedora kernel archive is missing matching package(s): {', '.join(missing)}",
            file=sys.stderr,
        )
        return None

    kernel_release = base.rsplit("-", 1)[0].replace("_", "-")
    if expect_release and kernel_release != expect_release:
        print(
            f"ERROR: downloaded kernel release is {kernel_release}, expected {expect_release}",
            file=sys.stderr,
        )
        return None

    return {"rpms": rpms, "kernel_release": kernel_release, "required": required}


def main():
    args = parse_args()
    os.makedirs(args.output_dir, exist_ok=True)
    headers = get_headers()

    print(f"=== Discovering kernel packages ({args.pkgver}) in {args.repo} ===")
    if args.run_id:
        cand = find_pinned_artifact(
            args.repo, args.run_id, args.branch, args.pkgver, args.commit, headers
        )
    else:
        cand = find_candidate(args.repo, args.branch, args.pkgver, args.commit, headers)
    if not cand:
        print(f"No kernel candidate found for {args.pkgver}", file=sys.stderr)
        return 1

    with tempfile.TemporaryDirectory(prefix="nabu-rpm-") as tmp_dir:
        download_dir = os.path.join(tmp_dir, "download")
        os.makedirs(download_dir)
        if not download_candidate(cand, download_dir, args.branch, args.repo):
            print("ERROR: Failed to download candidate archive", file=sys.stderr)
            return 1

        print("Extracting and validating kernel RPM packages...")
        extract_dir = os.path.join(tmp_dir, "rpms")
        result = collect_and_validate_rpms(download_dir, extract_dir, args.expect_kernel_release)
        if not result:
            return 1
        out_dir = os.path.join(tmp_dir, "out")
        for fname in result["rpms"]:
            shutil.copy2(os.path.join(extract_dir, fname), os.path.join(args.output_dir, fname))
            print(f"  Staged: {fname} ({os.path.getsize(os.path.join(args.output_dir, fname))} bytes)")

        print(f"Validated kernel release: {result['kernel_release']}")
        for name in result["required"]:
            print(f"  required: {name}")

        gh_out = os.environ.get("GITHUB_OUTPUT")
        if gh_out:
            with open(gh_out, "a") as f:
                f.write(f"kernel_version={result['kernel_release']}\n")
                f.write(f"kernel_release={result['kernel_release']}\n")

    print("=== Kernel RPM import complete ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
