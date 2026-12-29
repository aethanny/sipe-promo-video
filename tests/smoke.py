"""Full run of the video kit on made-up media, in folders with spaces and accents:  python tests/smoke.py
Makes an iPhone-like shoot (HLG clip, normal clip, Live Photo, rotated HEIC, JPG), then prep, inventory, bpm, hide,
preview, render and finish. Stops at the first thing that is wrong."""
import json, os, shutil, subprocess, sys, tempfile
import pillow_heif
from PIL import Image

KIT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "sipe-promo-video")
ROOT = os.path.join(tempfile.mkdtemp(), "Kelas Disember é", "23122026"); WORK = os.path.join(ROOT, "out", "_work")
os.makedirs(WORK); os.makedirs(os.path.join(ROOT, "video")); os.makedirs(os.path.join(ROOT, "photo"))


def ff(*a): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)
def promo(*a):
    r = subprocess.run([sys.executable, os.path.join(KIT, "scripts", "promo.py"), *a], cwd=WORK, capture_output=True, text=True, encoding="utf-8")
    print(">", *a, "\n" + r.stdout + r.stderr, flush=True)
    if r.returncode: sys.exit(f"FAILED: {a[0]}")
    return r.stdout
def need(ok, what):
    if not ok: sys.exit(f"WRONG: {what}")
def W(*p): return os.path.join(WORK, *p)


src = ["-f", "lavfi", "-i", "testsrc2=s=720x1280:r=30:d=5", "-f", "lavfi", "-i", "sine=d=5", "-shortest"]
hlg = ["-c:v", "libx265", "-preset", "ultrafast", "-pix_fmt", "yuv420p10le", "-x265-params", "log-level=error:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc",
       "-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-tag:v", "hvc1", "-metadata", "creation_time=2026-12-23T04:00:00Z"]
ff(*src, *hlg, os.path.join(ROOT, "video", "IMG_4155.MOV"))
ff(*src, "-c:v", "libx264", "-pix_fmt", "yuv420p", os.path.join(ROOT, "video", "IMG 4048 é.mp4"))
shutil.copy(os.path.join(ROOT, "video", "IMG_4155.MOV"), os.path.join(ROOT, "photo", "IMG_4170.MOV"))   # Live Photo: must be skipped
pillow_heif.register_heif_opener()
im = Image.new("RGB", (800, 600), (200, 40, 40)); im.paste((40, 40, 200), (400, 0, 800, 600)); e = im.getexif(); e[0x0112] = 6; e.get_ifd(0x8769)[0x9003] = "2026:12:23 12:34:56"
im.save(os.path.join(ROOT, "photo", "IMG_4170.HEIC"), exif=e.tobytes()); im.save(os.path.join(ROOT, "photo", "IMG_4171.jpg"), exif=e.tobytes())

promo("setup")
need("clips: 2/2  photos: 2/2" in promo("prep", ROOT), "prep counts")
need("clips: 2/2  photos: 2/2" in promo("prep", ROOT), "a second prep must not pick up its own output")
for n in ("IMG_4170", "IMG_4171"):
    p = Image.open(W("work", "photo", n + ".jpg")).convert("RGB"); need(p.size == (600, 800), f"{n} is not upright: {p.size}")
    need(p.getpixel((300, 100))[0] > 150 and p.getpixel((300, 700))[2] > 150, f"{n} is turned the wrong way")
t = open(W("work", "ptimes.csv"), encoding="utf-8").read(); need(t.count("2026:12:23 12:34:56") == 2, f"photo times: {t}")
need("IMG_4155.MOV,2026-12-2" in open(W("work", "vtimes.csv"), encoding="utf-8").read(), "clip time")
promo("inventory"); need(os.path.exists(W("work", "inventory", "clips_00.jpg")), "inventory sheet")
need(promo("bpm", os.path.join(KIT, "music", "84*.mp3")).count("level/4s") == 2, "bpm with a * in the name")
json.dump({"IMG_4171": [{"poly": [[100, 100], [300, 120], [300, 200], [100, 180]]}]}, open(W("work", "hide.json"), "w")); promo("hide")

v = open(os.path.join(KIT, "scripts", "template_video.py"), encoding="utf-8").read(); i, j = v.index("SHOTS = ["), v.index("HOOK = ")
v = v[:i] + 'SHOTS = [("4155", 1, 4, {}, None), ("IMG_4048_é", 1, 4, {}, "SEAL PEK"), ("P:4170", 0, 4, {}, "RENDANG DALAM PEK")]\n' + v[j:]
os.makedirs(W("videos")); open(W("videos", "demo.py"), "w", encoding="utf-8").write(v)
promo("preview", "videos/demo.py", "0,1,3"); need(os.path.exists(W("work", "prev_demo.jpg")), "preview sheet")
promo("render", "videos/demo.py")
out = promo("finish", "demo", "1_demo"); need(out.count("PASS") >= 3 and "FAIL" not in out, "final checks")
need(os.path.exists(W("work", "qa_1_demo.jpg")), "qa sheet")
print("ALL GOOD on", sys.platform, WORK)
if len(sys.argv) > 1:   # folder to copy the sheets to
    os.makedirs(sys.argv[1], exist_ok=True)
    for f in (W("work", "prev_demo.jpg"), W("work", "qa_1_demo.jpg"), W("work", "inventory", "clips_00.jpg"), W("work", "inventory", "photos_00.jpg")): shutil.copy(f, sys.argv[1])
