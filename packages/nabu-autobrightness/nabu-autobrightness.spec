Name:           nabu-autobrightness
Version:        1.0.1
Release:        3%{?dist}
Summary:        Intelligent ambient light auto-brightness daemon for Xiaomi Pad 5 (nabu)
License:        MIT
URL:            https://github.com/Kumar-Jy/nabu-pkgs
BuildArch:      noarch

Requires:       python3
Requires:       python3-gobject
Requires:       iio-sensor-proxy
Requires:       libnotify

%description
Intelligent ambient light auto-brightness daemon and toggle for Xiaomi Pad 5 (nabu).

%install
install -Dm755 %{_sourcedir}/nabu-autobrightness %{buildroot}%{_bindir}/nabu-autobrightness
install -Dm644 %{_sourcedir}/nabu-autobrightness.service %{buildroot}%{_userunitdir}/nabu-autobrightness.service
install -Dm644 %{_sourcedir}/nabu-autobrightness-toggle.desktop %{buildroot}%{_datadir}/applications/nabu-autobrightness-toggle.desktop
install -Dm644 %{_sourcedir}/99-nabu-backlight.rules %{buildroot}%{_udevrulesdir}/99-nabu-backlight.rules
install -Dm644 %{_sourcedir}/LICENSE %{buildroot}%{_licensedir}/%{name}/LICENSE
install -Dm644 %{_sourcedir}/README.md %{buildroot}%{_docdir}/%{name}/README.md
install -Dm644 %{_sourcedir}/ChangeLog %{buildroot}%{_docdir}/%{name}/ChangeLog

%files
%license %{_licensedir}/%{name}/LICENSE
%doc %{_docdir}/%{name}/README.md
%doc %{_docdir}/%{name}/ChangeLog
%{_bindir}/nabu-autobrightness
%{_userunitdir}/nabu-autobrightness.service
%{_datadir}/applications/nabu-autobrightness-toggle.desktop
%{_udevrulesdir}/99-nabu-backlight.rules
