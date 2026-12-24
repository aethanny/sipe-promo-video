#!/bin/bash
# One-time setup on macOS:  bash install_mac.sh
set -e
if ! command -v brew >/dev/null; then
  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
  eval "$(/opt/homebrew/bin/brew shellenv 2>/dev/null || /usr/local/bin/brew shellenv)"
fi
brew install python@3.12 ffmpeg
python3 -m pip install --user --break-system-packages numpy pillow scipy 2>/dev/null || python3 -m pip install --user numpy pillow scipy
ffmpeg -version | head -1
python3 -c "import numpy, PIL, scipy; print('python libs OK')"
