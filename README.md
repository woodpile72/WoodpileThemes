# Woodpile Themes

Woodpile Themes — A unified, desktop-first theme suite for Linux and its applications. Consistent styling, traditional desktop conventions and purposeful design.

**Woodpile-Dark** pairs a GTK and Cinnamon theme with matching Firefox, Chromium and Codex themes. The desktop palette, controls and window decorations provide the reference for the application themes.

![Woodpile-Dark in Firefox with a connected tab strip and GTK typography](screenshots/firefox.png)

| GTK notebook and controls | Cinnamon menu |
| --- | --- |
| ![GTK controls](screenshots/gtk.png) | <img src="screenshots/cinnamon-menu.png" alt="Cinnamon application menu" width="235"> |

[See the full screenshot comparison](screenshots/README.md), including Velocity, Chromium in both theme modes and both Codex interfaces.

## Supported components

These are the versions used for development and verification. Other versions may work. Firefox in particular can change its internal selectors between releases.

| Component | Reference version | Coverage |
| --- | --- | --- |
| Linux Mint Cinnamon | Mint 22.3, Cinnamon 6.6.9, Nemo 6.6.3 | Shell, menus, panels, desktop applications and Metacity-compatible window decorations |
| GTK | 2.24.33, 3.24.41, 4.14.5 | GTK 2, 3 and 4 assets included. Visual comparison used GTK 3 and Nemo. |
| Firefox | 162.0.1 | Horizontal tabs, browser controls, menus, sidebars and Settings |
| Chromium | 159.0.8154.58 | Manifest V3 theme for browser and New Tab colors |
| Codex desktop | ChatGPT Linux package 26.1215.41732 | Native dark appearance import, UI and code fonts, semantic colors |
| Codex CLI | 0.177.1 | TextMate syntax and diff scopes |

## Installation

Run as your regular desktop user. The scripts require Python 3.11 or newer. The desktop components require a Cinnamon session with GSettings. On Linux Mint, GTK 2 uses the engines in `gtk2-engines-murrine`, `gtk2-engines-pixbuf` and `gnome-themes-extra`. The desktop Codex preset requests Ubuntu and Ubuntu Mono. Its optional X11 clipboard helper requires `xclip`.

```sh
git clone https://github.com/woodpile72/WoodpileThemes.git
cd WoodpileThemes
```

**Choose the components you use.** For the complete suite, first launch Firefox and Chromium once to create their profiles, then run `./install.sh`. For individual components, run any of these commands.

```sh
./install.sh gtk
./install.sh cinnamon
./install.sh firefox
./install.sh chromium
./install.sh codex-desktop
./install.sh codex-cli
./install.sh codex
```

The `codex` option handles both Codex interfaces. Reinstalling updates managed files and retains the original rollback information. Settings are saved under `~/.local/state/WoodpileThemes` and shared files under `~/.local/share/WoodpileThemes`. The installer honors `XDG_STATE_HOME` and `XDG_DATA_HOME`. Keep these directories until you have restored the previous configuration.

### GTK and Cinnamon

The two components share `~/.themes/Woodpile-Dark`. GTK installation selects the GTK and window decoration themes in Cinnamon and GNOME. Cinnamon installation selects the shell theme. Either can be removed while keeping the other. The installer leaves icon, cursor, font and scale preferences alone.

### Firefox

The installer looks for a unique default in `~/.mozilla/firefox/installs.ini`. To target a different profile, set `WOODPILE_FIREFOX_PROFILE` to its absolute directory for installation, verification and removal.

Original customization files and the stylesheet preference are saved in `.Woodpile-Dark-backup` inside the profile. The installer adds tagged imports and enables `toolkit.legacyUserProfileCustomizations.stylesheets` if necessary. Existing user rules remain in place. **Fully quit and reopen Firefox** to load changes.

The browser uses GTK typography. If Firefox overrides display scaling, the installer compensates for the difference between the browser and Cinnamon scales. Rerun `./install.sh firefox` after changing display scaling. The separate content stylesheet is restricted to Firefox Settings and does not style websites.

### Chromium

The installer records the former theme and selects the last-used Chromium profile. Set `WOODPILE_CHROMIUM_PROFILE` to a profile directory name such as `Profile 2` to override it. Profiles are located under `$XDG_CONFIG_HOME/chromium` or `~/.config/chromium`.

