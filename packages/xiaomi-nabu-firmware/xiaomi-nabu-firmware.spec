Name:           xiaomi-nabu-firmware
Version:        1.2
Release:        1%{?dist}
Summary:        Qualcomm and peripheral firmware for Xiaomi Pad 5 (nabu)
License:        Proprietary
URL:            https://github.com/Kumar-Jy/nabu-pkgs
BuildArch:      noarch

Requires:       linux-firmware

%description
Qualcomm Adreno, Iris, SLPI, and peripheral firmware for Xiaomi Pad 5 (nabu).

%install
WORK=$(mktemp -d)
FW_VERSION="25.04.26-1"
FW_SHA256="bef43c32029902bc4c3c1b7c7007c6e5d954fe673933087a836b5a41b567bac9"
FW_URL="https://github.com/rodriguezst/arch-repo/releases/download/aarch64/linux-firmware-xiaomi-nabu-${FW_VERSION}-any.pkg.tar.xz"
curl -fSL --retry 3 --retry-delay 5 "$FW_URL" -o "$WORK/fw.pkg.tar.xz"
echo "$FW_SHA256  $WORK/fw.pkg.tar.xz" | sha256sum -c -
tar -xf "$WORK/fw.pkg.tar.xz" -C "$WORK"
mkdir -p %{buildroot}/usr/lib
if [ -d "$WORK/usr/lib/firmware" ]; then
    cp -a "$WORK/usr/lib/firmware" %{buildroot}/usr/lib/
elif [ -d "$WORK/lib/firmware" ]; then
    cp -a "$WORK/lib/firmware" %{buildroot}/usr/lib/
fi
rm -rf "$WORK"

%files
/usr/lib/firmware
