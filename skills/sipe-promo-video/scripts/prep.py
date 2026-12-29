"""Prepare a shoot (promo.py prep). Reads the shoot only; originals are never changed. Safe to run again.
  work/px/<name>.mp4     1080x1920 30 fps copies with the approved colour look baked in (iPhone HLG clips)
  work/photo/<name>.jpg  upright JPGs, long side 2600 px
  work/vtimes.csv, work/ptimes.csv   file,real capture time
--ev is the exposure lift of the look (0 = darkest). --jobs is how many clips run at once."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageOps
from times import local

S = os.path.dirname(os.path.abspath(__file__))
CLIP, PHOTO = (".mov", ".mp4", ".m4v"), (".heic", ".heif", ".jpg", ".jpeg", ".png")
BT709 = "format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709"


def stem(p): return os.path.splitext(os.path.basename(p))[0].replace(" ", "_")
def done(p): return os.path.exists(p) and os.path.getsize(p) > 0


def scan(shoot):
    """Clips and photos of the shoot, without this project's own folder and the shoot's out folder."""
    here, clips, photos = os.path.realpath("."), [], []
    skip = {os.path.realpath(os.path.join(shoot, "out")), os.path.realpath("work"), os.path.realpath("out")}
    if here != os.path.realpath(shoot): skip.add(here)
    for d, dirs, files in os.walk(shoot):
        dirs[:] = sorted(x for x in dirs if os.path.realpath(os.path.join(d, x)) not in skip)
        heic = {os.path.splitext(f)[0] for f in files if f.lower().endswith((".heic", ".heif"))}
        for f in sorted(files):
            base, ext = os.path.splitext(f); ext = ext.lower()
            if f.startswith("."): continue
            if ext in PHOTO: photos.append(os.path.join(d, f))
            elif ext in CLIP and base not in heic: clips.append(os.path.join(d, f))   # a Live Photo's .MOV is skipped
    return clips, photos


def clip(src):
    o = f"work/px/{stem(src)}.mp4"
    if done(o): return
    tmp = os.path.abspath(f"work/{stem(src)}.tmp.mp4")
    v = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
    trc = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer", "-of", "csv=p=0", src],
                         capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    if trc.startswith("arib-std-b67"):
        # ffmpeg runs inside work/, because a Windows path like C:\... cannot be written in a filter
        v = f"fps=30,scale=in_color_matrix=bt2020:in_range=tv,format=gbrp10le,lut3d=look.cube:interp=trilinear,{v},scale=out_color_matrix=bt709:out_range=tv"
    else: v = f"fps=30,{v}"; print(f"note: {stem(src)} is not HLG, so it has no colour look")
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src, "-map", "0:v:0", "-map", "0:a:0?", "-vf", f"{v},{BT709}",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-g", "15", "-c:a", "aac", "-b:a", "192k", "-ac", "2", tmp],
                       cwd="work", capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode or not done(tmp):
        if os.path.exists(tmp): os.remove(tmp)
        raise RuntimeError(r.stderr.strip()[-400:] or "ffmpeg made no file")
    os.replace(tmp, o)


def photo(src):
    o = f"work/photo/{stem(src)}.jpg"
    if done(o): return
    im = Image.open(src); icc = im.info.get("icc_profile"); im = ImageOps.exif_transpose(im).convert("RGB")
    im.thumbnail((2600, 2600), Image.LANCZOS); im.save(o + ".tmp", "JPEG", quality=92, icc_profile=icc); os.replace(o + ".tmp", o)


def photo_time(src):
    try: e = Image.open(src).getexif(); return str(e.get_ifd(0x8769).get(0x9003) or e.get(0x0132) or "").strip("\0 ")
    except Exception: return ""


def main(shoot, ev=0.6, jobs=4):
    if not os.path.isdir(shoot): print("no such folder:", shoot); return 1
    shoot = os.path.abspath(shoot)
    try: import pillow_heif; pillow_heif.register_heif_opener()
    except ImportError: print("pillow-heif is missing, so iPhone photos cannot be read. Install requirements.txt."); return 1
    for d in ("work/px", "work/photo", "work/photo_safe", "out"): os.makedirs(d, exist_ok=True)
    subprocess.run([sys.executable, os.path.join(S, "make_lut.py"), "work/look.cube", str(ev)], check=True)
    clips, photos = scan(shoot); bad = 0
    names = [stem(p) for p in clips]
    for n in sorted({n for n in names if names.count(n) > 1}): print(f"note: more than one clip is called {n}; only the first is used")
    def safe(job):
        try: job[0](job[1])
        except Exception as x: return f"FAILED {job[1]}: {x}"
    uniq = lambda ps: list({stem(p): p for p in reversed(ps)}.values())[::-1]
    with ThreadPoolExecutor(max(1, jobs)) as ex:
        for m in ex.map(safe, [(clip, p) for p in uniq(clips)] + [(photo, p) for p in uniq(photos)]):
            if m: bad += 1; print(m)
    for name, ps, f in (("vtimes", clips, local), ("ptimes", photos, photo_time)):
        with open(f"work/{name}.csv", "w", encoding="utf-8", newline="\n") as w:
            w.writelines(f"{os.path.basename(p)},{f(p)}\n" for p in ps)
    have = lambda d, ps: sum(done(f"work/{d[0]}/{stem(p)}.{d[1]}") for p in uniq(ps))
    print(f"clips: {have(('px', 'mp4'), clips)}/{len(clips)}  photos: {have(('photo', 'jpg'), photos)}/{len(photos)}")
    return 1 if bad else 0
