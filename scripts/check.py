#!/usr/bin/env python3
"""Check generated artifacts. Use --installed for read-only Linux desktop checks."""
import argparse, json, os, plistlib, re, subprocess, tomllib, configparser
from pathlib import Path

repo = Path(__file__).resolve().parents[1]
home = Path.home()
name = "Woodpile-Dark"
state = Path(os.environ.get("XDG_STATE_HOME", home / ".local/state")) / "WoodpileThemes"
ap = argparse.ArgumentParser()
ap.add_argument("--installed", action="store_true")
args = ap.parse_args()


def check(ok, label):
    if not ok:
        raise SystemExit("Failed: " + label)
    print("OK", label)


def read(path):
    return json.loads(path.read_text())


tokens = read(repo / "design/tokens.json")
theme = plistlib.loads((repo / "codex/cli" / f"{name}.tmTheme").read_bytes())
check(
    theme["name"] == name
    and theme["settings"][0]["settings"]["background"] == tokens["surface"],
    "CLI plist",
)


def decode(path):
    prefix, body = path.read_text().strip().split(":", 1)
    assert prefix == "codex-theme-v1"
    return json.loads(body.lower())


share = decode(repo / "codex/desktop/Woodpile-Dark.txt")
check(
    share["variant"] == "dark"
    and share["theme"]["surface"] == tokens["surface"].lower(),
    "desktop share string",
)
manifest = read(repo / "chromium/manifest.json")
check(
    manifest["name"] == name
    and manifest["theme"]["colors"]["frame"]
    == list(bytes.fromhex(tokens["header"][1:])),
    "Chromium frame",
)
for f in (repo / "firefox").glob("*.css"):
    for ref in re.findall(r'@import url\("([^"]+)"\)', f.read_text()):
        if ref != "chrome/profile-scale.css":  # Generated per profile during installation
            check((f.parent / ref).is_file(), ref)
if args.installed:
    for component in ["gtk", "cinnamon"]:
        for schema, key, _ in read(state / (component + ".json")):
            check(
                subprocess.check_output(
                    ["gsettings", "get", schema, key], text=True
                ).strip()
                == repr(name),
                schema + "/" + key,
            )
    target = home / ".themes" / name
    check(
        all(
            (target / f.relative_to(repo / "build" / name)).read_bytes()
            == f.read_bytes()
            for f in (repo / "build" / name).rglob("*")
            if f.is_file()
        ),
        "installed desktop tree",
    )
    ini = configparser.ConfigParser(interpolation=None)
    base = home / ".mozilla/firefox"
    ini.read(base / "installs.ini")
    override = os.environ.get("WOODPILE_FIREFOX_PROFILE")
    if override:
        profile = Path(override).expanduser().resolve()
    else:
        paths = {base / ini[s]["Default"] for s in ini if ini.has_option(s, "Default")}
        if len(paths) != 1:
            sys.exit("Specify WOODPILE_FIREFOX_PROFILE to check this installation.")
        profile = paths.pop()
    for f in ["userChrome.css", "userContent.css"]:
        check(
            (profile / "chrome" / f).read_text().count(f'@import url("{name}/{f}")')
            == 1,
            "Firefox " + f,
        )
    check(
        all(
            (profile / "chrome" / name / p.relative_to(repo / "firefox")).read_bytes()
            == p.read_bytes()
            for p in (repo / "firefox").rglob("*.css")
        ),
        "Firefox files",
    )
    import sys
    sys.path.insert(0, str(repo / "firefox"))
    from desktop_scale import scale_css
    check(
        (profile / "chrome" / name / "chrome/profile-scale.css").read_text()
        == scale_css(profile),
        "Firefox desktop scale compensation",
    )
    preftext = "\n".join(
        p.read_text() for p in [profile / "prefs.js", profile / "user.js"] if p.exists()
    )
    check(
        re.findall(
            r'user_pref\("toolkit\.legacyUserProfileCustomizations\.stylesheets", (true|false)\);',
            preftext,
        )[-1]
        == "true",
        "Firefox stylesheet preference",
    )
    profile = read(state / "chromium.json")["profile"]
    base = Path(os.environ.get("XDG_CONFIG_HOME", home / ".config")) / "chromium"
    active = read(base / profile / "Preferences")["extensions"]["theme"]
    check(
        active.get("id")
        and active.get("pack")
        and read(Path(active["pack"]) / "manifest.json") == manifest,
        "Chromium " + profile,
    )
    codex = Path(os.environ.get("CODEX_HOME", home / ".codex"))
    check(
        tomllib.loads((codex / "config.toml").read_text())["tui"]["theme"] == name
        and plistlib.loads((codex / "themes" / f"{name}.tmTheme").read_bytes())
        == theme,
        "CLI selection",
    )
    if (state / "installed-theme.txt").exists():
        check(
            decode(state / "installed-theme.txt") == share,
            "captured desktop export at import time",
        )
