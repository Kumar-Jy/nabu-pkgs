#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
OUTPUT_DIR="${1:-$ROOT_DIR/rpm-repo}"

mkdir -p "$OUTPUT_DIR"

# Resolve the exact kernel uname release that the device RPMs must build
# against. Workflows pass NABU_KERNEL_RELEASE after staging the matching
# kernel-devel/kernel-headers RPMs; manual builds fall back to a single
# installed headers tree.
KERNEL_RELEASE="${NABU_KERNEL_RELEASE:-}"
if [ -z "$KERNEL_RELEASE" ]; then
    shopt -s nullglob
    headers_trees=(/usr/src/kernels/*)
    if [ "${#headers_trees[@]}" -ne 1 ]; then
        echo "ERROR: NABU_KERNEL_RELEASE is not set and /usr/src/kernels does not contain exactly one headers tree" >&2
        exit 1
    fi
    KERNEL_RELEASE=$(basename "${headers_trees[0]}")
fi
[ -d "/usr/src/kernels/$KERNEL_RELEASE" ] || {
    echo "ERROR: missing kernel headers tree /usr/src/kernels/$KERNEL_RELEASE" >&2
    exit 1
}
echo "==> Building device RPMs for kernel release: $KERNEL_RELEASE"

build_pkg() {
    local pkg="$1"
    local pkg_name
    pkg_name=$(basename "$pkg")
    echo "--- Building: $pkg_name ---"
    if [ -f "$pkg/build-rpm.sh" ]; then
        chmod +x "$pkg/build-rpm.sh" 2>/dev/null || true
        NABU_KERNEL_RELEASE="$KERNEL_RELEASE" bash "$pkg/build-rpm.sh" "$OUTPUT_DIR"
    elif ls "$pkg"/*.spec >/dev/null 2>&1; then
        local spec
        spec=$(ls "$pkg"/*.spec | head -n1)
        local topdir
        topdir=$(mktemp -d)
        mkdir -p "$topdir"/{BUILD,RPMS,SOURCES,SPECS,SRPMS}
        cp -a "$pkg"/* "$topdir/SOURCES/" 2>/dev/null || true
        rpmbuild --define "_topdir $topdir" \
            --define "kernel_release $KERNEL_RELEASE" \
            -bb "$spec"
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
        dnf install -y --nogpgcheck "$libssc_rpm" >&2
    else
        sudo dnf install -y --nogpgcheck "$libssc_rpm" >&2
    fi
fi

for pkg in "$ROOT_DIR/packages"/*; do
    [ -d "$pkg" ] || continue
    [ "$(basename "$pkg")" = "libssc" ] && continue
    build_pkg "$pkg"
done

bash "$SCRIPT_DIR/validate-built-rpms.sh" "$OUTPUT_DIR" "$KERNEL_RELEASE"

echo "==> Built RPM packages:"
ls -lh "$OUTPUT_DIR"/*.rpm 2>/dev/null || echo "No .rpm files built"
