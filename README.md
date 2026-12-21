# Woodpile Themes

Woodpile-Dark brings the installed Linux Mint desktop palette to GTK, Cinnamon, Firefox, Chromium, Codex desktop and Codex CLI. The entire desktop theme is in `desktop/`, including Cinnamon and window decorations. They share one selectable theme directory.

![Firefox with Woodpile-Dark](screenshots/firefox.png)

## Install or update

Run from the repository as the desktop user. The scripts use Python 3.11 or later, GSettings, and an active Cinnamon session. GTK 2 uses the Murrine, pixmap and Adwaita engines supplied on Mint by `gtk2-engines-murrine`, `gtk2-engines-pixbuf` and `gnome-themes-extra`. Install Ubuntu and Ubuntu Mono fonts for matching typography. The optional clipboard helper uses xclip on X11.

```sh
./install.sh
./scripts/check.py --installed
```

For a single component use one of the following. The uninstall command accepts the same names. The `codex` option handles both Codex applications.

```sh
./install.sh gtk
./install.sh cinnamon
./install.sh firefox
./install.sh chromium
./install.sh codex-desktop
./install.sh codex-cli
./install.sh codex
```

The installer keeps original settings under `~/.local/state/WoodpileThemes` and deploys shared assets under `~/.local/share/WoodpileThemes`. XDG data and state overrides are supported. Retain these directories to preserve rollback. Applications with import dialogs require native interaction on first setup. The initial desktop and Chromium imports have already been performed on the development machine.

### Desktop

GTK and Cinnamon share the `~/.themes/Woodpile-Dark` link. Installing GTK selects the GTK and window manager themes in Cinnamon and GNOME. Installing Cinnamon selects the shell theme. Either component can be removed while retaining the other. No icons, cursor theme, scale or global fonts are changed. GTK 2, 3, 4, Cinnamon, Metacity, XFWM, Plank, Unity and GNOME Shell resources are retained. Only the Cinnamon desktop was tested. The original binary GTK resource namespaces are internal compatibility identifiers. The editable GTK 3 and 4 entry points import their local CSS and use local artwork.

### Firefox

The installer reads the unique installation default from `~/.mozilla/firefox/installs.ini`. For another profile set `WOODPILE_FIREFOX_PROFILE` to the absolute profile path for both operations. A private profile backup named `.Woodpile-Dark-backup` holds original customization files and the relevant preference. Tagged imports replace the previous project's imports without stacking two themes. Existing rules, including hiding the one-tab strip, remain in place. The installer enables `toolkit.legacyUserProfileCustomizations.stylesheets` only when needed.

Quit and reopen Firefox to load changes. Tab, bookmark and address labels use the GTK system font supplied by Firefox, including its size and weight. The Codex font tokens do not override Firefox. If the profile overrides display scaling, the installer compares it with Cinnamon’s display scale and adjusts ordinary labels relative to the system font. Rerun `./install.sh firefox` if you change either display scale. Desktop font changes need no rebuild. Image themes no longer add inherited text shadows. The horizontal notebook continues into the navigation bar. Tab group, container, private and keyboard indicators remain present. Firefox draws its own close, maximize and minimize buttons in client-decorated windows using the original 1× and 2× GTK images. Window-manager frames use the desktop theme. The separate userContent stylesheet is URL-restricted to Settings. Websites receive no rules. Vertical tab layout, protected shadow controls, native dialogs and internal pages can differ. Forced colors bypass the appearance modules.

### Chromium

The [manifest](chromium/manifest.json) contains only theme colors. The installer records the profile and former theme. On a closed profile it requests loading via Chromium's extension switch. For a running browser, open `chrome://extensions`, temporarily enable Developer mode and choose **Load unpacked**. Select `~/.local/share/WoodpileThemes/chromium`, then restore the prior Developer mode setting. Reload the unpacked theme after changing colors if Chromium uses its cached theme pack.

