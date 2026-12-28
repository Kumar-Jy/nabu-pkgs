%global pkver 6.8.4

Name:           plasma-keyboard-full-layout
Version:        1.3.0
Release:        1%{?dist}
Summary:        Full-size two-page Plasma Keyboard layouts with working modifier chords
License:        GPL-3.0-only
URL:            https://invent.kde.org/plasma/plasma-keyboard
ExclusiveArch:  aarch64

Requires:       plasma-keyboard
Requires:       qt6-qtvirtualkeyboard
Requires(post): kf6-kconfig
Requires(post): util-linux

BuildRequires:  cmake
BuildRequires:  extra-cmake-modules >= 6.30.0
BuildRequires:  gcc-c++
BuildRequires:  gettext
BuildRequires:  ninja-build
BuildRequires:  pkgconf-pkg-config
BuildRequires:  qt6-qtbase-devel >= 6.11.0
BuildRequires:  qt6-qtbase-private-devel >= 6.11.0
BuildRequires:  qt6-qtdeclarative-devel >= 6.11.0
BuildRequires:  qt6-qtvirtualkeyboard-devel >= 6.11.0
BuildRequires:  kf6-kcoreaddons-devel >= 6.30.0
BuildRequires:  kf6-ki18n-devel >= 6.30.0
BuildRequires:  kf6-kcmutils-devel >= 6.30.0
BuildRequires:  kf6-kconfig-devel >= 6.30.0
BuildRequires:  kf6-kcrash-devel >= 6.30.0
BuildRequires:  libplasma-devel >= 6.8.0
BuildRequires:  libxkbcommon-devel
BuildRequires:  wayland-devel
BuildRequires:  qt6-qtwayland-devel >= 6.11.0
BuildRequires:  wayland-protocols-devel
BuildRequires:  patch
BuildRequires:  curl
BuildRequires:  gzip
BuildRequires:  tar

%description
Full-size two-page on-screen keyboard layouts for Plasma Keyboard (en_US plus
30 other locales, including Thai and two Hindi layouts) with function and
navigation keys, working modifier chords, and a globe key for language
switching. The stock plasma-keyboard package stays installed and untouched;
the patched keyboard is installed as plasma-keyboard-nabu under /usr/local.

%prep
rm -rf src build plasma-keyboard-v%{pkver}.tar.gz
curl -fsSL "https://invent.kde.org/plasma/plasma-keyboard/-/archive/v%{pkver}/plasma-keyboard-v%{pkver}.tar.gz" \
    -o plasma-keyboard-v%{pkver}.tar.gz
echo "f3669b9623bed09388061735d345d86ed94b75640d49c795c8f97b2805761659  plasma-keyboard-v%{pkver}.tar.gz" | sha256sum -c -
tar -xzf plasma-keyboard-v%{pkver}.tar.gz --strip-components=1
patch -Np1 -i %{_sourcedir}/plasma-keyboard-chords.patch

%build
cmake -S . -B build -G Ninja \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX=/usr \
    -DBUILD_TESTING=OFF
cmake --build build

%install
layoutdir=%{buildroot}/usr/local/share/plasma/keyboard/layouts
install -d "$layoutdir/en_US"

# Install override layouts as real directories before creating stock symlinks.
for locale in fr_FR de_DE es_ES it_IT pt_BR nl_NL sv_SE da_DK fi_FI pl_PL \
              cs_CZ el_GR hu_HU tr_TR ru_RU uk_UA th_TH \
              en_GB eo et_EE hr_HR id_ID ms_MY nb_NO sq_AL bg_BG es_MX pt_PT \
              hi_IN hi_IN_inscript; do
    install -d "$layoutdir/$locale"
    install -m644 "%{_sourcedir}/$locale.qml" "$layoutdir/$locale/main.qml"
    install -m644 "%{_sourcedir}/FullKey.qml" "$layoutdir/$locale/FullKey.qml"
    for m in dialpad digits handwriting main numbers symbols; do
        install -m644 /dev/null "$layoutdir/$locale/$m.fallback"
    done
