Name:           hexagonrpcd
Version:        0.4.0
Release:        3%{?dist}
Summary:        Qualcomm Hexagon DSP FastRPC daemon configured for Xiaomi Pad 5 (nabu)
License:        GPL-3.0-or-later
URL:            https://github.com/linux-msm/hexagonrpc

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

%post
if ! getent passwd fastrpc >/dev/null; then
    useradd --system --user-group --home /run/fastrpc --shell /usr/sbin/nologin fastrpc || true
fi
install -d -o root -g root -m 0700 /var/lib/tqftpserv/sensors/registry 2>/dev/null || true
if [ -d /usr/lib/firmware/hexagonfs ]; then
    chown -R fastrpc:fastrpc /usr/lib/firmware/hexagonfs 2>/dev/null || true
fi
systemctl disable --now pd-mapper.service 2>/dev/null || true
systemctl mask pd-mapper.service 2>/dev/null || true
systemctl daemon-reload 2>/dev/null || true
systemctl enable hexagonrpcd.service hexagonrpcd-suspend.service hexagonrpcd-resume.service 2>/dev/null || true

%files
%{_bindir}/hexagonrpcd
%{_libexecdir}/hexagonrpc/hexagonrpcd
%{_libdir}/libhexagonrpc.so.*
%{_unitdir}/hexagonrpcd.service
%{_unitdir}/hexagonrpcd-suspend.service
%{_unitdir}/hexagonrpcd-resume.service
%{_unitdir}/hexagonrpcd.service.d/nabu-slpi.conf
%{_udevrulesdir}/60-hexagonrpcd.rules
