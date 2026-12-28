# plasma-keyboard-full-layout

Add-on package for **Plasma Keyboard** that installs

* full-size, two-page keyboard layouts for `en_US` and 30 other locales
  (including **Thai** and both full-size **Hindi** layouts), and
* a patched Plasma Keyboard binary that sends **real modifier chords**
  (`Ctrl+V`, `Ctrl+Shift+V`, `Ctrl+C`, ...) to the focused application.

The stock `plasma-keyboard` package stays installed and untouched.

## Layouts without touching package files

Plasma Keyboard uses the first existing
`<GenericDataLocation>/plasma/keyboard/layouts` directory. Layouts are installed
under `/usr/local/share/plasma/keyboard/layouts`, overriding the stock layouts
without modifying package-owned files. Stock layouts that are not overridden
are symlinked from `/usr/share`.

## Working modifier chords

`plasma-keyboard-chords.patch` adds `InputPlugin::sendChord()`, which resolves
a key to an evdev keycode and emits the matching input-method modifiers and
key events. In the layouts, `FullKey.qml` dispatches chords with empty text so
`Ctrl+V`, `Ctrl+Shift+V`, `Ctrl+C`, etc. reach the focused application instead
of being inserted as characters. Modifiers are one-shot latches: tap `Ctrl`,
then `C`.

## Included layouts

- `en_US` — full-size, two-page typing layout
- `fr_FR`, `de_DE`, `es_ES`, `it_IT`, `pt_BR`, `nl_NL`, `sv_SE`, `da_DK`,
  `fi_FI`, `pl_PL`, `cs_CZ`, `el_GR`, `hu_HU`, `tr_TR`, `ru_RU`, `uk_UA`
- `th_TH` — full-size, two-page Thai Kedmanee layout
- `en_GB`, `id_ID`, `ms_MY`, `eo`, `et_EE`, `hr_HR`, `nb_NO`, `sq_AL`,
  `bg_BG`, `es_MX`, `pt_PT`
- `hi_IN` — full-size, two-page Hindi phonetic layout
- `hi_IN_inscript` — full-size, two-page Hindi InScript layout

All layouts include a globe/change-language key before the space bar. Languages
are managed in System Settings -> Input & Output -> Virtual Keyboard ->
Languages, or in `~/.config/plasmakeyboardrc` (`[General] enabledLocales`).

## Install

```bash
sudo dnf install plasma-keyboard-full-layout
```

On install, existing users with a `~/.config/kwinrc` have KWin's `InputMethod`
pointed at the full-layout keyboard. To enable it manually:

```bash
rm -rf ~/.local/share/plasma/keyboard/layouts
kwriteconfig6 --file kwinrc --group Wayland --key InputMethod --notify \
    /usr/local/share/applications/org.kde.plasma.keyboard.nabu.desktop
```

Log out and back in to apply.

## Remove

```bash
sudo dnf remove plasma-keyboard-full-layout
kwriteconfig6 --file kwinrc --group Wayland --key InputMethod --notify \
    /usr/share/applications/org.kde.plasma.keyboard.desktop
```

## Files

| File | Purpose |
| --- | --- |
| `plasma-keyboard-full-layout.spec` | Fedora package recipe (builds against Plasma Keyboard 6.8.4) |
| `plasma-keyboard-chords.patch` | C++ chord support for Plasma Keyboard |
| `FullKey.qml` | key behaviour: latches, shifted symbols, page switching, chords, Hindi |
| `main.qml` | full-size two-page `en_US` layout |
| `<locale>.qml` | full-size two-page layouts for the other languages |
| `org.kde.plasma.keyboard.nabu.desktop` | launcher for `/usr/local/bin/plasma-keyboard-nabu` |
