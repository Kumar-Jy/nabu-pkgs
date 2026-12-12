# Packages Directory

This document lists all packages available in the `[nabu]` Arch Linux ARM repository for the **Xiaomi Pad 5 (nabu)** in a tabular format, including package names, install commands, and descriptions of what each package is for.

---

## Adding the Repository

Before installing any packages, ensure the `[nabu]` repository is configured in `/etc/pacman.conf`:

```ini
[nabu]
SigLevel = Never
Server = https://github.com/Kumar-Jy/nabu-pkgs/releases/download/repo
```

Synchronize the package database:

```bash
sudo pacman -Syu
```

---

## 1. System & Display Managers

| Package | Install Command | What is this for? |
| :--- | :--- | :--- |
| **`sddm-nabu`** | `sudo pacman -S sddm-nabu` | Patched SDDM display manager for Xiaomi Pad 5. Fixes the black screen on "Switch User" after autologin by preventing VT 1 TTY allocation collision (`STRINGIFY` fix) and allowing session reuse for `sddm-autologin`. Provides and replaces upstream `sddm`. |
| **`upower-nncc`** | `sudo pacman -S upower-nncc` | Patched UPower power management daemon for Xiaomi Pad 5. Corrects battery capacity, charging status, and power metrics from the PM8150B fuel gauge PMIC. Replaces upstream `upower`. |

---

## 2. Hardware Video Acceleration & Media

| Package | Install Command | What is this for? |
| :--- | :--- | :--- |
| **`iris-vaapi`** | `sudo pacman -S iris-vaapi` | VA-API hardware video decode driver for the Qualcomm Snapdragon 860 (SM8150) Iris VPU (H.264, HEVC 10-bit, VP9). Pinned to Fluster test-validated builds. |
| **`ffmpeg-iris`** | `sudo pacman -S ffmpeg-iris` | Self-contained FFmpeg build with Qualcomm Iris V4L2 mem2mem + DRM-Prime P010 (10-bit) hardware decoding. Isolated in `/usr/lib/iris-ffmpeg` with `ffmpeg-iris` and `ffprobe-iris` companion wrappers so it never conflicts with system FFmpeg. |
| **`mpv-iris`** | `sudo pacman -S mpv-iris` | Dedicated MPV launcher configured for Qualcomm Iris hardware video decode via `--hwdec=v4l2m2m` and `--vo=dmabuf-wayland` using the `ffmpeg-iris` libraries. |
| **`vlc-nabu`** | `sudo pacman -S vlc-nabu` | Hardware-accelerated VLC player launcher and dependencies for Xiaomi Pad 5. Configures VLC with Qualcomm Iris VA-API hardware decoding and installs a ready-to-use desktop application shortcut. |
| **`pipewire-libcamera`** | `sudo pacman -S pipewire-libcamera` | Patched PipeWire libcamera source for Xiaomi Pad 5. Applies Camera Studio's device-rotation mapping at OS level through `VideoTransform` metadata so third-party camera apps follow portrait/landscape changes without a separate utility. Replaces the upstream package. |
| **`gst-plugin-libcamera`** | `sudo pacman -S gst-plugin-libcamera` | Patched GStreamer libcamera plugin for Xiaomi Pad 5. Publishes `GST_TAG_IMAGE_ORIENTATION` from screen geometry and the accelerometer proxy so camera apps and `videoflip video-direction=auto` follow device rotation. Replaces the upstream package. |

---

## 3. Audio & Device Firmware

| Package | Install Command | What is this for? |
| :--- | :--- | :--- |
| **`alsa-ucm-conf-xiaomi-nabu`** | `sudo pacman -S alsa-ucm-conf-xiaomi-nabu` | Custom ALSA Use Case Manager (UCM) profile for Xiaomi Pad 5. Configures 4-channel surround playback across all 4 speakers (Cirrus CS35L41 amplifiers), tuned analog volume headroom, and PipeWire quantum/buffer alignment rules for Waydroid and container audio. |
| **`linux-firmware-xiaomi-nabu`** | `sudo pacman -S linux-firmware-xiaomi-nabu` | Complete hardware firmware package for Xiaomi Pad 5 (Qualcomm DSP, ADSP, SLPI sensor island, Adreno 640 GPU, Bluetooth, and Wi-Fi blobs). |

---

## 4. Qualcomm Subsystems & Sensors

