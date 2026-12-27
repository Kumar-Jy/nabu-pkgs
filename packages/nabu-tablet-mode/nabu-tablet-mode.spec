Name:           nabu-tablet-mode
Version:        1.0.0
Release:        14%{?dist}
Summary:        Tablet mode, keyboard, and sensor recovery daemons for Xiaomi Pad 5 (nabu)
License:        GPL-2.0-only AND GPL-2.0-or-later
URL:            https://github.com/Kumar-Jy/nabu-pkgs

BuildRequires:  gcc
Requires:       iio-sensor-proxy
Requires:       hexagonrpcd
Requires:       psmisc
Requires(post): systemd

%description
Tablet mode daemon, keyboard toggle, sensor recovery, and udev rules for
Xiaomi Pad 5 (nabu).

%build
gcc -O2 -Wall -Wextra %{_sourcedir}/nabu-tablet-mode.c -o nabu-tablet-mode

%install
install -Dm755 nabu-tablet-mode %{buildroot}/usr/local/libexec/nabu-tablet-mode
install -Dm755 %{_sourcedir}/nabu-tablet-toggle %{buildroot}%{_bindir}/nabu-tablet-toggle
install -Dm755 %{_sourcedir}/nabu-keyboard-toggle %{buildroot}%{_bindir}/nabu-keyboard-toggle
install -Dm644 %{_sourcedir}/xiaomi-keyboard.conf %{buildroot}%{_tmpfilesdir}/xiaomi-keyboard.conf
install -Dm644 %{_sourcedir}/nabu-tablet-mode.conf %{buildroot}%{_sysconfdir}/nabu-tablet-mode.conf
install -Dm644 %{_sourcedir}/nabu-tablet-toggle.desktop %{buildroot}%{_datadir}/applications/nabu-tablet-toggle.desktop
install -Dm644 %{_sourcedir}/nabu-tablet-mode.service %{buildroot}%{_unitdir}/nabu-tablet-mode.service
install -Dm755 %{_sourcedir}/nabu-sensors-resume.sh %{buildroot}/usr/lib/systemd/system-sleep/nabu-sensors-resume.sh
install -Dm755 %{_sourcedir}/nabu-sensors-recover %{buildroot}%{_libexecdir}/nabu-sensors-recover
install -Dm644 %{_sourcedir}/90-nabu-ssc-accelerometer.rules %{buildroot}%{_udevrulesdir}/90-nabu-ssc-accelerometer.rules
install -Dm644 %{_sourcedir}/60-stylus-idtp9418.rules %{buildroot}%{_udevrulesdir}/60-stylus-idtp9418.rules
install -Dm644 %{_sourcedir}/nabu-ssc.conf %{buildroot}%{_unitdir}/iio-sensor-proxy.service.d/nabu-ssc.conf
install -Dm644 %{_sourcedir}/ChangeLog %{buildroot}%{_docdir}/%{name}/ChangeLog

%post
if [ -d /run/systemd/system ]; then
    systemctl daemon-reload >/dev/null 2>&1 || true
    systemctl enable nabu-tablet-mode.service >/dev/null 2>&1 || true
    systemctl try-restart nabu-tablet-mode.service >/dev/null 2>&1 || true
else
    systemctl --root=/ enable nabu-tablet-mode.service >/dev/null 2>&1 || true
fi
systemd-tmpfiles --create %{_tmpfilesdir}/xiaomi-keyboard.conf >/dev/null 2>&1 || true

%files
%doc %{_docdir}/%{name}/ChangeLog
/usr/local/libexec/nabu-tablet-mode
%{_bindir}/nabu-tablet-toggle
%{_bindir}/nabu-keyboard-toggle
%{_tmpfilesdir}/xiaomi-keyboard.conf
%config(noreplace) %{_sysconfdir}/nabu-tablet-mode.conf
%{_datadir}/applications/nabu-tablet-toggle.desktop
%{_unitdir}/nabu-tablet-mode.service
/usr/lib/systemd/system-sleep/nabu-sensors-resume.sh
%{_libexecdir}/nabu-sensors-recover
%{_udevrulesdir}/90-nabu-ssc-accelerometer.rules
%{_udevrulesdir}/60-stylus-idtp9418.rules
%{_unitdir}/iio-sensor-proxy.service.d/nabu-ssc.conf
