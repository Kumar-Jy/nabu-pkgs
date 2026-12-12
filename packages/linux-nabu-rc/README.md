# Release-candidate kernel

`linux-nabu-rc` and `linux-nabu-rc-headers` are opt-in packages, separate
from stable `linux-nabu` and `linux-nabu-headers`. The tracks conflict
because they share boot files; switch both packages together and reboot.

The source of truth is `Kumar-Jy/linux`, branch `nabu/7.4.y`, under
`packages/linux-nabu-74/`. Build its `pkgbuild` workflow first, then select
`rc` or `both` for `kernel_tracks` in this repository's `Arch pkgs` workflow. CI fetches
the definitions and imports the prebuilt Arch kernel and headers. It rejects
old artifacts named `linux-nabu` rather than republishing them as stable.

Stable installs: `sudo pacman -Syu linux-nabu linux-nabu-headers`.
RC installs: `sudo pacman -Syu linux-nabu-rc linux-nabu-rc-headers`.
