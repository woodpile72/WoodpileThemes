"""Woodpile-Dark per-user installer. Only restore settings still owned by us."""

import argparse, json, os, re, shutil, subprocess, sys, tempfile, tomllib, ast
from pathlib import Path

repo = Path(__file__).resolve().parents[1]
home = Path.home()
name = "Woodpile-Dark"
state = Path(os.environ.get("XDG_STATE_HOME", home / ".local/state")) / "WoodpileThemes"
data = Path(os.environ.get("XDG_DATA_HOME", home / ".local/share")) / "WoodpileThemes"
codex = Path(os.environ.get("CODEX_HOME", home / ".codex"))
settings = {
    "gtk": [
        (f"org.{d}.desktop.{s}", k)
        for d in ("cinnamon", "gnome")
        for s, k in [("interface", "gtk-theme"), ("wm.preferences", "theme")]
    ],
    "cinnamon": [("org.cinnamon.theme", "name")],
}
components = [*settings, "firefox", "chromium", "codex-desktop", "codex-cli"]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("action", choices=["install", "uninstall"])
parser.add_argument(
    "component", nargs="?", default="all", choices=["all", "codex", *components]
)
args = parser.parse_args()
install = args.action == "install"
state.mkdir(parents=True, exist_ok=True, mode=0o700)
data.mkdir(parents=True, exist_ok=True)


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink():
        raise ValueError(f"Unexpected symlink: {path}")
    if path.exists() and path.read_bytes() == content:
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(content)
    if path.exists():
        shutil.copymode(path, f.name)
    os.replace(f.name, path)


def store(path, record):
    write(path, json.dumps(record, indent=2).encode())


def run(*args):
    return subprocess.check_output(args, text=True).strip()


def get(s, k):
    return ast.literal_eval(run("gsettings", "get", s, k))


def desktop(component, record):
    link = home / ".themes" / name
    live = data / name
    if install:
        if os.path.lexists(link) and (not link.is_symlink() or link.readlink() != live):
            sys.exit(f"Existing unmanaged theme: {link}")
        if live.exists() and not any(
            (state / (c + ".json")).exists() for c in settings
        ):
            sys.exit(f"Existing unmanaged theme data: {live}")
        if not record.exists():
            store(record, [[s, k, get(s, k)] for s, k in settings[component]])
        if not getattr(desktop, "staged", False):
            link.parent.mkdir(parents=True, exist_ok=True)
            if live.is_symlink():
                sys.exit("Unexpected linked theme source")
            shutil.copytree(repo / "build" / name, live, dirs_exist_ok=True)
            if not link.is_symlink():
                link.symlink_to(live, target_is_directory=True)
            desktop.staged = True
        for s, k in settings[component]:
            if get(s, k) != name:
                run("gsettings", "set", s, k, name)
            assert get(s, k) == name
    else:
        for s, k, old in json.loads(record.read_text()):
            if get(s, k) == name:
                run("gsettings", "set", s, k, old)
        record.unlink()
        if not any((state / (c + ".json")).exists() for c in settings):
            if link.is_symlink() and link.readlink() == live:
                link.unlink()
            if live.exists():
                live.rename(Path(tempfile.mkdtemp(dir=data, prefix="removed-")) / name)
    print(component, [(k, get(s, k)) for s, k in settings[component]])


def cli(record):
    config = codex / "config.toml"
    target = codex / "themes" / (name + ".tmTheme")
    text = config.read_text() if config.exists() else ""
    parsed = tomllib.loads(text)
    old = parsed.get("tui", {}).get("theme")
    section = re.search(r"(?ms)^\[tui\][^\n]*\n(.*?)(?=^\[|\Z)", text)
    line = (
        re.search(
            r"""(?m)^([ \t]*theme[ \t]*=[ \t]*)("[^"\n]*"|'[^'\n]*')""", section[1]
        )
        if section
        else None
    )
    if old is not None and not line:
        sys.exit("Unsupported TOML layout. No changes made to CLI configuration.")
    if record.exists() and json.loads(record.read_text())["home"] != str(codex):
        sys.exit("This state belongs to another CODEX_HOME.")
    if install:
        if not record.exists():
            if target.exists():
                sys.exit(f"Existing unmanaged theme: {target}")
            store(
                record,
                {
                    "theme": line[2] if line else None,
                    "section": bool(section),
                    "file": config.exists(),
                    "home": str(codex),
                },
            )
        write(target, (repo / "codex/cli" / target.name).read_bytes())
        value = json.dumps(name)
    else:
        info = json.loads(record.read_text())
        value = info["theme"]
    if install or old == name:
        if line:
            start = section.start(1)
            if value is not None:
                text = (
                    text[: start + line.start(2)] + value + text[start + line.end(2) :]
                )
            else:
                text = text[: start + line.start()] + re.sub(
                    r"^[^\n]*\n?", "", text[start + line.end() :], count=1
                )
        elif install and section:
            text = (
                text[: section.start(1)]
                + "theme = "
                + value
                + "\n"
                + text[section.start(1) :]
            )
        elif install:
            text += "\n[tui]\ntheme = " + value + "\n"
        if not install and not info["section"]:
            text = re.sub(r"\n\[tui\]\n\Z", "", text)
        assert tomllib.loads(text).get("tui", {}).get("theme") == (
            json.loads(value)
            if install
            else (tomllib.loads("t=" + value)["t"] if value else None)
        )
        if not install and not info["file"] and not text:
            config.unlink(missing_ok=True)
        else:
            write(config, text.encode())
    if not install:
        if target.exists():
            target.rename(
                Path(tempfile.mkdtemp(dir=target.parent, prefix=".removed-"))
                / target.name
            )
        record.unlink()
    print("Codex CLI theme:", tomllib.loads(text).get("tui", {}).get("theme"))