The [Chromium theme format](https://developer.chrome.com/docs/extensions/develop/ui/themes) and [color table](https://chromium.googlesource.com/chromium/src/+/main/chrome/browser/themes/browser_theme_pack.cc) cover window frames, background tabs, toolbar, text, icons, omnibox and New Tab colors. Chromium derives the active tab surface from the toolbar. Its menus, contrast adjustments, address-field capsule, corner radii, focus outline, spacing and tab silhouette remain application-controlled. The GTK option follows system widgets and the native palette, while the extension reproduces the active and inactive frame colors more closely. They are alternative modes. The extension keeps Chromium's private-window handling.

### Codex desktop

The [share string](codex/desktop/Woodpile-Dark.txt) is a single line beginning with `codex-theme-v1:`. In Settings → Appearance select Dark, use **Import theme**, paste the full line and confirm. The native share format has no custom name field. The preset can read **Nord** because that is the built-in syntax palette. The custom surface, ink, accent, contrast, opaque windows, Ubuntu UI and content fonts, Ubuntu Mono code font and semantic colors are carried separately. Custom widget CSS, radii, padding, exact font sizes and arbitrary code palettes are not part of the import format. No application packages are edited.

For another machine, note the original color mode and use **Copy theme** on the original dark appearance first. The following example assumes System mode. Substitute dark or light if appropriate. Clipboard commands replace clipboard text when copying or restoring.

```sh
./scripts/codex-share.py save --mode system
./scripts/codex-share.py copy
# Import in Appearance, then use Copy theme in the app.
./scripts/codex-share.py verify
```

### Codex CLI

The [TextMate theme](codex/cli/Woodpile-Dark.tmTheme) is installed under `$CODEX_HOME/themes`, defaulting to `~/.codex/themes`. The installer edits only the theme value under `[tui]` in config.toml. Open a new CLI session and run `/theme` to see the active custom theme. The CLI and terminal retain control of the interface, ANSI palette and diff line backgrounds. TextMate scopes supply syntax and diff token colors. A terminal with NO_COLOR enabled suppresses highlighting.

## Restore

1. In Chromium Settings → Appearance select the previous theme. On the development machine this was **Use GTK**. The installer retains the manifest while it is active.
2. Run `./scripts/codex-share.py restore`, import the clipboard as the dark theme in Appearance and return to the recorded mode. The initial backup is the default ChatGPT dark appearance with System mode.
3. Run `./uninstall.sh`. If the installer enabled Firefox stylesheet loading, close that profile before restoring the preference. Reopen Firefox afterward. Desktop settings and the CLI theme are restored only if still set to Woodpile-Dark. The CLI’s original value here was `base16-eighties-dark`. Uninstall removes tagged Firefox imports and restores their predecessors, preserving later unrelated edits. It archives the managed Firefox files locally.

Chromium and Codex desktop own their native selections. Their uninstall steps use the supported settings interfaces. The scripts do not rewrite live Chromium preferences or private Codex storage.

## Maintain the palette

Edit [design/tokens.json](design/tokens.json) and run `python3 scripts/build.py` followed by `./scripts/check.py`. Reinstall to deploy. Keep design/baseline.json as the original literal map. The generator produces browser CSS, title-button data, Settings rules, the Chromium manifest, both Codex formats and a staged desktop tree in build/Woodpile-Dark. The unmodified baseline copies the source desktop byte for byte.

The original GTK notebook uses 1px top corners and 2px by 10px padding. Entries have 3px radii, a dark border and a blue inset focus line. The shell retains its original #5294e2 accent and #252a35 panel artwork while GTK 3 selection uses #3b5f78. This distinction preserves the inherited desktop. Matching color literals in desktop text and SVG files follow the palette. Compiled resources, fixed raster colors, geometry in GTK selectors and platform-owned controls need separate work for a redesign. For shared changes edit the source value behind an alias, such as view for entry. Firefox modules outside generated files can be edited directly. Use firefox/settings.in for Settings rules.

See [visual checks](screenshots/README.md) and [third-party notices](THIRD_PARTY_NOTICES.md).
