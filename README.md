# nabu-pkgs (Fedora Branch)

Custom Fedora RPM packages for the **Xiaomi Pad 5 (nabu)**, built and published as **DNF repositories**.

> For the full package catalog and installation instructions, see [**`PACKAGES.md`**](PACKAGES.md).

---

## 🚀 Adding the Stable DNF Repository (Linux 7.3)

To use the stable repository on your Xiaomi Pad 5 running Fedora, create `/etc/yum.repos.d/nabu.repo`:

```ini
[nabu]
name=Xiaomi Pad 5 (nabu) Fedora Repository
baseurl=https://github.com/Kumar-Jy/nabu-pkgs/releases/download/fedora/
enabled=1
gpgcheck=0
```

Then refresh the package cache and install or upgrade:

```bash
sudo dnf makecache
sudo dnf install xiaomi-nabu-alsa xiaomi-nabu-firmware libssc hexagonrpcd \
  iio-sensor-proxy iris-vaapi nabu-tablet-mode nabu-autobrightness \
  camera-studio camera-bridge v4l2loopback nabu-torch nabu-pmac \
  plasma-keyboard-full-layout
sudo dnf upgrade
```

`camera-bridge` requires `v4l2loopback`, which is built against the exact nabu
kernel release staged in this repository. Because the Fedora rootfs builder uses
`install_weak_deps=False`, it is a hard dependency rather than a weak
recommendation.

---

## 🧪 Opt-in Linux 7.4 Repository

Linux 7.4 packages are published **only** to the separate `fedora-7.4` release
tag and are never mixed into the shared stable `fedora` repository. Use a
separate repo file, for example `/etc/yum.repos.d/nabu-7.4.repo`, and disable the
stable `[nabu]` entry while testing 7.4:

```ini
[nabu-7.4]
name=Xiaomi Pad 5 (nabu) Fedora 7.4 Opt-in Repository
baseurl=https://github.com/Kumar-Jy/nabu-pkgs/releases/download/fedora-7.4/
enabled=1
gpgcheck=0
```

The 7.4 repository currently builds against the pinned `7.4.0-krjy` kernel from
CI run `52091646322` / commit `8b3eea9b785218a8d5dc01c1a6a7dff8e705204a`. The
Fedora installer workflow consumes this track by selecting `kernel_track: 7.4`.

---

## 🛠 Repository Structure

* **`.github/workflows/fedora-repo.yml`:** Automated stable 7.3 workflow that imports kernel RPMs, stages matching headers, builds device RPMs, validates the built `v4l2loopback` module against the exact kernel, generates DNF `repodata`, and publishes to the `fedora` GitHub Release.
* **`.github/workflows/fedora-7.4-repo.yml`:** Separate opt-in 7.4 workflow pinned to CI run `52091646322` / commit `8b3eea9b785218a8d5dc01c1a6a7dff8e705204a` and kernel release `7.4.0-krjy`; publishes only to the `fedora-7.4` GitHub Release.
* **`.github/scripts/import-kernel-rpm.py`:** Imports Fedora kernel, `kernel-devel`, and `kernel-headers` RPMs from `Kumar-Jy/linux` releases or CI artifacts, with optional pinned `--run-id`, `--commit`, and `--expect-kernel-release` verification.
* **`.github/scripts/prepare-kernel-headers.sh`:** Installs the exact matching `kernel-devel`/`kernel-headers` RPMs inside the Fedora build container.
* **`.github/scripts/build-rpm-packages.sh`:** Builds device RPMs against the resolved kernel uname release and validates `v4l2loopback`.
* **`.github/scripts/validate-built-rpms.sh`:** Verifies exact kernel dependency, module install path, and module vermagic.
* **`.github/scripts/generate-rpm-repo.sh`:** Generates DNF `repodata` metadata with `createrepo_c`.
* **`packages/`:** Contains Fedora RPM packaging recipes for Xiaomi Pad 5 specific packages.

---

## 📄 License

This repository and its custom scripts are released under the [MIT License](LICENSE). Individual packages inherit their respective upstream licenses.
