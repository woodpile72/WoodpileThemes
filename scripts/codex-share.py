#!/usr/bin/env python3
"""Transfer a native dark-mode share string with user-controlled clipboard access."""
import argparse, json, os, subprocess
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("action", choices=["save", "copy", "restore", "verify"])
parser.add_argument("--mode", choices=["light", "dark", "system"])
args = parser.parse_args()
state = (
    Path(os.environ.get("XDG_STATE_HOME", Path.home() / ".local/state"))
    / "WoodpileThemes"
)
state.mkdir(mode=0o700, parents=True, exist_ok=True)
old = state / "previous-theme.txt"
mode = state / "previous-mode.txt"
current = Path(__file__).resolve().parents[1] / "codex/desktop/Woodpile-Dark.txt"


def parse(s):
    prefix = "codex-theme-v1:"
    if not s.startswith(prefix):
        parser.error("Copy a theme from Appearance first.")
    body = json.loads(s[len(prefix) :])
    if body["variant"] != "dark" or "theme" not in body:
        parser.error("Expected a dark theme export.")
    return body


if args.action in ("save", "verify"):
    raw = subprocess.check_output(
        ["xclip", "-selection", "clipboard", "-o"], text=True
    ).strip()
    parsed = parse(raw)
    if args.action == "save":
        if not args.mode or old.exists() or mode.exists():
            parser.error(
                "Supply --mode and keep the existing backup intact if one exists."
            )
        old.write_text(raw + "\n")
        mode.write_text(args.mode + "\n")
        print("Saved the previous dark theme and mode under", state)
    else:

        def canonical(obj):
            return json.dumps(obj, sort_keys=True).lower()

        if canonical(parsed) != canonical(parse(current.read_text())):
            parser.error("The current export differs from Woodpile-Dark.")
        print("Desktop theme export matches Woodpile-Dark.")
else:
    restore = args.action == "restore"
    raw = (old if restore else current).read_text().strip()
    parse(raw)
    subprocess.run(
        ["xclip", "-selection", "clipboard", "-i"], input=raw, text=True, check=True
    )
    print("Paste into Appearance → Dark → Import theme.")
    if restore:
        print("Then select the previous mode:", mode.read_text().strip())
