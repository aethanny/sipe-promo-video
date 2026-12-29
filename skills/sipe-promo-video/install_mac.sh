#!/bin/bash
# One-time setup on macOS:  bash install_mac.sh
set -e
S="$(cd "$(dirname "$0")" && pwd)"
if ! command -v brew >/dev/null; then
  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
  eval "$(/opt/homebrew/bin/brew shellenv 2>/dev/null || /usr/local/bin/brew shellenv)"
fi
command -v ffmpeg >/dev/null || brew install ffmpeg
python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))' 2>/dev/null || brew install python@3.12
python3 -m pip install --user --break-system-packages -r "$S/requirements.txt" 2>/dev/null || python3 -m pip install --user -r "$S/requirements.txt"
python3 "$S/scripts/promo.py" setup
