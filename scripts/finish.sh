#!/bin/bash
# Join picture and sound, set loudness to -14 LUFS, keep the file under MAX_MB (22). From the PROJECT folder:
#   bash <skill>/scripts/finish.sh <render name> <final name>    -> out/final/<final name>.mp4
set -e
A="out/$1_audio.wav"; V="out/$1_silent.mp4"; O="out/final/$2.mp4"; mkdir -p out/final
[ -s "$A" ] && [ -s "$V" ] && [ -n "$2" ] || { echo "need $V, $A and a final name"; exit 1; }
J=$(ffmpeg -nostdin -hide_banner -i "$A" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$J" | sed -n "s/.*\"$1\" : \"\(.*\)\".*/\1/p"; }
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V")
R=$(awk -v d="$D" -v m="${MAX_MB:-22}" 'BEGIN{r=m*8000*0.93/d-200; if(r>5300)r=5300; printf "%d",r}')
ffmpeg -nostdin -v error -y -i "$V" -i "$A" -map 0:v -map 1:a -c:v libx264 -preset slow -crf 19 -maxrate ${R}k -bufsize $((R*17/10))k \
  -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=44100" \
  -c:a aac -b:a 192k -movflags +faststart "$O"
echo "ok $O"
