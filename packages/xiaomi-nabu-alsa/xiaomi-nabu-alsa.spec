Name:           xiaomi-nabu-alsa
Version:        1.2
Release:        6%{?dist}
Summary:        ALSA UCM configuration and speaker protection for Xiaomi Pad 5 (nabu)
License:        MIT
URL:            https://github.com/Kumar-Jy/nabu-pkgs
BuildArch:      noarch

Requires:       alsa-ucm
Requires:       ladspa-swh-plugins

%description
ALSA UCM configuration, PipeWire quantum/protection rules, and WirePlumber
routing for Xiaomi Pad 5 (nabu) quad speakers.

%install
mkdir -p %{buildroot}/etc %{buildroot}/usr
cp -a %{_sourcedir}/etc/* %{buildroot}/etc/
cp -a %{_sourcedir}/usr/* %{buildroot}/usr/

%files
/etc/pipewire/pipewire.conf.d/10-quantum.conf
/etc/pipewire/pipewire.conf.d/99-nabu-speaker-protection.conf
/etc/pipewire/pipewire-pulse.conf.d/50-browsers.conf
/etc/pipewire/pipewire-pulse.conf.d/50-waydroid.conf
/etc/wireplumber/wireplumber.conf.d/50-nabu-alsa.conf
/usr/share/alsa/ucm2/conf.d/sm8150/sm8150.conf
/usr/share/alsa/ucm2/Xiaomi/nabu/HiFi.conf
