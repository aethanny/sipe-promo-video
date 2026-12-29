"""Finish one video and measure it (promo.py finish). Joins picture and sound, sets loudness to -14 LUFS and keeps the
file under --max-mb. Prints PASS/FAIL lines and makes work/qa_<final name>.jpg, a sheet that you must look at yourself."""
import json, os, re, subprocess


def tool(*a): return subprocess.run(a, capture_output=True, text=True, encoding="utf-8", errors="replace")
def probe(f, what, *sel): return tool("ffprobe", "-v", "error", *sel, "-show_entries", what, "-of", "csv=p=0", f).stdout.strip()
def ff(*a): return tool("ffmpeg", "-nostdin", "-hide_banner", *a)


def join(name, final, max_mb):
    a, v, o = f"out/{name}_audio.wav", f"out/{name}_silent.mp4", f"out/final/{final}.mp4"; os.makedirs("out/final", exist_ok=True)
    for f in (a, v):
        if not os.path.exists(f) or not os.path.getsize(f): raise SystemExit(f"missing {f}: render the video first")
    base = "loudnorm=I=-14:TP=-1.5:LRA=11"
    e = ff("-i", a, "-af", base + ":print_format=json", "-f", "null", "-").stderr; j = json.loads(e[e.rindex("{"):e.rindex("}") + 1])
    rate = int(min(5300, max_mb * 8000 * 0.93 / float(probe(v, "format=duration")) - 200))
    r = ff("-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "19",
           "-maxrate", f"{rate}k", "-bufsize", f"{rate * 17 // 10}k", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
           "-color_trc", "bt709", "-af", f"{base}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
           f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=44100",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", o)
    if r.returncode: raise SystemExit(r.stderr)
    print("ok", o); return o


def main(name, final, max_mb=22):
    f = join(name, final, max_mb); bad = 0; os.makedirs("work", exist_ok=True)
    def t(good, text):
        nonlocal bad; bad += not good; print("PASS" if good else "FAIL", text)
    v = probe(f, "stream=codec_name,width,height,pix_fmt,r_frame_rate", "-select_streams", "v:0")
    a = probe(f, "stream=codec_name", "-select_streams", "a:0"); d = float(probe(f, "format=duration")); mb = os.path.getsize(f) / 1e6
    e = ff("-i", f, "-af", "ebur128=peak=true", "-f", "null", "-").stderr
    last = lambda pat: float((re.findall(pat, e) or ["nan"])[-1]); i, p = last(r"(?m)^ +I: +(\S+)"), last(r"(?m)^ +Peak: +(\S+)")
    b = re.findall(r"(?:black_start|freeze_start|freeze_end): ?[\d.]+", ff("-i", f, "-vf",
                   "scale=360:-2,blackdetect=d=0.05,freezedetect=n=0.0003:d=1.2", "-an", "-f", "null", "-").stderr)
    t(v == "h264,1080,1920,yuv420p,30/1" and a == "aac", f"format: {v} + {a}, {d:.2f}s")
    t(-15 <= i <= -13 and p <= -0.9, f"loudness and peak: {i} {p} (want -14, peak under -1)")
    t(mb <= max_mb, f"size: {mb:.1f} MB")
    print("LOOK " + " ".join(b) + " (a still CTA card can count as frozen)" if b else "PASS no black or frozen part")
    ff("-v", "error", "-y", "-i", f, "-vf", f"fps={45 / d:.4f}:start_time=0,scale=270:-2,tile=9x5", "-frames:v", "1", "-q:v", "3", "-update", "1", f"work/qa_{final}.jpg")
    print(f"now look at work/qa_{final}.jpg"); return 1 if bad else 0