If Chromium is closed, the script requests loading the unpacked theme at startup. If Chromium is running or the startup switch is unavailable, open `chrome://extensions`, enable Developer mode, choose **Load unpacked**, and select `~/.local/share/WoodpileThemes/chromium` or the path printed by the installer. Restore your previous Developer mode setting afterward. Reload the unpacked theme if an update is cached.

![Chromium with Woodpile-Dark](screenshots/chromium.png)

### Codex desktop

Before importing, note your color mode and use **Copy theme** in Settings → Appearance for the original dark theme. Save that string for rollback. Then choose Dark → **Import theme** and paste the complete [Woodpile-Dark share string](codex/desktop/Woodpile-Dark.txt).

The optional helper can save and copy these strings. Substitute `light` or `dark` if your original mode differs. The copy and restore commands replace your clipboard text.

```sh
./scripts/codex-share.py save --mode system
./scripts/codex-share.py copy
# Import in Appearance, then use Copy theme in the app.
./scripts/codex-share.py verify
```

### Codex CLI

The installer places [Woodpile-Dark.tmTheme](codex/cli/Woodpile-Dark.tmTheme) under `$CODEX_HOME/themes`, using `~/.codex` by default. It updates the `theme` entry under `[tui]` in `config.toml`. Open a new CLI session and run `/theme` to confirm the selection.

![Woodpile-Dark in the Codex CLI syntax preview](screenshots/codex-cli.png)

## Uninstallation

For individual removal, use the same component names with `./uninstall.sh`, for example `./uninstall.sh firefox`. For a full removal, follow the steps below.

1. In Chromium Settings → Appearance, restore your previous theme or **Use GTK**. The uninstaller keeps the manifest if it is still active.
2. In Codex desktop, import your saved dark theme and restore your previous color mode. If you used the helper, run `./scripts/codex-share.py restore` to put the original theme on the clipboard.
3. Close Firefox before restoring its stylesheet preference. Run `./uninstall.sh` and reopen Firefox.

The scripts restore desktop settings and the CLI selection only when Woodpile-Dark is still selected. The Firefox uninstaller removes tagged imports, restores earlier managed imports and archives the removed files locally. Chromium and Codex desktop use their native interfaces for theme selection.

## Known limitations

- Firefox controls its vertical tab layout, protected widgets and some internal pages. Forced colors bypass visual overrides.
- Chromium's [theme API](https://developer.chrome.com/docs/extensions/develop/ui/themes) exposes a [set of color keys](https://chromium.googlesource.com/chromium/src/+/main/chrome/browser/themes/browser_theme_pack.cc). Chromium controls tab shape, corner radii, padding, menus and contrast adjustments. Its GTK integration and the extension are alternative modes.
- Codex desktop can display **Nord** because its share format identifies a built-in code preset. Custom widget geometry and arbitrary syntax palettes are unavailable. The CLI and terminal control diff line backgrounds, terminal colors and the surrounding interface. `NO_COLOR` suppresses highlighting.
- The desktop tree also contains XFWM, Plank, Unity and GNOME Shell resources. These have not been tested outside Cinnamon.

## Development and verification

Edit [design/tokens.json](design/tokens.json). Keep [design/baseline.json](design/baseline.json) as the original color map. Build and check generated files without installing them.

```sh
python3 scripts/build.py
./scripts/check.py
```

The generator stages the desktop tree under `build/` and writes Firefox tokens, title buttons and Settings rules, the Chromium manifest and both Codex formats. Edit `firefox/settings.in` for the Settings rules. Raster artwork, binary resources and GTK geometry need separate changes. Reinstall affected components to deploy an update.

After a complete installation, `./scripts/check.py --installed` checks the local files and selections. Use the desktop clipboard verification step above to compare a fresh Codex export.

## Licensing and attribution

Woodpile’s original contributions are licensed under the [GNU General Public License](LICENSE), version 3 or, at your option, any later version published by the Free Software Foundation (**GPL-3.0-or-later**). This covers the original theme customizations, design tokens, browser and Codex integrations, scripts and documentation.

Woodpile-Dark derives from the Arc-Dark-Focus customization of [Arc Theme](https://github.com/jnsh/arc-theme), by horst3180 and Joonas Henriksson. The desktop artwork and Firefox title-button images retain the upstream [GPL v3 or later](LICENSES/GPL-3) terms. The GNOME Shell stylesheet carries a separate [LGPL 2.1](LICENSES/LGPL-2.1) notice for Red Hat and Intel.

See [third-party notices](THIRD_PARTY_NOTICES.md) and the [distribution copyright record](LICENSES/arc-theme.copyright).
