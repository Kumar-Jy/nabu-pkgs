# nabu-pkgs (Fedora Branch)

Custom Fedora RPM packages for the **Xiaomi Pad 5 (nabu)**, published as static DNF repositories.

- **`stable`** (default, Linux 7.4): `https://kumar-jy.github.io/nabu-pkgs/stable/`
- **`lts`** (fallback, Linux 7.3): `https://kumar-jy.github.io/nabu-pkgs/lts/`

Enable only one channel because track packages share names (`kernel`, `kernel-headers`, `kernel-devel`, `v4l2loopback`). See [**`PACKAGES.md`**](PACKAGES.md) for the package catalog.

## DNF Setup

Create `/etc/yum.repos.d/nabu.repo` for the default **`stable`** channel:

```ini
[nabu]
name=Xiaomi Pad 5 (nabu) Fedora stable Repository
baseurl=https://kumar-jy.github.io/nabu-pkgs/stable/
enabled=1
gpgcheck=0
```

For **`lts`**, change `baseurl` and `name` to `.../lts/` and `... Fedora lts Repository`. Then:

```bash
sudo dnf makecache
sudo dnf upgrade
```

Install individual packages from `PACKAGES.md` with `sudo dnf install <package>`. Kernel updates regenerate the UKI automatically on Fedora images using the included repo file.

## Repository Structure

* **`.github/workflows/fedora-repo.yml`:** Builds both tracks in parallel (`7.4 → stable`, `7.3 → lts`), publishes the GitHub release assets (`fedora-7.4`, `fedora`), and deploys `/stable/` and `/lts/` to GitHub Pages. `kernel-debuginfo` stays on the GitHub releases only.
* **`.github/scripts/import-kernel-rpm.py`:** Imports Fedora kernel, `kernel-devel`, and `kernel-headers` RPMs from `Kumar-Jy/linux` releases or CI artifacts, with optional pinned `--run-id`, `--commit`, and `--expect-kernel-release` verification.
* **`.github/scripts/prepare-kernel-headers.sh`:** Installs the exact matching `kernel-devel`/`kernel-headers` RPMs inside the Fedora build container.
* **`.github/scripts/build-rpm-packages.sh`:** Builds device RPMs against the resolved kernel uname release and validates `v4l2loopback`.
* **`.github/scripts/validate-built-rpms.sh`:** Verifies exact kernel dependency, module install path, and module vermagic.
* **`.github/scripts/generate-rpm-repo.sh`:** Generates DNF `repodata` metadata with `createrepo_c`.
* **`.github/scripts/validate-rpm-repo.sh`:** Validates `repodata/repomd.xml`, metadata checksums, and RPM references.
* **`packages/`:** Fedora RPM packaging recipes for Xiaomi Pad 5 packages.

## License

This repository and its custom scripts are released under the [MIT License](LICENSE). Individual packages inherit their respective upstream licenses.
