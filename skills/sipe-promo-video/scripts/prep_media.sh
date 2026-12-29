#!/bin/bash
# Prepare a shoot. Run from the PROJECT folder:  bash <skill>/scripts/prep_media.sh <shoot-folder>
# Reads the shoot only; originals are never changed. Safe to run again (skips what is done).
#   work/px/<name>.mp4     1080x1920 30 fps copies with the approved colour look baked in (iPhone HLG clips)
#   work/photo/<name>.jpg  upright JPGs, long side 2600 px
#   work/vtimes.csv, work/ptimes.csv   file,real capture time
# LOOK_EV=0.6 is the exposure lift of the look (0 = darkest). JOBS=4 is how many run at once.
set -e
[ -d "$1" ] || { echo "usage: prep_media.sh <shoot-folder>"; exit 1; }
SRC="$(cd "$1" && pwd)"; S="$(cd "$(dirname "$0")" && pwd)"; export W="$PWD/work" PY="${PYTHON:-python3}"
mkdir -p "$W/px" "$W/photo" "$W/photo_safe" out; export LUT="$W/look.cube"
"$PY" "$S/make_lut.py" "$LUT" "${LOOK_EV:-0.6}"
export IM=""; command -v magick >/dev/null && IM=magick

clip(){ f="$1"; b="$(basename "${f%.*}")"; b="${b// /_}"; o="$W/px/$b.mp4"; [ -s "$o" ] && return 0
  v="scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
  case "$(ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer -of csv=p=0 "$f")" in
    arib-std-b67*) v="fps=30,scale=in_color_matrix=bt2020:in_range=tv,format=gbrp10le,lut3d='$LUT':interp=trilinear,$v,scale=out_color_matrix=bt709:out_range=tv";;
    *) v="fps=30,$v"; echo "note: $b is not HLG, so it has no colour look";;
  esac
  ffmpeg -nostdin -v error -y -i "$f" -map 0:v:0 -map 0:a:0? -vf "$v,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709" \
    -c:v libx264 -preset veryfast -crf 14 -g 15 -c:a aac -b:a 192k -ac 2 "$W/px/$b.tmp.mp4" && mv "$W/px/$b.tmp.mp4" "$o"; }
photo(){ f="$1"; b="$(basename "${f%.*}")"; o="$W/photo/${b// /_}.jpg"; [ -s "$o" ] && return 0
  if [ -n "$IM" ]; then "$IM" "$f" -auto-orient -resize '2600x2600>' -quality 92 "$o"
  else sips -s format jpeg -s formatOptions 92 -Z 2600 "$f" --out "$o" >/dev/null 2>&1
    "$PY" -c "import sys; from PIL import Image, ImageOps; p=sys.argv[1]; ImageOps.exif_transpose(Image.open(p)).convert('RGB').save(p, quality=93)" "$o"; fi; }
ptime(){ if [ -n "$IM" ]; then "$IM" identify -format '%[EXIF:DateTimeOriginal]' "$1" 2>/dev/null | head -1; else sips -g creation "$1" 2>/dev/null | sed -n 's/.*creation: //p'; fi; }
export -f clip photo

# A Live Photo is a .HEIC plus a short .MOV with the same name: only the photo is used.
find "$SRC" -type f \( -iname '*.mov' -o -iname '*.mp4' -o -iname '*.m4v' \) | sort | while read -r f; do
  p="${f%.*}"; if [ -e "$p.HEIC" ] || [ -e "$p.heic" ]; then continue; fi; printf '%s\n' "$f"; done > "$W/clips.txt"
find "$SRC" -type f \( -iname '*.heic' -o -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' \) | sort > "$W/photos.txt"
tr '\n' '\0' < "$W/clips.txt" | xargs -0 -P "${JOBS:-4}" -I{} bash -c 'clip "$1"' _ {}
tr '\n' '\0' < "$W/photos.txt" | xargs -0 -P "${JOBS:-4}" -I{} bash -c 'photo "$1"' _ {}
"$PY" "$S/times.py" < "$W/clips.txt" > "$W/vtimes.csv"
while read -r f; do echo "$(basename "$f"),$(ptime "$f")"; done < "$W/photos.txt" > "$W/ptimes.csv"
echo "clips: $(ls "$W/px" | grep -vc tmp)/$(wc -l < "$W/clips.txt" | tr -d ' ')  photos: $(ls "$W/photo" | wc -l | tr -d ' ')/$(wc -l < "$W/photos.txt" | tr -d ' ')"
