#!/usr/bin/env bash
set -euo pipefail

# Validate the built device/kernel-module RPMs inside the Fedora container.
REPO_DIR="${1:-/work/rpm-repo}"
KERNEL_RELEASE="${2:?kernel release argument is required}"

shopt -s nullglob
v4l2_rpms=("$REPO_DIR"/v4l2loopback-[0-9]*.rpm)
camera_rpms=("$REPO_DIR"/camera-bridge-[0-9]*.rpm)
if [ "${#v4l2_rpms[@]}" -eq 0 ]; then
    echo "ERROR: v4l2loopback RPM was not built" >&2
    exit 1
fi
if [ "${#camera_rpms[@]}" -eq 0 ]; then
    echo "ERROR: camera-bridge RPM was not built" >&2
    exit 1
fi

mapfile -t sorted_v4l2 < <(printf '%s\n' "${v4l2_rpms[@]}" | sort -V)
mapfile -t sorted_camera < <(printf '%s\n' "${camera_rpms[@]}" | sort -V)
V4L2_RPM="${sorted_v4l2[-1]}"
CAMERA_RPM="${sorted_camera[-1]}"
V4L2_MODULE_PATH="/usr/lib/modules/${KERNEL_RELEASE}/extra/v4l2loopback.ko"

rpm -qp --requires "$V4L2_RPM" | grep -qx "kernel-${KERNEL_RELEASE}" || {
    echo "ERROR: $V4L2_RPM does not require exact kernel-${KERNEL_RELEASE}" >&2
    exit 1
}
rpm -qp --requires "$V4L2_RPM" | grep -qx 'kmod' || {
    echo "ERROR: $V4L2_RPM does not require kmod for depmod scriptlets" >&2
    exit 1
}
rpm -qlp "$V4L2_RPM" | grep -qx "$V4L2_MODULE_PATH" || {
    echo "ERROR: $V4L2_RPM does not contain $V4L2_MODULE_PATH" >&2
    exit 1
}

# Verify the packaged module really carries the target kernel's vermagic.
tmp_dir=$(mktemp -d)
trap 'rm -rf "$tmp_dir"' EXIT
rpm2cpio "$V4L2_RPM" | (cd "$tmp_dir" && cpio -idmu --quiet)
module_file="$tmp_dir$V4L2_MODULE_PATH"
[ -f "$module_file" ] || {
    echo "ERROR: extracted module $module_file not found" >&2
    exit 1
}
modinfo -F name "$module_file" | grep -qx 'v4l2loopback' || {
    echo "ERROR: $module_file is not the v4l2loopback module" >&2
    exit 1
}
modinfo -F vermagic "$module_file" | grep -q "^${KERNEL_RELEASE} " || {
    echo "ERROR: v4l2loopback module vermagic does not match $KERNEL_RELEASE" >&2
    exit 1
}

rpm -qp --requires "$CAMERA_RPM" | grep -qx 'v4l2loopback' || {
    echo "ERROR: $CAMERA_RPM does not require v4l2loopback" >&2
    exit 1
}
if rpm -qp --recommends "$CAMERA_RPM" 2>/dev/null | grep -qx 'v4l2loopback'; then
    echo "ERROR: $CAMERA_RPM still only recommends v4l2loopback" >&2
    exit 1
fi

echo "==> Validated $(basename "$V4L2_RPM") for $KERNEL_RELEASE and $(basename "$CAMERA_RPM")"
