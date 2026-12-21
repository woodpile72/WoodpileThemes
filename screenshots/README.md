# Woodpile-Dark visual checks

The desktop baseline came from Linux Mint 22.3 Cinnamon. The Cinnamon crops and Codex Settings capture are from the live desktop. The native widgets and Chromium used a separate X11 display at 1×. Firefox used the profile’s 1.7× scale and the Arc dark image theme on that display. Window-manager decorations and final 2× spacing can differ. All images are actual interface captures.

## GTK and Nemo

The notebook page meets the tab border with no floating gap. The native header uses the blue-gray active window color.

![GTK 3 header, notebook, entry and switch](gtk.png)

![Nemo tab strip](nemo.png)

## Cinnamon

The menu uses the retained shell artwork. The panel uses its own darker background.

![Panel](cinnamon-panel.png)

![Application menu](cinnamon-menu.png)

## Firefox 162.0.1

Nova was enabled in a test profile with compact density. The live profile remained open during the typography update. The Settings field and tab borders follow GTK. Ordinary labels use Firefox’s GTK system font with display-scale compensation. This capture used Cinnamon’s 2× display scale, 1.2× text setting and the Firefox profile’s 1.7× override. A full Firefox restart is required to see the installed imports in the original session.

![Firefox Settings](firefox.png)

## Chromium 159.0.8154.58

The GTK mode follows native colors but uses a neutral tab strip. The extension gives a closer match to the desktop header. Chromium retains its own tab and omnibox shapes in both. The running Default profile also confirmed the unpacked theme installation.

![Chromium GTK integration](chromium-gtk.png)

![Chromium extension](chromium.png)

## Codex desktop and CLI

The installed desktop package was ChatGPT 26.1215.41732. The running app accepted the import and exported matching values, including the custom fonts. The native picker labels the syntax preset Nord.

![Imported dark appearance](codex-desktop.png)

Codex CLI 0.177.1 showed Woodpile-Dark as custom and current in a truecolor terminal. The CLI applies its own inserted and deleted line backgrounds.

![Codex CLI syntax preview](codex-cli.png)
