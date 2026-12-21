"""Compensate for an explicit Firefox UI scale without fixing the GTK font."""
import re
import subprocess


def scale_css(profile):
    header = "/* Woodpile-Dark | Generated from desktop and profile scale */\n"
    scales = []
    for path in (profile / "prefs.js", profile / "user.js"):
        if path.is_file():
            scales.extend(re.findall(
                r'''(?m)^\s*user_pref\(["']layout\.css\.devPixelsPerPx["'],\s*["']?(-?\d+(?:\.\d+)?)["']?\s*\);''',
                path.read_text(),
            ))
    if not scales or float(scales[-1]) <= 0:
        return header
    browser = float(scales[-1])
    try:
        result = subprocess.check_output(
            ["gsettings", "get", "org.cinnamon.desktop.interface", "scaling-factor"],
            text=True, stderr=subprocess.DEVNULL,
        )
        desktop = int(result.split()[-1])
    except (OSError, subprocess.CalledProcessError, ValueError, IndexError):
        return header
    if desktop <= 0 or desktop == browser:
        return header
    # The root font already contains Cinnamon's text scale. Correct only
    # the display-scale difference, without multiplying text scaling twice.
    return header + f":root {{ --woodpile-label-size: {desktop / browser:.6f}rem; }}\n"
