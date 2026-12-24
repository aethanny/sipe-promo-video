#!/bin/bash
# Run a video file with the kit on the path. From the PROJECT folder:
#   PREVIEW=0,2,8 bash <skill>/scripts/run.sh videos/x.py     stills only  -> work/prev_x.jpg
#   bash <skill>/scripts/run.sh videos/x.py                   full render  -> out/x_silent.mp4 + out/x_audio.wav
#   AUDIO_ONLY=1 bash <skill>/scripts/run.sh videos/x.py      sound only
S="$(cd "$(dirname "$0")" && pwd)"
PYTHONPATH="$S" PROMO_ROOT="${PROMO_ROOT:-$PWD}" exec "${PYTHON:-python3}" "$@"
