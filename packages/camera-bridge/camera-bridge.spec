Name:           camera-bridge
Version:        1.1.0
Release:        4%{?dist}
Summary:        V4L2 loopback camera bridge for Xiaomi Pad 5 (nabu)
License:        MIT
URL:            https://github.com/Kumar-Jy/nabu-pkgs
BuildArch:      noarch

Requires:       gstreamer1
Requires:       gstreamer1-plugins-base
Requires:       gstreamer1-plugins-good
Requires:       gstreamer1-plugin-libcamera
Requires:       libcamera
Requires:       v4l-utils
Recommends:     v4l2loopback

%description
Zero-config V4L2 loopback bridge exposing Xiaomi Pad 5 (nabu) front and back
cameras to V4L2/WebRTC applications with automatic camera switching.

%install
install -Dm755 %{_sourcedir}/nabu-camera-manager %{buildroot}%{_bindir}/nabu-camera-manager
install -Dm755 %{_sourcedir}/camera-bridge %{buildroot}%{_bindir}/camera-bridge
install -Dm644 %{_sourcedir}/nabu-camera-manager.service %{buildroot}%{_userunitdir}/nabu-camera-manager.service
install -Dm644 %{_sourcedir}/nabu-v4l2loopback.conf %{buildroot}%{_modprobedir}/nabu-v4l2loopback.conf
install -Dm644 %{_sourcedir}/nabu-v4l2loopback-load.conf %{buildroot}%{_modulesloaddir}/nabu-v4l2loopback.conf
install -Dm644 %{_sourcedir}/99-nabu-camera-loopback.rules %{buildroot}%{_udevrulesdir}/99-nabu-camera-loopback.rules
install -Dm644 %{_sourcedir}/README.md %{buildroot}%{_docdir}/%{name}/README.md
install -Dm644 %{_sourcedir}/LICENSE %{buildroot}%{_licensedir}/%{name}/LICENSE

%files
%license %{_licensedir}/%{name}/LICENSE
%doc %{_docdir}/%{name}/README.md
%{_bindir}/nabu-camera-manager
%{_bindir}/camera-bridge
%{_userunitdir}/nabu-camera-manager.service
%{_modprobedir}/nabu-v4l2loopback.conf
%{_modulesloaddir}/nabu-v4l2loopback.conf
%{_udevrulesdir}/99-nabu-camera-loopback.rules
