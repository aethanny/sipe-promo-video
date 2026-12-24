import os as _os
SKILL = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), ".."))
ROOT = _os.path.abspath(_os.environ.get("PROMO_ROOT", _os.getcwd()))   # the project folder (media/, work/, out/)
MUSIC = f"{SKILL}/music"
"""Tiny frame-by-frame compositor: ffmpeg decodes clips, PIL draws overlays, ffmpeg encodes."""
import subprocess, numpy as np, os, math, functools
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
CLIPS = _os.environ.get("PROMO_RAW", f"{ROOT}/media/raw")   # raw .MOV folder for the old engine.clip_reader
INTER = f"{SKILL}/assets/fonts/Inter-" + "{}.otf"
# The headline font is not in the public repo (its licence does not allow sharing). Without it, headlines use Inter Black.
_HF = _os.environ.get("HEADLINE_FONT", f"{SKILL}/assets/fonts/wtf-horseland.ttf")
HORSE = _HF if _os.path.exists(_HF) else INTER.format("Black")
LOGO = f"{SKILL}/assets/logo.png"

YEL = (247, 194, 27); YEL2 = (255, 212, 0); INK = (27, 24, 21); PAPER = (247, 244, 238)
WHITE = (255, 255, 255); RED = (196, 40, 32); GREEN = (30, 168, 83)

# ---------- easing ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in_out(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def back_out(x, s=1.9):
    x = clamp(x); x -= 1; return x * x * ((s + 1) * x + s) + 1

# ---------- fonts / text ----------
@functools.lru_cache(None)
def font(name, size):
    path = HORSE if name == "horse" else INTER.format(name)
    return ImageFont.truetype(path, size)

@functools.lru_cache(None)
def text_img(text, fname, size, fill=WHITE, stroke=0, stroke_fill=INK, maxw=None, shadow=False):
    f = font(fname, size)
    while maxw and f.getlength(text) > maxw and size > 10:
        size -= 2; f = font(fname, size)
    l, t, r, b = f.getbbox(text, stroke_width=stroke)
    pad = 30 if shadow else 4
    im = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((pad - l, pad - t + 6), text, font=f, fill=(0, 0, 0, 150), stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(9)))
        d = ImageDraw.Draw(im)
    d.text((pad - l, pad - t), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im

def box(im, fill, padx=28, pady=18, radius=18, outline=None, width=0):
    out = Image.new("RGBA", (im.width + 2 * padx, im.height + 2 * pady), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle((0, 0, out.width - 1, out.height - 1), radius, fill=fill, outline=outline, width=width)
    out.alpha_composite(im, (padx, pady))
    return out

def stack(imgs, gap=0, align="left"):
    w = max(i.width for i in imgs); h = sum(i.height for i in imgs) + gap * (len(imgs) - 1)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); y = 0
    for i in imgs:
        x = 0 if align == "left" else (w - i.width) // 2 if align == "center" else w - i.width
        out.alpha_composite(i, (x, y)); y += i.height + gap
    return out

def hstack(imgs, gap=0):
    w = sum(i.width for i in imgs) + gap * (len(imgs) - 1); h = max(i.height for i in imgs)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); x = 0
    for i in imgs:
        out.alpha_composite(i, (x, (h - i.height) // 2)); x += i.width + gap
    return out

def check_icon(size, fill=GREEN, mark=WHITE):
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=fill)
    d.line([(s * .27, s * .52), (s * .44, s * .69), (s * .75, s * .34)], fill=mark, width=int(s * .11), joint="curve")
    return im.resize((size, size), Image.LANCZOS)

def circle_crop(im, size):
    im = im.convert("RGBA").resize((size * 4, size * 4), Image.LANCZOS)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).ellipse((0, 0, im.width - 1, im.height - 1), fill=255)
    im.putalpha(m); return im.resize((size, size), Image.LANCZOS)

@functools.lru_cache(None)
def logo(size):
    im = Image.open(LOGO).convert("RGBA")
    return circle_crop(im, size)

