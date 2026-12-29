#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="${1:-./rpm-repo}"

if [ ! -d "$REPO_DIR" ]; then
    echo "Directory $REPO_DIR does not exist." >&2
    exit 1
fi

echo "==> Generating DNF repodata in $REPO_DIR..."
createrepo_c --update --general-compress-type gz "$REPO_DIR"

echo "==> RPM repository metadata created successfully!"
ls -lh "$REPO_DIR/repodata"