def chromium(record):
    base = Path(os.environ.get("XDG_CONFIG_HOME", home / ".config")) / "chromium"
    if install:
        local = json.loads((base / "Local State").read_text())["profile"]
        profile = (
            os.environ.get("WOODPILE_CHROMIUM_PROFILE")
            or local.get("last_used")
            or (local.get("last_active_profiles") or ["Default"])[0]
        )
        if profile in (".", "..") or Path(profile).name != profile:
            sys.exit("WOODPILE_CHROMIUM_PROFILE must be a profile folder name.")
        prefs = json.loads((base / profile / "Preferences").read_text())
        current = prefs.get("extensions", {}).get("theme", {})
        if record.exists() and json.loads(record.read_text())["profile"] != profile:
            sys.exit("Chromium profile changed. Restore the previous profile first.")
        if not record.exists():
            store(record, dict(profile=profile, previous=current))
        path = data / "chromium"
        write(path / "manifest.json", (repo / "chromium/manifest.json").read_bytes())
        if current.get("pack") == str(path):
            print("Chromium already uses", name)
        elif not os.path.lexists(base / "SingletonLock"):
            subprocess.Popen(
                [
                    "chromium",
                    "--profile-directory=" + profile,
                    "--load-extension=" + str(path),
                ],
                start_new_session=True,
            )
            print("Requested Chromium theme loading. Verify in Appearance.")
        else:
            print(
                "Chromium is running. In chrome://extensions choose Load unpacked:",
                path,
            )
    else:
        saved = json.loads(record.read_text())
        print(
            "Chromium Settings → Appearance → restore",
            saved["previous"],
            "for",
            saved["profile"],
        )
        prefs = json.loads((base / saved["profile"] / "Preferences").read_text())
        current = prefs.get("extensions", {}).get("theme", {})
        if current.get("pack") == str(data / "chromium"):
            print(
                "Restore the prior theme in Chromium first, then run uninstall.sh chromium again."
            )
            return
        (data / "chromium" / "manifest.json").unlink(missing_ok=True)
        record.unlink()


def app(record):
    path = data / "codex-desktop" / (name + ".txt")
    if install:
        write(path, (repo / "codex/desktop" / path.name).read_bytes())
        if not record.exists():
            store(
                record, {"restore": "previous-theme.txt", "mode": "previous-mode.txt"}
            )
        if not (state / "previous-theme.txt").exists():
            print(
                "Before import, export the original dark theme and use scripts/codex-share.py save --mode MODE."
            )
        print("Codex Appearance → Dark → Import theme:", path)
    else:
        if (state / "previous-theme.txt").exists():
            print(
                "Use scripts/codex-share.py restore, then import the clipboard in Appearance and restore color mode."
            )
        else:
            print("Restore your previous theme in Appearance.")
        path.unlink(missing_ok=True)
        record.unlink()


if install:
    subprocess.run([sys.executable, repo / "scripts/build.py"], check=True)
for component in (
    components
    if args.component == "all"
    else components[-2:] if args.component == "codex" else [args.component]
):
    record = state / (component + ".json")
    if component == "firefox":
        profile = os.environ.get("WOODPILE_FIREFOX_PROFILE")
        subprocess.run(
            [
                sys.executable,
                repo / "firefox/profile.py",
                args.action,
                *([profile] if profile else []),
            ],
            check=True,
        )
    elif not install and not record.exists():
        continue
    elif component in settings:
        desktop(component, record)
    else:
        {"codex-cli": cli, "codex-desktop": app, "chromium": chromium}[component](
            record
        )
