Name:           nabu-wifi-mfp
Version:        1
Release:        1%{?dist}
Summary:        Temporary ath10k MFP metadata fix for Xiaomi Pad 5 (nabu)
License:        MIT
URL:            https://github.com/Kumar-Jy/nabu-pkgs
BuildArch:      noarch
Source0:        nabu-wifi-mfp
Requires:       python3
Requires:       atheros-firmware
Requires:       policycoreutils

%description
Enable the existing ath10k MFP peer flag only for the tested combination
of Nabu radio firmware and WCN3990 metadata. Generate the override locally
and withdraw it when either firmware package changes to new files.

%install
install -Dm755 %{SOURCE0} %{buildroot}%{_libexecdir}/%{name}

%triggerin -- atheros-firmware, xiaomi-nabu-firmware
%{_libexecdir}/%{name} sync

%triggerpostun -- atheros-firmware, xiaomi-nabu-firmware
%{_libexecdir}/%{name} sync

%preun
if [ "$1" -eq 0 ]; then
    %{_libexecdir}/%{name} remove
fi

%files
%{_libexecdir}/%{name}