done

# Link every stock layout so only the overridden ones are replaced.
[ -d src/layouts ] || { echo "ERROR: source layouts directory not found" >&2; exit 1; }
for d in $(find src/layouts -mindepth 1 -maxdepth 1 -type d | sort); do
    name=$(basename "$d")
    [ "$name" = "en_US" ] && continue
    case " fr_FR de_DE es_ES it_IT pt_BR nl_NL sv_SE da_DK fi_FI pl_PL cs_CZ el_GR hu_HU tr_TR ru_RU uk_UA th_TH en_GB eo et_EE hr_HR id_ID ms_MY nb_NO sq_AL bg_BG es_MX pt_PT hi_IN hi_IN_inscript " in
        *" $name "*) continue ;;
    esac
    ln -s "/usr/share/plasma/keyboard/layouts/$name" "$layoutdir/$name"
done

install -m644 "%{_sourcedir}/main.qml" "%{_sourcedir}/FullKey.qml" "$layoutdir/en_US/"
for m in dialpad digits handwriting main numbers symbols; do
    install -m644 /dev/null "$layoutdir/en_US/$m.fallback"
done

install -Dm755 build/bin/plasma-keyboard %{buildroot}/usr/local/bin/plasma-keyboard-nabu
install -Dm644 "%{_sourcedir}/org.kde.plasma.keyboard.nabu.desktop" \
    %{buildroot}/usr/local/share/applications/org.kde.plasma.keyboard.nabu.desktop
install -Dm644 LICENSES/GPL-3.0-only.txt \
    %{buildroot}%{_licensedir}/%{name}/GPL-3.0-only.txt
install -Dm644 "%{_sourcedir}/README.md" \
    %{buildroot}%{_docdir}/%{name}/README.md

%post
DESKTOP=/usr/local/share/applications/org.kde.plasma.keyboard.nabu.desktop
if [ "$1" -eq 1 ]; then
    for home in /home/*; do
        [ -d "$home" ] || continue
        user=$(basename "$home")
        id "$user" >/dev/null 2>&1 || continue
        [ -f "$home/.config/kwinrc" ] || continue
        grep -q "^InputMethod=$DESKTOP\$" "$home/.config/kwinrc" && continue
        runuser -u "$user" -- kwriteconfig6 --file kwinrc --group Wayland \
            --key InputMethod "$DESKTOP" >/dev/null 2>&1 || true
    done
fi
cat <<'EOF'
The full-size Plasma Keyboard layout and patched keyboard are installed.
Select it in KWin with:
  kwriteconfig6 --file kwinrc --group Wayland --key InputMethod --notify \
      /usr/local/share/applications/org.kde.plasma.keyboard.nabu.desktop
Log out and back in to apply. Configure languages in System Settings ->
Input & Output -> Virtual Keyboard -> Languages.
EOF

%postun
if [ "$1" -eq 0 ]; then
cat <<'EOF'
The full-size Plasma Keyboard add-on has been removed. If the on-screen
keyboard does not appear, point KWin back at the stock keyboard:
  kwriteconfig6 --file kwinrc --group Wayland --key InputMethod --notify \
      /usr/share/applications/org.kde.plasma.keyboard.desktop
EOF
fi

%files
%license %{_licensedir}/%{name}/GPL-3.0-only.txt
%doc %{_docdir}/%{name}/README.md
/usr/local/bin/plasma-keyboard-nabu
/usr/local/share/applications/org.kde.plasma.keyboard.nabu.desktop
/usr/local/share/plasma/keyboard/layouts

%changelog
* Mon Dec 28 2026 Kumar-Jy <20044626+Kumar-Jy@users.noreply.github.com> - 1.3.0-1
- Initial Fedora package ported from the Arch package
