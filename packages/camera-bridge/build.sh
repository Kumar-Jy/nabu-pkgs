#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK_DIR=$(mktemp -d)
PKG_DIR="$WORK_DIR/pkg"

PKG_NAME=$(sed -n 's/^Package:[[:space:]]*//p' "$SCRIPT_DIR/DEBIAN/control")
PKG_VER=$(sed -n 's/^Version:[[:space:]]*//p' "$SCRIPT_DIR/DEBIAN/control")
PKG_ARCH=$(sed -n 's/^Architecture:[[:space:]]*//p' "$SCRIPT_DIR/DEBIAN/control")

mkdir -p "$PKG_DIR/DEBIAN"
mkdir -p "$PKG_DIR/usr/bin"
mkdir -p "$PKG_DIR/usr/lib/systemd/user"
mkdir -p "$PKG_DIR/usr/lib/modprobe.d"
mkdir -p "$PKG_DIR/usr/lib/modules-load.d"
mkdir -p "$PKG_DIR/usr/lib/udev/rules.d"
mkdir -p "$PKG_DIR/usr/share/doc/$PKG_NAME"

cp "$SCRIPT_DIR/DEBIAN/control" "$PKG_DIR/DEBIAN/control"
cp "$SCRIPT_DIR/DEBIAN/postinst" "$PKG_DIR/DEBIAN/postinst"
cp "$SCRIPT_DIR/DEBIAN/prerm" "$PKG_DIR/DEBIAN/prerm"
chmod 755 "$PKG_DIR/DEBIAN/postinst" "$PKG_DIR/DEBIAN/prerm"

cp "$SCRIPT_DIR/nabu-camera-manager.service" "$PKG_DIR/usr/lib/systemd/user/nabu-camera-manager.service"
cp "$SCRIPT_DIR/nabu-camera-manager" "$PKG_DIR/usr/bin/nabu-camera-manager"
chmod 755 "$PKG_DIR/usr/bin/nabu-camera-manager"
cp "$SCRIPT_DIR/camera-bridge" "$PKG_DIR/usr/bin/camera-bridge"
chmod 755 "$PKG_DIR/usr/bin/camera-bridge"

cp "$SCRIPT_DIR/nabu-v4l2loopback.conf" "$PKG_DIR/usr/lib/modprobe.d/nabu-v4l2loopback.conf"
cp "$SCRIPT_DIR/nabu-v4l2loopback-load.conf" "$PKG_DIR/usr/lib/modules-load.d/nabu-v4l2loopback.conf"
cp "$SCRIPT_DIR/99-nabu-camera-loopback.rules" "$PKG_DIR/usr/lib/udev/rules.d/99-nabu-camera-loopback.rules"
cp "$SCRIPT_DIR/README.md" "$PKG_DIR/usr/share/doc/$PKG_NAME/README.md"

OUTPUT_DIR="${1:-$SCRIPT_DIR}"
OUTPUT_DEB="$OUTPUT_DIR/${PKG_NAME}_${PKG_VER}_${PKG_ARCH}.deb"
mkdir -p "$OUTPUT_DIR"
dpkg-deb --build --root-owner-group "$PKG_DIR" "$OUTPUT_DEB"

rm -rf "$WORK_DIR"
echo "==> Built: $OUTPUT_DEB"
