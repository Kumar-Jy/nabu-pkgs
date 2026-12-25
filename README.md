# nabu-pkgs (Fedora Branch)

Custom Fedora RPM packages for the **Xiaomi Pad 5 (nabu)**, built and published as a **DNF repository**.

> For the full package catalog and installation instructions, see [**`PACKAGES.md`**](PACKAGES.md).

---

## 🚀 Adding the DNF Repository

To use this repository on your Xiaomi Pad 5 running Fedora, create `/etc/yum.repos.d/nabu.repo`:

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
  camera-studio camera-bridge nabu-torch nabu-pmac
sudo dnf upgrade
```

---

## 🛠 Repository Structure

* **`.github/workflows/fedora-repo.yml`:** Automated workflow that imports stable 7.3 kernel RPMs, builds device RPMs, generates DNF `repodata`, and publishes to the `fedora` GitHub Release.
* **`.github/scripts/import-kernel-rpm.py`:** Imports Fedora kernel RPMs from `Kumar-Jy/linux` (`nabu/7.3.y`).
* **`.github/scripts/build-rpm-packages.sh`:** Builds device RPMs from `packages/*/*.spec` or `build-rpm.sh`.
* **`.github/scripts/generate-rpm-repo.sh`:** Generates DNF `repodata` metadata with `createrepo_c`.
* **`packages/`:** Contains Fedora RPM packaging recipes for Xiaomi Pad 5 specific packages.

---

## 📄 License

This repository and its custom scripts are released under the [MIT License](LICENSE). Individual packages inherit their respective upstream licenses.
