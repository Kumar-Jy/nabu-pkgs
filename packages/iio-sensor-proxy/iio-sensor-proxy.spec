Name:           iio-sensor-proxy
Version:        3.9
Release:        7%{?dist}
Summary:        IIO accelerometer sensor to input device proxy (with Snapdragon SSC support)
License:        GPL-3.0-or-later
URL:            https://gitlab.freedesktop.org/hadess/iio-sensor-proxy

BuildRequires:  git
BuildRequires:  meson
BuildRequires:  ninja-build
BuildRequires:  gcc
BuildRequires:  pkgconf-pkg-config
BuildRequires:  glib2-devel
BuildRequires:  libgudev-devel
BuildRequires:  polkit-devel
BuildRequires:  systemd-devel
BuildRequires:  libssc >= 0.4.4-3
Requires:       libssc >= 0.4.4-3
Requires:       polkit
Requires(post): systemd
Requires(postun): systemd

%description
IIO accelerometer sensor to input device proxy with Snapdragon SSC support
patched for Xiaomi Pad 5 (nabu).

%prep
rm -rf src
git clone --depth 1 --branch %{version} https://gitlab.freedesktop.org/hadess/iio-sensor-proxy.git src
EXPECTED_COMMIT="0085ddf8ecb173a1c5fcf2344aa40e561125354f"
ACTUAL_COMMIT=$(git -C src rev-parse HEAD)
[ "$ACTUAL_COMMIT" = "$EXPECTED_COMMIT" ] || exit 1
cd src
patch -Np1 -i %{_sourcedir}/0001-fix-ssc-race-condition.patch
patch -Np1 -i %{_sourcedir}/0002-ssc-proximity-nabu-sar-fallback.patch
patch -Np1 -i %{_sourcedir}/0003-ssc-accel-rotation-vector.patch

%build
cd src
meson setup build \
    --prefix=%{_prefix} \
    --libdir=%{_libdir} \
    --buildtype=release \
    -Dsystemdsystemunitdir=%{_unitdir} \
    -Dudevrulesdir=%{_udevrulesdir} \
    -Dssc-support=enabled \
    -Dgtk_doc=false \
    -Dgtk-tests=false \
    -Dtests=false
ninja -C build

%install
cd src
DESTDIR=%{buildroot} ninja -C build install
install -Dm644 %{_sourcedir}/ChangeLog %{buildroot}%{_docdir}/%{name}/ChangeLog
RULES="%{buildroot}%{_udevrulesdir}/80-iio-sensor-proxy.rules"
if grep -q 'fastrpc-adsp.*ssc-accel' "$RULES"; then
    echo "ERROR: ADSP must not be tagged as an accelerometer" >&2
    exit 1
fi
if ! grep -q 'fastrpc-sdsp.*ssc-light.*ssc-compass.*ssc-proximity' "$RULES"; then
    echo "ERROR: unexpected SDSP sensor tagging in 80-iio-sensor-proxy.rules" >&2
    exit 1
fi

%post
if [ -d /run/systemd/system ]; then
    systemctl daemon-reload >/dev/null 2>&1 || true
    systemctl try-restart iio-sensor-proxy.service >/dev/null 2>&1 || true
fi

%postun
if [ -d /run/systemd/system ]; then
    systemctl daemon-reload >/dev/null 2>&1 || true
    systemctl try-restart iio-sensor-proxy.service >/dev/null 2>&1 || true
fi

%files
%doc %{_docdir}/%{name}/ChangeLog
%{_bindir}/*
%{_libexecdir}/*
%{_unitdir}/*
%{_udevrulesdir}/*
%{_datadir}/dbus-1/*
%{_datadir}/polkit-1/*
