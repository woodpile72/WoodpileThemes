#!/bin/sh
# Woodpile Themes
set -eu
cd "$(dirname "$0")"
exec python3 scripts/manage.py uninstall "$@"
