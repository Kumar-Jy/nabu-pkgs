# Package Catalog (Ubuntu / Debian)

This document lists all packages available in the **`nabu-pkgs` Ubuntu repository**.

---

## 📦 Kernel Packages

| Package | Source | Description |
| :--- | :--- | :--- |
| **`linux-image-*`** | [`Kumar-Jy/linux`](https://github.com/Kumar-Jy/linux) | Mainline Linux kernel for SM8150 Xiaomi Pad 5 (currently **7.3.9-0** with Iris VP9 11-DPB & close-UAF fixes, Waydroid legacy netfilter + binderfs support, Iris s2idle suspend teardown fix, cgroup v2 RT audio fix, Iris VAAPI decode fix, 120Hz display, quad CS35L41 speaker routing, and fast charging). |
| **`linux-headers-*`** | [`Kumar-Jy/linux`](https://github.com/Kumar-Jy/linux) | Kernel headers matching the running kernel for building on-device DKMS modules (e.g. DisplayLink). |
| **`linux-libc-dev`** | [`Kumar-Jy/linux`](https://github.com/Kumar-Jy/linux) | Linux API headers for userspace development. |

---

## 📱 Hardware & Sensor Daemons

| Package | Description |
| :--- | :--- |
| **`hexagonrpcd`** | FastRPC reverse-listener daemon serving the Hexagon DSP / SLPI sensors registry (`/lib/firmware/hexagonfs/sensors/`). Prevents SLPI crash on boot. |
| **`libssc`** | Library and `ssccli` tool for discovering and communicating with Qualcomm Snapdragon Sensor Core (SLPI / SSC) over QRTR/QMI. |
| **`iio-sensor-proxy`** | D-Bus sensor proxy patched with Snapdragon SSC support for automatic screen rotation, auto-brightness, and proximity. |
| **`nabu-tablet-mode`** | Exposes tablet mode to GNOME Mutter and KDE Plasma for automatic screen rotation, handles sensor sleep/wake recovery, and provides the `nabu-tablet-toggle` CLI tool. |
| **`nabu-autobrightness`** | Intelligent ambient light sensor daemon that smoothly adjusts backlight brightness based on lux readings over SLPI. Includes a quick toggle desktop shortcut. |
| **`nabu-torch`** | Dual rear camera flash controller with GUI slider intensity control, CLI tool (`torch` / `flashlight`), and quick toggles. |
| **`nabu-pmac`** | Derives a permanent, deterministic Wi-Fi MAC address from the SoC serial number to prevent random MAC changes across reboots. |
| **`camera-studio`** | Full-fledged GTK4 / Libadwaita camera studio with real-time tablet orientation tracking, VCM autofocus control (tap-to-focus, slider, presets), manual exposure and gain adjustment, color presets, photo & video recording, and built-in photo gallery. |
| **`camera-bridge`** | Zero-config V4L2 loopback bridge exposing the Nabu front and back cameras (`Nabu Front Camera` / `Nabu Back Camera`) to any V4L2/WebRTC app, with automatic camera switching, orientation handling, and login autostart. |
| **`system-monitor`** | Universal hardware and system telemetry monitor (GTK4 / Libadwaita) with GPU (Adreno 640), CPU, RAM, charging power draw, and sensor metrics. |

---

## 🔊 Audio & Firmware

| Package | Description |
| :--- | :--- |
| **`xiaomi-nabu-alsa`** | ALSA Use Case Manager (UCM2) configuration for quad Cirrus CS35L41 speakers, 24-bit microphone routing, tuned analog volume headroom, and PipeWire quantum/buffer fixes for Waydroid and containers. |
| **`xiaomi-nabu-firmware`** | Proprietary Qualcomm DSP, Hexagon, sensor, Ath10k Wi-Fi/BT, and Cirrus amp firmware blobs. |

---

## 🎬 Video & Browser Hardware Acceleration

| Package | Description |
| :--- | :--- |
| **`iris-vaapi`** | Qualcomm SM8150 Iris VPU VA-API hardware video decode driver with out-of-the-box hardware acceleration configuration for Google Chrome, Brave, and Mozilla Firefox (supports H.264, VP9, and HEVC codecs). |
| **`ffmpeg-iris`** | IRIS-patched FFmpeg 8.0.1 build with v4l2-mem2mem and DRM-Prime P010 10-bit decode support. |
| **`mpv-iris`** | mpv launcher wired to the IRIS-patched FFmpeg tree. |

### Browsers

| Package | Description |
| :--- | :--- |
| **`google-chrome-stable`** | Official Google Chrome arm64 build with hardware-accelerated video via `iris-vaapi`. |
| **`brave-bin`** | Prebuilt Brave arm64 release with hardware-accelerated video via `iris-vaapi`. |

---

## 🛠️ Installation Commands

Once the repository is configured in `/etc/apt/sources.list.d/nabu.sources`:

```bash
# Refresh index
sudo apt update

# Install all hardware support daemons
sudo apt install -y \
  xiaomi-nabu-alsa \
  xiaomi-nabu-firmware \
  iris-vaapi \
  nabu-tablet-mode \
  nabu-autobrightness \
  camera-studio \
  nabu-torch \
  nabu-pmac

# Upgrade installed kernel and system packages
sudo apt upgrade
```
