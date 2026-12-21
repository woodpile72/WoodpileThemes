"""Woodpile-Dark | Manage tagged imports without changing unrelated preferences."""

from pathlib import Path
from desktop_scale import scale_css
from contextlib import nullcontext
import argparse, configparser, os, re, shutil, tempfile, fcntl

name = "Woodpile-Dark"
src = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=name)
parser.add_argument("action", choices=["install", "uninstall"])
parser.add_argument("profile", nargs="?", type=Path)
args = parser.parse_args()
profile = args.profile
if not profile:
    base = Path.home() / ".mozilla/firefox"
    ini = configparser.ConfigParser(interpolation=None)
    ini.read(base / "installs.ini")
    paths = {base / ini[s]["Default"] for s in ini if ini.has_option(s, "Default")}
    if len(paths) != 1:
        parser.error("Specify the Firefox profile directory explicitly.")
    profile = paths.pop()
profile = profile.expanduser().resolve()
if not (profile / "prefs.js").is_file():
    parser.error(f"No Firefox prefs.js in {profile}")
chrome = profile / "chrome"
target = chrome / name
backup = profile / ("." + name + "-backup")
files = [chrome / "userChrome.css", chrome / "userContent.css", profile / "user.js"]
if any(p.is_symlink() for p in [chrome, target, backup, *files, profile / "prefs.js"]):
    parser.error("Resolve symlinked customizations manually before installing.")
key = b"toolkit.legacyUserProfileCustomizations.stylesheets"
pref = re.compile(
    rb'(?m)^[ \t]*user_pref\(["\x27]'
    + re.escape(key)
    + rb'["\x27],\s*(true|false)\s*\);[^\n]*(?:\n|$)'
)
line = b'user_pref("' + key + b'", true); // Woodpile-Dark\n'


def read(p):
    return p.read_bytes() if p.exists() else b""


def write(p, data):
    if p.exists() and read(p) == data:
        return
    with tempfile.NamedTemporaryFile(dir=p.parent, delete=False) as tmp:
        tmp.write(data)
    if p.exists():
        shutil.copymode(p, tmp.name)
    os.replace(tmp.name, p)


def tag(p):
    return f'@import url("{name}/{p.name}"); /* {name} */\n'.encode()


def previous_tag(p):
    # Migrate only imports made by the earlier local installer.
    return tag(p).replace(name.encode(), b"Arc-Dark-Focus")


def prepend(p):
    data = read(p)
    head = re.match(rb'(?:\xef\xbb\xbf)?(?:@charset "[^"]+";\s*)?', data).end()
    if tag(p) not in data:
        if previous_tag(p) in data:
            write(p, data.replace(previous_tag(p), tag(p), 1))
        else:
            write(p, data[:head] + tag(p) + data[head:])


prefs = profile / "prefs.js"
if args.action == "install":
    if not backup.exists():
        if target.exists() or any(tag(p) in read(p) for p in files[:2]):
            parser.error("Existing unmanaged Woodpile-Dark installation.")
        backup.mkdir(mode=0o700)
        for p in files:
            if p.exists():
                shutil.copy2(p, backup / p.name)
        previous = b"".join(m[0] for m in pref.finditer(read(prefs)))
        write(backup / "original-pref", previous)
        write(backup / "state", b"chrome" if chrome.exists() else b"")
    if not (backup / "state").is_file():
        parser.error("Incomplete backup. Inspect " + str(backup))
    (target / "chrome").mkdir(parents=True, exist_ok=True)
    if (target / "chrome").is_symlink():
        parser.error("Unexpected link in theme directory.")
    for p in [
        src / "userChrome.css",
        src / "userContent.css",
        *(src / "chrome").glob("*.css"),
    ]:
        write(target / p.relative_to(src), p.read_bytes())
    write(target / "chrome/profile-scale.css", scale_css(profile).encode())
    for p in files[:2]:
        prepend(p)
    user = read(files[2])
    values = pref.findall(user) or pref.findall(read(prefs))
    if not values or values[-1] != b"true":
        write(backup / "added-pref", b"1")
        write(files[2], user + b"\n" + line)
    print("Installed", name, "in", profile, "\nBackup", backup)
else:
    if not (backup / "state").exists():
        print(name, "is not installed in", profile)
        raise SystemExit
    if (backup / "added-pref").exists():
        lockfile = profile / ".parentlock"
        with lockfile.open("r+") if lockfile.exists() else nullcontext() as lock:
            try:
                if lock:
                    fcntl.lockf(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                parser.error(
                    "Close this Firefox profile before restoring its stylesheet preference."
                )
            data = read(prefs)
            original = read(backup / "original-pref")
            if b"".join(m[0] for m in pref.finditer(data)) != original:
                write(prefs, pref.sub(b"", data) + original)
    for p in files:
        marker = b"\n" + line if p == files[2] else tag(p)
        if marker not in read(p):
            continue
        original = read(backup / p.name)
        restore = (
            previous_tag(p) if p in files[:2] and previous_tag(p) in original else b""
        )
        data = read(p).replace(marker, restore, 1)
        if not data and not (backup / p.name).exists():
            p.unlink()
        else:
            write(p, data)
    # Keep edits or added files under the theme directory recoverable.
    if target.exists():
        target.rename(backup / "removed")
    if not read(backup / "state") and chrome.exists() and not any(chrome.iterdir()):
        chrome.rmdir()
    archived = Path(tempfile.mkdtemp(prefix="." + name + "-restored-", dir=profile))
    backup.rename(archived / "backup")
    print(
        "Uninstalled",
        name,
        "from",
        profile,
        "\nSaved originals and removed files in",
        archived,
    )
print("Restart Firefox to apply changes.")
