Name:           camera-studio
Version:        1.0.6
Release:        6%{?dist}
Summary:        Full-fledged camera and video studio for Xiaomi Pad 5 (nabu)
License:        MIT
URL:            https://github.com/Kumar-Jy/nabu-pkgs
BuildArch:      noarch

Requires:       python3
Requires:       python3-gobject
Requires:       python3-pillow
Requires:       libadwaita
Requires:       gtk4
Requires:       gstreamer1
Requires:       gstreamer1-plugins-base
Requires:       gstreamer1-plugins-good
Requires:       gstreamer1-plugins-ugly-free
Requires:       gstreamer1-plugin-gtk4
Requires:       libcamera-gstreamer
Requires:       libcamera-ipa
Requires:       libcamera-tools
Requires:       v4l-utils
Requires:       iio-sensor-proxy
Requires:       hicolor-icon-theme
Recommends:     pipewire
Recommends:     pipewire-plugin-libcamera
Recommends:     pipewire-gstreamer
Recommends:     libcanberra
Provides:       pro-camera = %{version}-%{release}
Provides:       cam-studio = %{version}-%{release}

%description
GTK4/Libadwaita camera application for Xiaomi Pad 5 (nabu) with real-time
tablet orientation tracking, VCM autofocus, manual exposure/gain, and gallery.

%install
install -Dm755 %{_sourcedir}/camera-studio %{buildroot}%{_bindir}/camera-studio
ln -sf camera-studio %{buildroot}%{_bindir}/pro-camera
ln -sf camera-studio %{buildroot}%{_bindir}/cam-studio
install -Dm644 %{_sourcedir}/camera-studio.desktop %{buildroot}%{_datadir}/applications/camera-studio.desktop
install -Dm644 %{_sourcedir}/camera-studio.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/camera-studio.svg
install -Dm644 %{_sourcedir}/camera-studio.svg %{buildroot}%{_datadir}/pixmaps/camera-studio.svg
install -Dm644 %{_sourcedir}/90-camera-flash.rules %{buildroot}%{_udevrulesdir}/90-camera-flash.rules
install -Dm644 %{_sourcedir}/LICENSE %{buildroot}%{_licensedir}/%{name}/LICENSE
install -Dm644 %{_sourcedir}/README.md %{buildroot}%{_docdir}/%{name}/README.md

%files
%license %{_licensedir}/%{name}/LICENSE
%doc %{_docdir}/%{name}/README.md
%{_bindir}/camera-studio
%{_bindir}/pro-camera
%{_bindir}/cam-studio
%{_datadir}/applications/camera-studio.desktop
%{_datadir}/icons/hicolor/scalable/apps/camera-studio.svg
%{_datadir}/pixmaps/camera-studio.svg
%{_udevrulesdir}/90-camera-flash.rules
