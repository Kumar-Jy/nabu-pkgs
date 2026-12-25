Name:           nabu-pmac
Version:        1.0
Release:        3%{?dist}
Summary:        Persistent Wi-Fi MAC address setter for Xiaomi Pad 5 (nabu)
License:        MIT
URL:            https://github.com/Kumar-Jy/nabu-pkgs
BuildArch:      noarch

Requires:       bash
Requires:       iproute
Requires(post): systemd

%description
Persistent Wi-Fi MAC address setter and systemd-networkd link config for Xiaomi Pad 5 (nabu).

%install
install -Dm755 %{_sourcedir}/nabu-pmac-set %{buildroot}%{_bindir}/nabu-pmac-set
install -Dm644 %{_sourcedir}/nabu-pmac.service %{buildroot}%{_unitdir}/nabu-pmac.service
install -Dm644 %{_sourcedir}/10-wlan.link %{buildroot}%{_sysconfdir}/systemd/network/10-wlan.link

%post
if [ -d /run/systemd/system ]; then
    systemctl daemon-reload >/dev/null 2>&1 || true
    systemctl enable nabu-pmac.service >/dev/null 2>&1 || true
else
    systemctl --root=/ enable nabu-pmac.service >/dev/null 2>&1 || true
fi

%files
%{_bindir}/nabu-pmac-set
%{_unitdir}/nabu-pmac.service
%config(noreplace) %{_sysconfdir}/systemd/network/10-wlan.link
