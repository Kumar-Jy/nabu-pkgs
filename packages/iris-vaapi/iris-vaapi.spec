Name:           iris-vaapi
Version:        0.2.0
Release:        8%{?dist}
Summary:        Qualcomm SM8150 Iris VA-API hardware video decode driver & browser config
License:        GPL-2.0-or-later
URL:            https://github.com/CFM880/iris-vaapi

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  binutils
BuildRequires:  pkgconf-pkg-config
BuildRequires:  libva-devel
BuildRequires:  libdrm-devel
BuildRequires:  vulkan-loader-devel
BuildRequires:  vulkan-headers
BuildRequires:  curl
BuildRequires:  tar
Requires:       libva
Requires:       libdrm
Requires:       vulkan-loader
Recommends:     mesa-vulkan-drivers

%description
Hardware VA-API video decode acceleration for Qualcomm SM8150 Iris VPU on
Xiaomi Pad 5 (nabu), supporting H.264, VP9, and HEVC codecs.

Preconfigures hardware video decode acceleration for Google Chrome, Brave,
and Mozilla Firefox out of the box.

%prep
rm -rf src
mkdir -p src
curl -fsSL "https://github.com/CFM880/iris-vaapi/archive/b0ef8f7512321d36d52e4a1a52fd3eb0eec9a107.tar.gz" | tar -xz -C src --strip-components=1
cd src
for p in %{_sourcedir}/00*.patch; do
    [ -f "$p" ] && patch -p1 -i "$p"
done

%build
cd src
pkg-config --exists vulkan || { echo "ERROR: vulkan.pc missing (install vulkan-loader-devel)" >&2; exit 1; }
make %{?_smp_mflags} CC=gcc DRIVERDIR=%{_libdir}/dri
readelf -d build/vpu_drv_video.so | grep -q 'libvulkan\.so' || { echo "ERROR: driver built without Vulkan" >&2; exit 1; }

%install
cd src
install -Dm755 build/vpu_drv_video.so %{buildroot}%{_libdir}/dri/vpu_drv_video.so
ln -s vpu_drv_video.so %{buildroot}%{_libdir}/dri/iris_drv_video.so
ln -s vpu_drv_video.so %{buildroot}%{_libdir}/dri/msm_drm_drv_video.so
ln -s vpu_drv_video.so %{buildroot}%{_libdir}/dri/msm_drv_video.so

install -Dm644 %{_sourcedir}/99-iris-vaapi.conf %{buildroot}%{_sysconfdir}/modprobe.d/99-iris-vaapi.conf
install -Dm644 %{_sourcedir}/99-iris-dmaheap.rules %{buildroot}%{_udevrulesdir}/99-iris-dmaheap.rules

install -Dm644 %{_sourcedir}/99-iris.conf %{buildroot}%{_sysconfdir}/environment.d/99-iris.conf
install -Dm644 %{_sourcedir}/99-iris.sh %{buildroot}%{_sysconfdir}/profile.d/99-iris.sh

install -Dm644 %{_sourcedir}/iris-vaapi.js %{buildroot}%{_libdir}/firefox/defaults/pref/iris-vaapi.js
install -Dm644 %{_sourcedir}/policies.json %{buildroot}%{_sysconfdir}/firefox/policies/policies.json

install -Dm644 %{_sourcedir}/google-chrome.desktop %{buildroot}/usr/local/share/applications/google-chrome.desktop
install -Dm644 %{_sourcedir}/google-chrome.desktop %{buildroot}/usr/local/share/applications/com.google.Chrome.desktop
install -Dm644 %{_sourcedir}/brave-browser.desktop %{buildroot}/usr/local/share/applications/brave-browser.desktop

install -Dm755 %{_sourcedir}/google-chrome-wrapper %{buildroot}/usr/local/bin/google-chrome-stable
ln -s google-chrome-stable %{buildroot}/usr/local/bin/google-chrome
install -Dm755 %{_sourcedir}/brave-wrapper %{buildroot}/usr/local/bin/brave-browser
ln -s brave-browser %{buildroot}/usr/local/bin/brave

%post
if command -v udevadm >/dev/null 2>&1; then
    udevadm control --reload-rules || true
    udevadm trigger --subsystem-match=dma_heap || true
fi

%files
%{_libdir}/dri/vpu_drv_video.so
%{_libdir}/dri/iris_drv_video.so
%{_libdir}/dri/msm_drm_drv_video.so
%{_libdir}/dri/msm_drv_video.so
%config(noreplace) %{_sysconfdir}/modprobe.d/99-iris-vaapi.conf
%{_udevrulesdir}/99-iris-dmaheap.rules
%config(noreplace) %{_sysconfdir}/environment.d/99-iris.conf
%config(noreplace) %{_sysconfdir}/profile.d/99-iris.sh
%{_libdir}/firefox/defaults/pref/iris-vaapi.js
%config(noreplace) %{_sysconfdir}/firefox/policies/policies.json
/usr/local/share/applications/google-chrome.desktop
/usr/local/share/applications/com.google.Chrome.desktop
/usr/local/share/applications/brave-browser.desktop
/usr/local/bin/google-chrome-stable
/usr/local/bin/google-chrome
/usr/local/bin/brave-browser
/usr/local/bin/brave
