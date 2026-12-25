Name:           hexagonrpcd
Version:        0.4.0
Release:        5%{?dist}
Summary:        Qualcomm Hexagon DSP FastRPC daemon configured for Xiaomi Pad 5 (nabu)
License:        GPL-3.0-or-later
URL:            https://github.com/linux-msm/hexagonrpc

BuildRequires:  gcc
BuildRequires:  meson
BuildRequires:  ninja-build
BuildRequires:  pkgconf-pkg-config
BuildRequires:  curl
BuildRequires:  tar
Requires:       xiaomi-nabu-firmware
Requires:       tqftpserv
Requires:       rmtfs
Requires(pre):  shadow-utils
Requires(post): systemd
Requires(preun): systemd

%description
Qualcomm Hexagon DSP FastRPC daemon configured for Xiaomi Pad 5 (nabu) SLPI.

%prep
rm -rf src
mkdir -p src
curl -fL "https://github.com/linux-msm/hexagonrpc/archive/refs/tags/v%{version}.tar.gz" | tar -xz -C src --strip-components=1

%build
cd src
meson setup build --prefix=%{_prefix} --libdir=%{_libdir} --buildtype=release
meson compile -C build

%install
cd src
DESTDIR=%{buildroot}/dest meson install -C build
mkdir -p %{buildroot}%{_bindir} %{buildroot}%{_libexecdir}/hexagonrpc %{buildroot}%{_libdir}
cp -a %{buildroot}/dest%{_bindir}/hexagonrpcd %{buildroot}%{_libexecdir}/hexagonrpc/hexagonrpcd
cp -a %{buildroot}/dest%{_libdir}/libhexagonrpc.so.* %{buildroot}%{_libdir}/
rm -rf %{buildroot}/dest

install -Dm755 %{_sourcedir}/hexagonrpcd-wrapper %{buildroot}%{_bindir}/hexagonrpcd
install -Dm644 %{_sourcedir}/hexagonrpcd.service %{buildroot}%{_unitdir}/hexagonrpcd.service
install -Dm644 %{_sourcedir}/hexagonrpcd-suspend.service %{buildroot}%{_unitdir}/hexagonrpcd-suspend.service
install -Dm644 %{_sourcedir}/hexagonrpcd-resume.service %{buildroot}%{_unitdir}/hexagonrpcd-resume.service
install -Dm644 %{_sourcedir}/nabu-slpi-hexagonrpcd.conf %{buildroot}%{_unitdir}/hexagonrpcd.service.d/nabu-slpi.conf
install -Dm644 %{_sourcedir}/60-hexagonrpcd.rules %{buildroot}%{_udevrulesdir}/60-hexagonrpcd.rules

%pre
if ! getent passwd fastrpc >/dev/null 2>&1; then
    useradd --system --uid 962 --user-group --home-dir /run/fastrpc --shell /usr/sbin/nologin fastrpc || \
    useradd --system --user-group --home-dir /run/fastrpc --shell /usr/sbin/nologin fastrpc
fi

%post
FW=/usr/share/qcom/sm8150/xiaomi/nabu
HF=/lib/firmware/hexagonfs
if [ -d "$FW/sensors" ] && [ -d "$FW/socinfo" ]; then
    rm -rf "$HF"
    mkdir -p "$HF"
    cp -a "$FW/sensors" "$HF/sensors"
    cp -a "$FW/socinfo" "$HF/socinfo"
    mkdir -p /lib/firmware/qcom/sm8150/xiaomi/nabu
    ln -sfn ../../../../hexagonfs/sensors /lib/firmware/qcom/sm8150/xiaomi/nabu/sensors
    ln -sfn ../../../../hexagonfs/socinfo /lib/firmware/qcom/sm8150/xiaomi/nabu/socinfo
    chown -R fastrpc:fastrpc "$HF"
fi
install -d -o root -g root -m 0700 /var/lib/tqftpserv/sensors/registry
if command -v udevadm >/dev/null 2>&1; then
    udevadm trigger --subsystem-match=misc --action=change >/dev/null 2>&1 || true
fi
if [ -d /run/systemd/system ]; then
    systemctl disable --now pd-mapper.service >/dev/null 2>&1 || true
    systemctl mask pd-mapper.service >/dev/null 2>&1 || true
    systemctl daemon-reload >/dev/null 2>&1 || true
    systemctl enable hexagonrpcd.service hexagonrpcd-suspend.service hexagonrpcd-resume.service >/dev/null 2>&1 || true
else
    systemctl --root=/ mask pd-mapper.service >/dev/null 2>&1 || true
    systemctl --root=/ enable hexagonrpcd.service hexagonrpcd-suspend.service hexagonrpcd-resume.service >/dev/null 2>&1 || true
fi

%preun
if [ $1 -eq 0 ]; then
    if [ -d /run/systemd/system ]; then
        systemctl disable hexagonrpcd.service hexagonrpcd-suspend.service hexagonrpcd-resume.service >/dev/null 2>&1 || true
    else
        systemctl --root=/ disable hexagonrpcd.service hexagonrpcd-suspend.service hexagonrpcd-resume.service >/dev/null 2>&1 || true
    fi
fi

%files
%{_bindir}/hexagonrpcd
%{_libexecdir}/hexagonrpc/hexagonrpcd
%{_libdir}/libhexagonrpc.so.*
%{_unitdir}/hexagonrpcd.service
%{_unitdir}/hexagonrpcd-suspend.service
%{_unitdir}/hexagonrpcd-resume.service
%{_unitdir}/hexagonrpcd.service.d/nabu-slpi.conf
%{_udevrulesdir}/60-hexagonrpcd.rules
