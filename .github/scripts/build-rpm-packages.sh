#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
OUTPUT_DIR="${1:-$ROOT_DIR/rpm-repo}"

mkdir -p "$OUTPUT_DIR"

build_pkg() {
    local pkg="$1"
    local pkg_name
    pkg_name=$(basename "$pkg")
    echo "--- Building: $pkg_name ---"
    if [ -f "$pkg/build-rpm.sh" ]; then
        chmod +x "$pkg/build-rpm.sh" 2>/dev/null || true
        bash "$pkg/build-rpm.sh" "$OUTPUT_DIR"
    elif ls "$pkg"/*.spec >/dev/null 2>&1; then
        local spec
        spec=$(ls "$pkg"/*.spec | head -n1)
        local topdir
        topdir=$(mktemp -d)
        mkdir -p "$topdir"/{BUILD,RPMS,SOURCES,SPECS,SRPMS}
        cp -a "$pkg"/* "$topdir/SOURCES/" 2>/dev/null || true
        rpmbuild --define "_topdir $topdir" -bb "$spec"
        find "$topdir/RPMS" -name '*.rpm' -exec cp -v {} "$OUTPUT_DIR/" \;
        rm -rf "$topdir"
    else
        echo "Skipping $pkg_name (no build-rpm.sh or .spec yet)"
    fi
}

echo "==> Building all local RPM packages from $ROOT_DIR/packages..."

# Build libssc first if present (iio-sensor-proxy links against it)
if [ -d "$ROOT_DIR/packages/libssc" ]; then
    build_pkg "$ROOT_DIR/packages/libssc"
    libssc_rpm=$(find "$OUTPUT_DIR" -maxdepth 1 -name 'libssc-[0-9]*.rpm' -print | sort -V | tail -n1)
    [ -n "$libssc_rpm" ] || { echo "ERROR: built libssc RPM not found in $OUTPUT_DIR" >&2; exit 1; }
    if [ "$(id -u)" -eq 0 ]; then
        dnf install -y --nogpgcheck "$libssc_rpm"
    else
        sudo dnf install -y --nogpgcheck "$libssc_rpm"
    fi
fi

for pkg in "$ROOT_DIR/packages"/*; do
    [ -d "$pkg" ] || continue
    [ "$(basename "$pkg")" = "libssc" ] && continue
    build_pkg "$pkg"
done

echo "==> Built RPM packages:"
ls -lh "$OUTPUT_DIR"/*.rpm 2>/dev/null || echo "No .rpm files built"
