Name:           v4l2loopback
Version:        0.15.4
Release:        1%{?dist}
Summary:        V4L2 loopback kernel module for Xiaomi Pad 5 (nabu)
License:        GPL-2.0-only
URL:            https://github.com/v4l2loopback/v4l2loopback
ExclusiveArch:  aarch64

# The exact kernel uname release is passed by build-rpm-packages.sh after the
# matching nabu kernel-devel/kernel-headers RPMs have been staged. Fall back to
# the single installed kernel headers tree for manual builds.
%{!?kernel_release:%global kernel_release %(ls -1 /usr/src/kernels 2>/dev/null | sort -V | tail -n1)}

Requires:       kernel-%{kernel_release}
Requires(post): kmod
Requires(postun): kmod
BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  binutils
BuildRequires:  curl
BuildRequires:  tar
BuildRequires:  xz

%description
Out-of-tree V4L2 loopback kernel module built against the exact Xiaomi Pad 5
(nabu) Fedora kernel headers (%{kernel_release}). Required by camera-bridge to
expose the front and back cameras as V4L2 devices.

%prep
rm -rf src v4l2loopback.tar.gz
curl -fsSL "https://github.com/v4l2loopback/v4l2loopback/archive/0f9ee86760b7f2bea174b7e3e7a1d38845da0ab4.tar.gz" -o v4l2loopback.tar.gz
echo "de8a144146c3322bc1a882ecc60e6eec8a33e5aa4c46e07d8357e21547e1c11d  v4l2loopback.tar.gz" | sha256sum -c -
mkdir -p src
tar -xzf v4l2loopback.tar.gz -C src --strip-components=1

%build
[ -n "%{kernel_release}" ] || { echo "ERROR: kernel_release is empty (install matching kernel-devel headers first)" >&2; exit 1; }
[ -d "/usr/src/kernels/%{kernel_release}" ] || { echo "ERROR: missing kernel headers for %{kernel_release}" >&2; exit 1; }
cd src
make KERNEL_DIR="/usr/src/kernels/%{kernel_release}" v4l2loopback.ko
test -f v4l2loopback.ko
if command -v modinfo >/dev/null 2>&1; then
    modinfo -F vermagic v4l2loopback.ko | grep -q "^%{kernel_release} " || {
        echo "ERROR: v4l2loopback.ko was not built for %{kernel_release}" >&2
        exit 1
    }
fi

%install
install -Dm644 src/v4l2loopback.ko %{buildroot}/usr/lib/modules/%{kernel_release}/extra/v4l2loopback.ko
install -Dm644 src/COPYING %{buildroot}%{_licensedir}/%{name}/COPYING
install -Dm644 src/README.md %{buildroot}%{_docdir}/%{name}/README.md

%post
/usr/sbin/depmod -a %{kernel_release}

%postun
if [ -d /usr/lib/modules/%{kernel_release} ]; then
    /usr/sbin/depmod -a %{kernel_release} >/dev/null 2>&1 || true
fi

%files
%license %{_licensedir}/%{name}/COPYING
%doc %{_docdir}/%{name}/README.md
/usr/lib/modules/%{kernel_release}/extra/v4l2loopback.ko

%changelog
* Sat Dec 26 2026 Kumar-Jy <20044626+Kumar-Jy@users.noreply.github.com> - 0.15.4-1
- Initial Fedora package for the nabu kernel track
