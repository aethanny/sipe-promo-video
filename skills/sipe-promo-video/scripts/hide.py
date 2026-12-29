"""Hide private text (names, registration number, other people's phone numbers) on photos.
work/hide.json:  {"IMG_4228": [{"poly": [[x,y],[x,y],[x,y],[x,y]], "blur": 14}, ...]}   in work/photo pixels.
Follow the tilt of the paper or bag with the 4 corners, so the blur does not look like a random box.
promo.py hide  -> work/photo_safe/<name>.jpg (used first by the engine) and work/hide_check.jpg (zoomed: look at it)."""
import json, os
from PIL import Image, ImageDraw, ImageFilter
spec = json.load(open("work/hide.json", encoding="utf-8")); os.makedirs("work/photo_safe", exist_ok=True); crops = []
for name, areas in spec.items():
    src = f"work/photo/{name}.jpg"
    if not os.path.exists(src): raise SystemExit(f"no such photo: {src}")
    im = Image.open(src).convert("RGB")
    for a in areas:
        pts = [tuple(p) for p in a["poly"]]; m = Image.new("L", im.size, 0)
        ImageDraw.Draw(m).polygon(pts, fill=255); m = m.filter(ImageFilter.GaussianBlur(2))
        im = Image.composite(im.filter(ImageFilter.GaussianBlur(a.get("blur", 14))), im, m)
    im.save(f"work/photo_safe/{name}.jpg", quality=94)
    for a in areas:
        xs, ys = zip(*a["poly"]); q = 60
        c = im.crop((max(0, min(xs) - q), max(0, min(ys) - q), min(im.width, max(xs) + q), min(im.height, max(ys) + q)))
        c.thumbnail((480, 480)) if max(c.size) > 480 else None; s = 480 / max(c.size)
        crops.append(c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS))
if crops:
    S = Image.new("RGB", (4 * 490, 490 * -(-len(crops) // 4)), (40, 40, 40))
    for i, c in enumerate(crops): S.paste(c, (i % 4 * 490, i // 4 * 490))
    S.save("work/hide_check.jpg", quality=88)
print(len(spec), "photos,", len(crops), "areas hidden -> look at work/hide_check.jpg")