| Package | Install Command | What is this for? |
| :--- | :--- | :--- |
| **`hexagonrpcd`** | `sudo pacman -S hexagonrpcd` | FastRPC reverse-listener service connecting Linux userspace to the Snapdragon SLPI (Sensor Low Power Island) filesystem. Required for hardware accelerometer, ambient light, and gyroscope sensors. |
| **`iio-sensor-proxy`** | `sudo pacman -S iio-sensor-proxy` | Accelerometer, ambient light, and orientation sensor proxy with SSC discovery retry and D-Bus broadcast signal fixes for Snapdragon SLPI. |
| **`qrtr`** | `sudo pacman -S qrtr` | Qualcomm IPC Router userspace routing daemon managing `AF_QIPCRTR` communication with modem and DSP coprocessors. |
| **`rmtfs`** | `sudo pacman -S rmtfs` | Qualcomm Remote Filesystem daemon managing modem and DSP access to storage partition sectors and EFS calibration files. |
| **`tqftpserv`** | `sudo pacman -S tqftpserv` | Qualcomm TFTP server over QRTR/QMI for firmware and memory configuration transfers to DSP subsystems. |
| **`nabu-pmac`** | `sudo pacman -S nabu-pmac` | Generates a persistent, deterministic Wi-Fi MAC address derived from the tablet's unique motherboard serial number to prevent randomized MACs on boot. |
| **`nabu-tablet-mode`** | `sudo pacman -S nabu-tablet-mode` | Exposes Nabu's tablet mode switch to GNOME/Mutter (auto-rotation, on-screen keyboard) and a post-suspend resume hook that restores orientation and sensor tracking for GNOME and KDE Plasma after waking from sleep. |

---

## 5. Display & External Monitors

| Package | Install Command | What is this for? |
| :--- | :--- | :--- |
| **`displaylink`** | `sudo pacman -S displaylink` | DisplayLink Manager userspace driver for USB external video adapters, docking stations, and multi-monitor setups. |
| **`evdi-dkms`** | `sudo pacman -S evdi-dkms` | Extensible Virtual Display Interface (EVDI) DKMS kernel module required by DisplayLink for rendering and routing external displays. |

---

## 6. Kernel & Drivers

Stable remains `linux-nabu` / `linux-nabu-headers`. Opt into release candidates
with `sudo pacman -Syu linux-nabu-rc linux-nabu-rc-headers`; return to stable
with `sudo pacman -Syu linux-nabu linux-nabu-headers`. Accept removal of the
conflicting track and reboot. Both tracks share the boot files and cannot
be installed together. RC packages do not replace stable during normal updates.

| Package | Install Command | What is this for? |
| :--- | :--- | :--- |
| **`linux-nabu-rc`** | `sudo pacman -Syu linux-nabu-rc linux-nabu-rc-headers` | Opt-in Linux 7.4 release candidates from `nabu/7.4.y`, imported from Linux CI. Conflicts with stable; does not provide or replace `linux-nabu`. Available after the first RC import is published. |
| **`linux-nabu-73`** | `sudo pacman -S linux-nabu linux-nabu-headers` | Mainline Linux 7.3.6 (7.3.6-1) kernel for Xiaomi Pad 5 (SM8150). Features upstream Linux 7.3.6, Iris s2idle suspend teardown fix (prevents -110 timeouts after wake), cgroup v2 RT audio fix (CONFIG_RT_GROUP_SCHED disabled for rtkit/PipeWire), Iris VAAPI decode fix (sm8150 firmware_desc) and instance refcounting, Iris VP9 1080p/2K/4K hardware decode up to 135fps, native dual-core Iris VPU video decode/encode (SM8150 IOVA fix), early Adreno 640 zap shader bundling (eliminates boot DRM errors), default suspend to s2idle (prevents auto-wake on deep), Novatek NT36523 60Hz/120Hz display mode switching fix, PM8150B BMS charging status reporting fix, s2idle suspend grace window, keyboard pinctrl stability, PM8150B SMB5 charging (50 mA steps & Type-C Rp advertising), LN8000 33W direct fast charge, idtp9418 wireless pen charging poll fix, quad CS35L41 speaker routing, Novatek NT36523 touchscreen + pen, and SLPI FastRPC. Prebuilt and imported from Linux CI. |
| **`linux-nabu-72`** | `sudo pacman -S linux-nabu-72 linux-nabu-72-headers` | Mainline Linux 7.2.11 kernel for Xiaomi Pad 5 (SM8150). Features DTS, Novatek NT36523 touchscreen + stylus pen, quad CS35L41 speaker routing, PM8150B charging, Renesas IDTP9418 wireless stylus charging, Iris VPU, and SLPI FastRPC. Prebuilt and imported from Linux CI. |
<!-- | **`linux-nabu-614`** | `sudo pacman -S linux-nabu-614 linux-nabu-614-headers` | Mainline Linux 6.14 kernel for Xiaomi Pad 5 (SM8150). Features DTS, Novatek NT36523 touchscreen + stylus pen, quad CS35L41 speaker routing, PM8150B charging, and Iris VPU suspend fixes. | -->
| **`linux-nabu-616`** | `sudo pacman -S linux-nabu-616 linux-nabu-616-headers` | Mainline Linux 6.16 series development kernel for Xiaomi Pad 5. |
| **`linux-nabu-618`** | `sudo pacman -S linux-nabu-618 linux-nabu-618-headers` | Mainline Linux 6.18.55 LTS kernel for Xiaomi Pad 5, from the `6.18` branch: full hardware support and up-to-date security patches. |

