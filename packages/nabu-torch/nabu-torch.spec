Name:           nabu-torch
Version:        1.0.0
Release:        2%{?dist}
Summary:        Hardware camera flashlight controller for Xiaomi Pad 5 (nabu)
License:        MIT
URL:            https://github.com/Kumar-Jy/nabu-pkgs
BuildArch:      noarch

Requires:       python3
Requires:       python3-gobject
Requires:       libadwaita
Requires:       gtk4
Requires:       hicolor-icon-theme
Provides:       flashlight

%description
Hardware camera flashlight controller with intensity control for Xiaomi Pad 5 (nabu).

%install
install -Dm755 %{_sourcedir}/torch %{buildroot}%{_bindir}/torch
ln -sf torch %{buildroot}%{_bindir}/nabu-torch
ln -sf torch %{buildroot}%{_bindir}/flashlight
install -Dm644 %{_sourcedir}/torch.desktop %{buildroot}%{_datadir}/applications/torch.desktop
install -Dm644 %{_sourcedir}/torch.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/torch.svg
install -Dm644 %{_sourcedir}/torch.svg %{buildroot}%{_datadir}/pixmaps/torch.svg
install -Dm644 %{_sourcedir}/90-torch.rules %{buildroot}%{_udevrulesdir}/90-torch.rules
install -Dm644 %{_sourcedir}/LICENSE %{buildroot}%{_licensedir}/%{name}/LICENSE
install -Dm644 %{_sourcedir}/README.md %{buildroot}%{_docdir}/%{name}/README.md

%package -n torch
Summary:        Hardware camera flashlight and torch controller (metapackage)
Requires:       %{name} = %{version}-%{release}

%description -n torch
Metapackage that installs the nabu-torch hardware camera flashlight controller.

%files
%license %{_licensedir}/%{name}/LICENSE
%doc %{_docdir}/%{name}/README.md
%{_bindir}/torch
%{_bindir}/nabu-torch
%{_bindir}/flashlight
%{_datadir}/applications/torch.desktop
%{_datadir}/icons/hicolor/scalable/apps/torch.svg
%{_datadir}/pixmaps/torch.svg
%{_udevrulesdir}/90-torch.rules

%files -n torch