def place(frame, im, x, y, scale=1.0, alpha=1.0, anchor="tl", rot=0):
    """Composite RGBA `im` onto RGBA `frame`. anchor: tl / c (centre) / tc (top-centre)."""
    if alpha <= 0.001 or scale <= 0.01: return
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1.0:
        a = im.getchannel("A").point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    if anchor == "c": x, y = x - im.width / 2, y - im.height / 2
    elif anchor == "tc": x = x - im.width / 2
    elif anchor == "tr": x = x - im.width
    frame.alpha_composite(im, (int(round(x)), int(round(y))))

# ---------- sources ----------
def clip_reader(clip, tin, dur, z0=1.0, z1=1.06, dx=0.0, dy=0.0, grade=True, w=W, h=H, extra=""):
    """Yields RGB uint8 frames (h, w, 3), slow push-in from z0 to z1."""
    n = int(round(dur * FPS))
    zexpr = f"({z0}+({z1}-{z0})*min(t/{dur:.3f},1))"
    g = ",eq=contrast=1.06:saturation=1.12:brightness=0.01" if grade else ""
    vf = (f"fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
          f"scale=w='trunc({w}*{zexpr}/2)*2':h=-2:eval=frame,"
          f"crop={w}:{h}:x='(in_w-{w})/2*(1+{dx})':y='(in_h-{h})/2*(1+{dy})'{g}{extra},format=rgb24")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{tin:.3f}", "-i", f"{CLIPS}/IMG_{clip}.MOV",
                          "-t", f"{dur + 0.5:.3f}", "-vf", vf, "-frames:v", str(n), "-f", "rawvideo", "-"],
                         stdout=subprocess.PIPE)
    last = None
    for _ in range(n):
        buf = p.stdout.read(w * h * 3)
        if len(buf) < w * h * 3:
            assert last is not None, (clip, tin); yield last; continue
        last = np.frombuffer(buf, np.uint8).reshape(h, w, 3); yield last
    p.stdout.close(); p.wait()

def photo_reader(path, dur, z0=1.0, z1=1.08, focus=(0.5, 0.5), w=W, h=H, blur_bg=True):
    """Ken Burns on a still. If aspect differs a lot, show it whole over a blurred copy."""
    n = int(round(dur * FPS))
    im = Image.open(path).convert("RGB")
    s = max(w / im.width, h / im.height)
    big = im.resize((int(im.width * s * z1) + 2, int(im.height * s * z1) + 2), Image.LANCZOS)
    for k in range(n):
        z = z0 + (z1 - z0) * ease_in_out(k / max(n - 1, 1))
        cw, ch = w * z1 / z, h * z1 / z
        cx = focus[0] * big.width; cy = focus[1] * big.height
        x0 = clamp(cx - cw / 2, 0, big.width - cw); y0 = clamp(cy - ch / 2, 0, big.height - ch)
        yield np.asarray(big.resize((w, h), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch)))

def solid(color, dur, w=W, h=H):
    a = np.zeros((h, w, 3), np.uint8); a[:] = color
    for _ in range(int(round(dur * FPS))): yield a

# ---------- writer ----------
class Writer:
    def __init__(self, path):
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                   "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                                   "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
        self.n = 0
    def write(self, rgba):
        self.p.stdin.write(rgba.convert("RGB").tobytes()); self.n += 1
    def close(self):
        self.p.stdin.close(); self.p.wait()

def render(path, shots, overlay_fn, every=None):
    """shots: list of (generator_factory, dur, transition). overlay_fn(frame_rgba, t, shot_index, t_in_shot)."""
    wr = Writer(path); t = 0.0; idx = 0
    starts = []
    for si, (gen, dur, trans) in enumerate(shots):
        starts.append(t)
        n = int(round(dur * FPS))
        for k, arr in enumerate(gen()):
            if k >= n: break
            fr = Image.fromarray(arr).convert("RGBA")
            ts = k / FPS
            # transitions in
            if trans == "flash" and ts < 0.12:
                fr = Image.blend(fr, Image.new("RGBA", fr.size, (255, 255, 255, 255)), 1 - ts / 0.12)
            elif trans == "dip" and ts < 0.2:
                fr = Image.blend(fr, Image.new("RGBA", fr.size, (0, 0, 0, 255)), 1 - ts / 0.2)
            elif trans == "punch" and ts < 0.18:
                z = 1 + 0.12 * (1 - ease_out(ts / 0.18))
                cw, ch = W / z, H / z
                fr = fr.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
            overlay_fn(fr, t + ts, si, ts)
            wr.write(fr); idx += 1
        t += n / FPS
    wr.close()
    return starts, t