---

## 7. Desktop Utilities & Applications

| Package | Install Command | What is this for? |
| :--- | :--- | :--- |
| **`nabu-backup`** | `sudo pacman -S nabu-backup` | Standalone GUI and CLI backup & restore utility with local and cloud support (Google Drive, OneDrive, WebDAV via rclone), archive encryption, multi-backup selection, and pre-packaged restore previews. |
| **`plasma-keyboard-full-layout`** | `sudo pacman -S plasma-keyboard-full-layout` | Full-size, two-page on-screen keyboard for Plasma Keyboard (en_US plus 30 other layouts, including full-size Thai `th_TH` and two Hindi layouts: phonetic `hi_IN` and InScript `hi_IN_inscript`) with function/navigation keys, working modifier chords (`Ctrl+V`, `Ctrl+Shift+V`, ...), and a globe key for language switching. Installs as an add-on into `/usr/local/share` with a patched keyboard binary, leaving the stock `plasma-keyboard` package untouched. |
| **`nabu-autobrightness`** | `sudo pacman -S nabu-autobrightness` | Ambient light sensor auto-brightness daemon for Xiaomi Pad 5. Uses a calibrated logarithmic curve with hysteresis to prevent screen flicker; includes a desktop toggle and launcher. |
| **`stylus-popup`** | `sudo pacman -S stylus-popup` | Dynamic Island style pen status popup for the IDTP9418 dock: shows battery/charging and the detected pen generation, and maps the pen's side buttons to shell commands. |
| **`camera-studio`** | `sudo pacman -S camera-studio` | GTK4/Libadwaita camera application featuring real-time tablet orientation tracking, VCM autofocus control (tap-to-focus, slider, presets), manual exposure and gain adjustment, color presets, and built-in photo gallery. |
| **`camera-bridge`** | `sudo pacman -S camera-bridge` | Zero-config V4L2 loopback bridge that exposes the Nabu front and back cameras (`Nabu Front Camera` / `Nabu Back Camera`) to any V4L2/WebRTC app, with automatic camera switching and orientation handling. |
| **`system-monitor`** | `sudo pacman -S system-monitor` | Universal hardware telemetry and system monitor for Linux displaying real-time CPU, Adreno 640 GPU usage, RAM, Running Applications / Processes (with search, filter, and task termination), battery charging power (W), and sensor statuses. Features an adaptive responsive UI with edge resizing. |
| **`nabu-torch`** | `sudo pacman -S nabu-torch` | Rear dual-LED flashlight controller for Xiaomi Pad 5 with interactive slider GUI, desktop toggle launcher, and CLI command (`torch on`, `torch off`, `torch set <val>`). |

---

## 8. Browsers & Development Tools

| Package | Install Command | What is this for? |
| :--- | :--- | :--- |
| **`google-chrome`** | `sudo pacman -S google-chrome` | Official Google Chrome Stable browser repackaged for Arch Linux ARM64 with Qualcomm Iris hardware video decoding support. |
| **`brave-bin`** | `sudo pacman -S brave-bin` | Brave privacy browser binary package for ARM64 with built-in ad and tracker blocking. |
| **`code`** | `sudo pacman -S code` | Visual Studio Code (Code - OSS) binary release for ARM64 with full desktop integration. |
| **`widevine`** | `sudo pacman -S widevine` | Widevine Content Decryption Module (CDM) for ARM64, enabling protected DRM content playback (Netflix, Spotify, Prime Video, Disney+) in web browsers. |
| **`bootc`** | `sudo pacman -S bootc` | Transactional boot and update controller for bootable container-based operating system images. |
| **`python2`** | `sudo pacman -S python2` | Legacy Python 2.7 runtime for compatibility with older tools and embedded device utilities. |
| **`edk2-aarch64`** | `sudo pacman -S edk2-aarch64` | UEFI firmware images for ARM64 virtual machines running under QEMU and KVM. |
