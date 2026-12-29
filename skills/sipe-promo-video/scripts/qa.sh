#!/bin/bash
# Finish one video and measure it. From the PROJECT folder:  bash <skill>/scripts/qa.sh <render name> <final name>
# Prints PASS/FAIL lines and makes work/qa_<final name>.jpg, a contact sheet that you must look at yourself.
S="$(cd "$(dirname "$0")" && pwd)"; bash "$S/finish.sh" "$1" "$2" || exit 1
f="out/final/$2.mp4"; bad=0
t(){ if [ "$1" = 1 ]; then echo "PASS $2"; else echo "FAIL $2"; bad=1; fi; }
v=$(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,pix_fmt,r_frame_rate -of csv=p=0 "$f")
a=$(ffprobe -v error -select_streams a:0 -show_entries stream=codec_name -of csv=p=0 "$f")
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
l=$(ffmpeg -nostdin -hide_banner -i "$f" -af ebur128=peak=true -f null - 2>&1 | awk '/^ +I:/{i=$2} /^ +Peak:/{p=$2} END{print i, p}')
b=$(ffmpeg -nostdin -hide_banner -i "$f" -vf "scale=360:-2,blackdetect=d=0.05,freezedetect=n=0.0003:d=1.2" -an -f null - 2>&1 | grep -oE '(black_start|freeze_start|freeze_end)[^ ]* ?[0-9.]+' | tr '\n' ' ')
s=$(wc -c < "$f" | awk '{printf "%.1f", $1/1000000}')
t "$([ "$v" = "h264,1080,1920,yuv420p,30/1" ] && [ "$a" = aac ] && echo 1)" "format: $v + $a, ${d}s"
t "$(echo "$l" | awk '{print ($1>=-15 && $1<=-13 && $2<=-0.9)?1:0}')" "loudness and peak: $l (want -14, peak under -1)"
t "$(echo "$s" | awk -v m="${MAX_MB:-22}" '{print ($1<=m)?1:0}')" "size: ${s} MB"
if [ -z "$b" ]; then echo "PASS no black or frozen part"; else echo "LOOK $b (a still CTA card can count as frozen)"; fi
r=$(awk -v d="$d" 'BEGIN{printf "%.4f", 45/d}')
ffmpeg -nostdin -v error -y -i "$f" -vf "fps=$r:start_time=0,scale=270:-2,tile=9x5" -frames:v 1 -q:v 3 "work/qa_$2.jpg"
echo "now look at work/qa_$2.jpg"; exit $bad
