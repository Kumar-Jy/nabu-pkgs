# Package Catalog (Fedora)

This document lists all packages available in the **`nabu-pkgs` Fedora repository**.

---

## 📦 Kernel Packages

| Package | Source | Description |
| :--- | :--- | :--- |
| **`kernel`** | [`Kumar-Jy/linux`](https://github.com/Kumar-Jy/linux) | Mainline Linux kernel for SM8150 Xiaomi Pad 5. The default `stable` channel tracks **7.4** (`7.4.0-krjy`); the `lts` fallback channel tracks **7.3** (currently **7.3.11-krjy**). |
| **`kernel-headers`** / **`kernel-devel`** | [`Kumar-Jy/linux`](https://github.com/Kumar-Jy/linux) | Kernel headers for userspace development and building on-device kernel modules matched to the staged kernel release. |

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
| **`torch`** | Metapackage that installs `nabu-torch` for users who prefer the short package name. |
| **`nabu-pmac`** | Derives a permanent, deterministic Wi-Fi MAC address from the SoC serial number to prevent random MAC changes across reboots. |
| **`camera-studio`** | Full-fledged GTK4 / Libadwaita camera studio with real-time tablet orientation tracking, VCM autofocus control (tap-to-focus, slider, presets), manual exposure and gain adjustment, color presets, photo & video recording, and built-in photo gallery. |
| **`camera-bridge`** | Zero-config V4L2 loopback bridge exposing the Nabu front and back cameras (`Nabu Front Camera` / `Nabu Back Camera`) to any V4L2/WebRTC app, with automatic camera switching, orientation handling, and login autostart. Requires `v4l2loopback`. |
| **`v4l2loopback`** | Out-of-tree V4L2 loopback kernel module (0.15.4) built against the exact staged nabu Fedora kernel release; installed under `/usr/lib/modules/<kernel-release>/extra/` and required by `camera-bridge`. |

---

## ⌨️ On-Screen Keyboard

| Package | Description |
| :--- | :--- |
| **`plasma-keyboard-full-layout`** | Full-size, two-page Plasma Keyboard layouts (en_US plus 30 locales, including Thai and both Hindi layouts) with working modifier chords and a globe language key. Installs under `/usr/local` as an add-on without replacing stock `plasma-keyboard`. |

---

## 🔊 Audio & Firmware

| Package | Description |
| :--- | :--- |
| **`xiaomi-nabu-alsa`** | ALSA Use Case Manager (UCM2) configuration for quad Cirrus CS35L41 speakers, 24-bit microphone routing, tuned analog volume headroom, and PipeWire quantum/buffer fixes for Waydroid and containers. |
| **`xiaomi-nabu-firmware`** | Proprietary Qualcomm DSP, Hexagon, sensor, Ath10k Wi-Fi/BT, and Cirrus amp firmware blobs. |
| **`nabu-wifi-mfp`** | Temporary WCN3990 Wi-Fi workaround for networks using protected management frames. Installed by `xiaomi-nabu-firmware` and active only with the tested Nabu radio image and stock metadata. |

---

## 🎬 Video & Browser Hardware Acceleration

| Package | Description |
| :--- | :--- |
| **`iris-vaapi`** | Qualcomm SM8150 Iris VPU VA-API hardware video decode driver with out-of-the-box hardware acceleration configuration for Google Chrome, Brave, and Mozilla Firefox (supports H.264, VP9, and HEVC codecs). |

---

## 🛠️ Installation Commands

Configure one channel in `/etc/yum.repos.d/nabu.repo`:

- `stable`: `baseurl=https://kumar-jy.github.io/nabu-pkgs/stable/`
- `lts`: `baseurl=https://kumar-jy.github.io/nabu-pkgs/lts/`

Enable only one channel because track packages share names. Then:

```bash
# Refresh package metadata
sudo dnf makecache

# Install all hardware support packages
sudo dnf install -y \
  xiaomi-nabu-alsa \
  xiaomi-nabu-firmware \
  libssc \
  hexagonrpcd \
  iio-sensor-proxy \
  iris-vaapi \
  nabu-tablet-mode \
  nabu-autobrightness \
  camera-studio \
  camera-bridge \
  v4l2loopback \
  nabu-torch \
  nabu-pmac \
  plasma-keyboard-full-layout

# Upgrade installed kernel and system packages
sudo dnf upgrade
```

Both channels provide the same package set; `kernel`, `kernel-headers`,
`kernel-devel`, and `v4l2loopback` match the selected kernel track. See the root
`README.md` for the `/etc/yum.repos.d/nabu.repo` examples.
