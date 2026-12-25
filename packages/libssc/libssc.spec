Name:           libssc
Version:        0.4.4
Release:        3%{?dist}
Summary:        Library for exposing Qualcomm Sensor Core sensors to Linux
License:        GPL-3.0-or-later
URL:            https://codeberg.org/DylanVanAssche/libssc

BuildRequires:  git
BuildRequires:  meson
BuildRequires:  ninja-build
BuildRequires:  gcc
BuildRequires:  pkgconf-pkg-config
BuildRequires:  glib2-devel
BuildRequires:  libqmi-devel
BuildRequires:  libqrtr-glib-devel
BuildRequires:  protobuf-c-devel
BuildRequires:  protobuf-c-compiler

%description
Library for exposing Qualcomm Sensor Core (SSC) sensors to Linux.

%prep
rm -rf src
git clone --depth 1 --branch v%{version} https://codeberg.org/DylanVanAssche/libssc.git src
EXPECTED_COMMIT="0cf77b93b55752da34dca2dcecc06fca8665184b"
ACTUAL_COMMIT=$(git -C src rev-parse HEAD)
[ "$ACTUAL_COMMIT" = "$EXPECTED_COMMIT" ] || exit 1
cd src
sed -i "/subdir('mocking')/d; /subdir('tests')/d" meson.build
patch -p1 -i %{_sourcedir}/0001-report-handler-lifecycle-fixes.patch
patch -p1 -i %{_sourcedir}/0002-rotation-vector-gravity.patch
sed -i 's/guint report_id;/gulong report_id;/' src/libssc-sensor.c

%build
cd src
meson setup build --prefix=%{_prefix} --libdir=%{_libdir} --buildtype=release
ninja -C build

%install
cd src
DESTDIR=%{buildroot} ninja -C build install

%files
%{_bindir}/*
%{_libdir}/lib*.so*
%{_libdir}/pkgconfig/*.pc
%{_includedir}/*
