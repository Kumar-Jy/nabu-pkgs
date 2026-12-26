#!/usr/bin/env bash
set -euo pipefail

# Stage the matching nabu kernel-devel/kernel-headers RPMs inside the Fedora
# build container and print the exact kernel uname release to stdout.
REPO_DIR="${1:-/work/rpm-repo}"
EXPECTED_RELEASE="${2:-}"

shopt -s nullglob
kernel_rpms=("$REPO_DIR"/kernel-[0-9]*.aarch64.rpm)
if [ "${#kernel_rpms[@]}" -eq 0 ]; then
    echo "ERROR: no kernel RPM found in $REPO_DIR" >&2
    exit 1
fi

mapfile -t sorted_kernels < <(printf '%s\n' "${kernel_rpms[@]}" | sort -V)
KERNEL_RPM="${sorted_kernels[-1]}"
KERNEL_BASE=$(basename "$KERNEL_RPM" .aarch64.rpm)
KERNEL_SUFFIX=${KERNEL_BASE#kernel-}
KERNEL_VERSION=${KERNEL_SUFFIX%-*}
KERNEL_RELEASE=${KERNEL_VERSION//_/-}

if [ -n "$EXPECTED_RELEASE" ] && [ "$KERNEL_RELEASE" != "$EXPECTED_RELEASE" ]; then
    echo "ERROR: staged kernel release is $KERNEL_RELEASE, expected $EXPECTED_RELEASE" >&2
    exit 1
fi

KERNEL_DEVEL="$REPO_DIR/kernel-devel-${KERNEL_SUFFIX}.aarch64.rpm"
KERNEL_HEADERS="$REPO_DIR/kernel-headers-${KERNEL_SUFFIX}.aarch64.rpm"
for f in "$KERNEL_DEVEL" "$KERNEL_HEADERS"; do
    [ -f "$f" ] || {
        echo "ERROR: missing matching kernel package: $(basename "$f")" >&2
        exit 1
    }
done

echo "==> Installing kernel headers for $KERNEL_RELEASE ($(basename "$KERNEL_DEVEL"), $(basename "$KERNEL_HEADERS"))" >&2
dnf install -y --nogpgcheck --setopt=install_weak_deps=False "$KERNEL_DEVEL" "$KERNEL_HEADERS" >&2

[ -d "/usr/src/kernels/$KERNEL_RELEASE" ] || {
    echo "ERROR: kernel-devel did not install /usr/src/kernels/$KERNEL_RELEASE" >&2
    exit 1
}
for other in /usr/src/kernels/*; do
    [ -d "$other" ] || continue
    if [ "$(basename "$other")" != "$KERNEL_RELEASE" ]; then
        echo "ERROR: unexpected extra kernel headers tree: $other" >&2
        exit 1
    fi
done

printf '%s\n' "$KERNEL_RELEASE"