# ---------- audio ----------
def whoosh(dur=0.35, sr=44100, rng=np.random.default_rng(3)):
    n = int(dur * sr); x = rng.standard_normal(n)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / sr); X *= np.exp(-((f - 2500) / 2500) ** 2); x = np.fft.irfft(X, n)
    e = np.sin(np.linspace(0, np.pi, n)) ** 2
    return x * e / (np.abs(x).max() + 1e-9) * 0.5

def pop(dur=0.12, sr=44100):
    n = int(dur * sr); t = np.arange(n) / sr
    f = 900 * np.exp(-t * 25) + 300
    return np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 35) * 0.6

def hit(dur=0.6, sr=44100, rng=np.random.default_rng(5)):
    n = int(dur * sr); t = np.arange(n) / sr
    f = 40 + 120 * np.exp(-t * 20)
    body = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 5)
    nz = rng.standard_normal(n) * np.exp(-t * 14) * 0.25
    return (body + nz) * 0.8

def cash(sr=44100):
    n = int(0.5 * sr); t = np.arange(n) / sr; out = np.zeros(n)
    for k, f in enumerate([2093, 2637, 3136]):
        i = int(k * 0.05 * sr); m = n - i
        out[i:] += np.sin(2 * np.pi * f * t[:m]) * np.exp(-t[:m] * 9) * 0.25
    return out

def write_wav(path, st, sr=44100):
    import wave
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())

def read_wav(path):
    import wave
    w = wave.open(path); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32767
    return a.reshape(-1, w.getnchannels())

def nat_audio(clip, tin, dur, sr=44100):
    out = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{tin:.3f}", "-i", f"{CLIPS}/IMG_{clip}.MOV", "-t", f"{dur:.3f}",
                          "-vn", "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(out, np.float32).reshape(-1, 2).copy()
    n = int(dur * sr)
    if len(a) < n: a = np.vstack([a, np.zeros((n - len(a), 2), np.float32)])
    a = a[:n]; f = min(int(0.03 * sr), n // 2)
    if f: a[:f] *= np.linspace(0, 1, f)[:, None]; a[-f:] *= np.linspace(1, 0, f)[:, None]
    return a

def mux(video, wav, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)

def photo_fit_reader(path, dur, z0=1.0, z1=1.05, w=W, h=H, top=None, radius=28):
    """Whole photo (nothing cropped) fitted to width, over a darkened blurred copy of itself."""
    n = int(round(dur * FPS))
    im = Image.open(path).convert("RGB")
    s = max(w / im.width, h / im.height)
    bg = im.resize((int(im.width * s) + 2, int(im.height * s) + 2)).crop((0, 0, w, h)).filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new("RGB", bg.size, (0, 0, 0)), 0.35)
    fw = w - 80; fh = int(im.height * fw / im.width)
    fg = im.resize((fw, fh), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", fg.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, fw - 1, fh - 1), radius, fill=255); fg.putalpha(m)
    y = top if top is not None else (h - fh) // 2
    for k in range(n):
        z = z0 + (z1 - z0) * ease_in_out(k / max(n - 1, 1))
        fr = bg.copy().convert("RGBA")
        g = fg.resize((int(fw * z), int(fh * z)), Image.BILINEAR)
        fr.alpha_composite(g, (int((w - g.width) / 2), int(y + (fh - g.height) / 2)))
        yield np.asarray(fr.convert("RGB"))

@functools.lru_cache(None)
def gradient(top=True, height=760, strength=0.6):
    a = np.zeros((H, W), np.float32)
    y = np.arange(H, dtype=np.float32)
    u = np.clip((height - y) / height, 0, 1) if top else np.clip((y - (H - height)) / height, 0, 1)
    a[:] = (u * u * (3 - 2 * u) * 255 * strength)[:, None]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); im.putalpha(Image.fromarray(a.astype(np.uint8)))
    return im
