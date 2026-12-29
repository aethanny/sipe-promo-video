"""Token-cheap media inventory. Run from the PROJECT folder after promo.py prep.
Writes work/inventory/photos_NN.jpg (24 numbered thumbs per sheet) and clips_NN.jpg
(6 clips per sheet, 5 frames each across the clip, labelled with name, length and time).
Look at THESE sheets (a few images) instead of opening every photo/clip."""
import csv, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
W = "work"; OUT = f"{W}/inventory"; os.makedirs(OUT, exist_ok=True)
try: F = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts", "Inter-Bold.otf"), 22)
except Exception: F = ImageFont.load_default()
def times(p):
    d = {}
    if os.path.exists(p):
        for r in csv.reader(open(p, encoding="utf-8")):
            if len(r) >= 2: d[os.path.splitext(r[0])[0].replace(" ", "_")] = r[1]
    return d
def label(im, txt):
    d = ImageDraw.Draw(im); d.rectangle((0, 0, im.width, 30), fill=(0, 0, 0)); d.text((6, 3), txt, font=F, fill=(255, 220, 0)); return im
pt = times(f"{W}/ptimes.csv"); vt = times(f"{W}/vtimes.csv")
photos = sorted(os.listdir(f"{W}/photo"), key=lambda n: (pt.get(os.path.splitext(n)[0], ""), n))
TW, TH = 240, 320
for k in range(0, len(photos), 24):
    sheet = Image.new("RGB", (6 * TW, 4 * TH), (30, 30, 30))
    for i, n in enumerate(photos[k:k + 24]):
        im = Image.open(f"{W}/photo/{n}").convert("RGB"); im.thumbnail((TW, TH))
        c = Image.new("RGB", (TW, TH), (30, 30, 30)); c.paste(im, ((TW - im.width) // 2, (TH - im.height) // 2))
        t = pt.get(os.path.splitext(n)[0], "")[-8:-3]
        sheet.paste(label(c, f"{os.path.splitext(n)[0].replace('IMG_', '')} {t}"), ((i % 6) * TW, (i // 6) * TH))
    sheet.save(f"{OUT}/photos_{k // 24:02d}.jpg", quality=80)
clips = sorted(os.listdir(f"{W}/px"), key=lambda n: (vt.get(os.path.splitext(n)[0], ""), n))
FW, FH = 162, 288
for k in range(0, len(clips), 6):
    sheet = Image.new("RGB", (5 * FW, 6 * FH), (30, 30, 30))
    for r, n in enumerate(clips[k:k + 6]):
        p = f"{W}/px/{n}"
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout or 0)
        for j in range(5):
            t = d * (0.05 + 0.225 * j)
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", p, "-frames:v", "1", "-vf", f"scale={FW}:{FH}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            if len(raw) == FW * FH * 3:
                im = Image.frombytes("RGB", (FW, FH), raw)
                if j == 0: label(im, f"{os.path.splitext(n)[0].replace('IMG_', '')} {d:.0f}s {vt.get(os.path.splitext(n)[0], '')[11:16]}")
                sheet.paste(im, (j * FW, r * FH))
    sheet.save(f"{OUT}/clips_{k // 6:02d}.jpg", quality=78)
print(f"{len(photos)} photos, {len(clips)} clips -> {OUT}/")
