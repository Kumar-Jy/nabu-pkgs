#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="${1:?repository directory argument is required}"
if [ ! -d "$REPO_DIR" ]; then
    echo "ERROR: repository directory not found: $REPO_DIR" >&2
    exit 1
fi
REPO_DIR="$(cd "$REPO_DIR" && pwd)"

python3 - "$REPO_DIR" <<'PY'
import gzip
import hashlib
import os
import sys
import xml.etree.ElementTree as ET

repo_dir = sys.argv[1]
repomd_path = os.path.join(repo_dir, "repodata", "repomd.xml")
if not os.path.isfile(repomd_path) or os.path.getsize(repomd_path) == 0:
    sys.exit(f"ERROR: missing or empty {repomd_path}")

try:
    repomd = ET.parse(repomd_path).getroot()
except ET.ParseError as exc:
    sys.exit(f"ERROR: invalid repomd.xml in {repo_dir}: {exc}")

repo_ns = {"r": "http://linux.duke.edu/metadata/repo"}
metadata = {}
for data in repomd.findall("r:data", repo_ns):
    kind = data.get("type", "")
    location = data.find("r:location", repo_ns)
    if location is None or not location.get("href"):
        sys.exit(f"ERROR: repomd.xml {kind or 'unknown'} entry has no location")
    href = location.get("href")
    path = os.path.join(repo_dir, href)
    if not os.path.isfile(path) or os.path.getsize(path) == 0:
        sys.exit(f"ERROR: missing repodata file referenced by repomd.xml: {href}")
    metadata[kind] = path

    checksum = data.find("r:checksum", repo_ns)
    if checksum is not None and checksum.text:
        algo = checksum.get("type", "sha256").lower()
        try:
            digest = hashlib.new(algo)
        except ValueError:
            digest = None
        if digest is not None:
            with open(path, "rb") as fh:
                for chunk in iter(lambda: fh.read(1024 * 1024), b""):
                    digest.update(chunk)
            if digest.hexdigest() != checksum.text.strip().lower():
                sys.exit(f"ERROR: checksum mismatch for {href}")

primary_path = metadata.get("primary")
if not primary_path:
    sys.exit("ERROR: repomd.xml has no primary metadata")
if not primary_path.endswith(".xml.gz"):
    sys.exit(f"ERROR: expected gzip-compressed primary metadata, got {os.path.basename(primary_path)}")

try:
    with gzip.open(primary_path, "rb") as fh:
        primary = ET.parse(fh).getroot()
except (OSError, ET.ParseError) as exc:
    sys.exit(f"ERROR: invalid primary metadata {primary_path}: {exc}")

common_ns = {"c": "http://linux.duke.edu/metadata/common"}
packages = primary.findall("c:package", common_ns)
if not packages:
    sys.exit(f"ERROR: primary metadata lists no packages in {repo_dir}")

referenced = set()
for pkg in packages:
    name = pkg.findtext("c:name", default="?", namespaces=common_ns)
    location = pkg.find("c:location", common_ns)
    href = location.get("href", "") if location is not None else ""
    if not href or not href.endswith(".rpm"):
        sys.exit(f"ERROR: invalid package location for {name}: {href!r}")
    path = os.path.join(repo_dir, href)
    if not os.path.isfile(path) or os.path.getsize(path) == 0:
        sys.exit(f"ERROR: metadata references missing RPM: {href}")
    if href in referenced:
        sys.exit(f"ERROR: duplicate package location in metadata: {href}")
    referenced.add(href)

rpm_files = {
    entry.name
    for entry in os.scandir(repo_dir)
    if entry.is_file() and entry.name.endswith(".rpm")
}
missing_from_metadata = sorted(rpm_files - referenced)
missing_rpms = sorted(referenced - rpm_files)
if missing_from_metadata:
    sys.exit(f"ERROR: RPMs not listed in repodata: {', '.join(missing_from_metadata)}")
if missing_rpms:
    sys.exit(f"ERROR: repodata references missing RPMs: {', '.join(missing_rpms)}")

print(f"==> Validated {len(packages)} RPMs and repodata in {repo_dir}")
PY
