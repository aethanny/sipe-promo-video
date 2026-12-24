"""Engine extensions: proxy clips in work/px, speed ramps, mono font, Mix, CC0 music beds. Use this one for new videos."""
import subprocess, functools, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import engine as E
from engine import *  # noqa

PX = f"{ROOT}/work/px"
PHOTO = f"{ROOT}/work/photo"
SAFE = f"{ROOT}/work/photo_safe"
MONO = f"{SKILL}/assets/fonts/JetBrainsMono-" + "{}.ttf"


def clip_path(c):
    """c = '3050' (-> IMG_3050) or a full proxy name like 'DJI_0012' / 'IMG_2923_copy'."""
    p = f"{PX}/{c}.mp4"
    return p if os.path.exists(p) else f"{PX}/IMG_{c}.mp4"


def photo_path(n):
    """n = '3265' (-> IMG_3265) or a full name. Prefers the certificate-blurred copy in work/photo_safe."""
    for stem in (str(n), f"IMG_{n}"):
        for d in (SAFE, PHOTO):
            if os.path.exists(f"{d}/{stem}.jpg"): return f"{d}/{stem}.jpg"
    return f"{PHOTO}/IMG_{n}.jpg"


@functools.lru_cache(None)
def mono(weight, size):
    return ImageFont.truetype(MONO.format(weight), size)


@functools.lru_cache(None)
def mtext(text, weight, size, fill=INK):
    f = mono(weight, size)
    l, t, r, b = f.getbbox(text)
    im = Image.new("RGBA", (max(1, r - l + 8), max(1, b - t + 8)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 4 - t), text, font=f, fill=fill)
    return im


_dur_cache = {}


def clip_dur(c):
    if c not in _dur_cache:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", clip_path(c)],
                             capture_output=True, text=True).stdout
        _dur_cache[c] = float(out.strip())
    return _dur_cache[c]


def clip_reader(clip, tin, dur, z0=1.0, z1=1.06, dx=0.0, dy=0.0, grade=True, w=W, h=H, extra="", speed=1.0):
    """Frames from a 1080x1920 proxy. speed>1 = fast-forward. tin clamps so the read never runs off the end."""
    n = int(round(dur * FPS))
    src = dur * speed
    tin = max(0.0, min(tin, clip_dur(clip) - src - 0.05))
    zexpr = f"({z0}+({z1}-{z0})*min(t/{dur:.3f},1))"
    g = ",eq=contrast=1.06:saturation=1.12:brightness=0.01" if grade else ""
    sp = f"setpts=PTS/{speed},"
    vf = (f"{sp}fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
          f"scale=w='trunc({w}*{zexpr}/2)*2':h=-2:eval=frame,"
          f"crop={w}:{h}:x='(in_w-{w})/2*(1+{dx})':y='(in_h-{h})/2*(1+{dy})'{g}{extra},format=rgb24")
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "fatal", "-ss", f"{tin:.3f}", "-i", clip_path(clip),
                          "-t", f"{src + 0.6:.3f}", "-vf", vf, "-frames:v", str(n), "-an", "-f", "rawvideo", "-"],
                         stdout=subprocess.PIPE)
    last = None
    for _ in range(n):
        buf = p.stdout.read(w * h * 3)
        if len(buf) < w * h * 3:
            assert last is not None, (clip, tin); yield last; continue
        last = np.frombuffer(buf, np.uint8).reshape(h, w, 3); yield last
    p.stdout.close(); p.wait()


def nat_audio(clip, tin, dur, sr=44100, speed=1.0):
    src = dur * speed
    tin = max(0.0, min(tin, clip_dur(clip) - src - 0.05))
    af = f"atempo={min(speed, 2.0)}" + (f",atempo={speed / 2.0}" if speed > 2 else "")
    out = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{tin:.3f}", "-i", clip_path(clip), "-t", f"{src:.3f}",
                          "-vn", "-af", af, "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    a = np.frombuffer(out, np.float32).reshape(-1, 2).copy() if out else np.zeros((0, 2), np.float32)
    n = int(dur * sr)
    if len(a) < n: a = np.vstack([a, np.zeros((n - len(a), 2), np.float32)])
    a = a[:n]; f = min(int(0.02 * sr), n // 2)
    if f: a[:f] *= np.linspace(0, 1, f)[:, None]; a[-f:] *= np.linspace(1, 0, f)[:, None]
    return a


def frame_reader(clip, tin, dur, w, h, speed=1.0, grade=True):
    """Frames scaled/cropped to an arbitrary window size (for picture-in-layout)."""
    return clip_reader(clip, tin, dur, 1.0, 1.04, w=w, h=h, grade=grade, speed=speed)


def rounded(im, r):
    im = im.convert("RGBA"); m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    im.putalpha(m); return im


def tick(sr=44100):
    n = int(0.03 * sr); t = np.arange(n) / sr
    return np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 300) * 0.35


def blip(f=880, dur=0.08, sr=44100):
    n = int(dur * sr); t = np.arange(n) / sr
    return np.where((t * f) % 1 < 0.5, 1.0, -1.0) * np.exp(-t * 30) * 0.25


def buzz(sr=44100):
    n = int(0.5 * sr); t = np.arange(n) / sr
    return np.where((t * 110) % 1 < 0.5, 1.0, -1.0) * np.exp(-t * 6) * 0.2


def ding(sr=44100):
    n = int(0.9 * sr); t = np.arange(n) / sr; out = np.zeros(n)
    for f, g in ((1318.5, 0.3), (1975.5, 0.2), (2637, 0.12)):
        out += np.sin(2 * np.pi * f * t) * np.exp(-t * 4) * g
    return out


def printer(dur=0.35, sr=44100, rng=np.random.default_rng(11)):
    n = int(dur * sr); t = np.arange(n) / sr
    nz = rng.standard_normal(n)
    X = np.fft.rfft(nz); f = np.fft.rfftfreq(n, 1 / sr); X *= np.exp(-((f - 3000) / 1800) ** 2); nz = np.fft.irfft(X, n)
    am = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 38 * t))
    return nz / (np.abs(nz).max() + 1e-9) * am * 0.22


def shutter(sr=44100, rng=np.random.default_rng(13)):
    n = int(0.09 * sr); t = np.arange(n) / sr
    x = rng.standard_normal(n) * np.exp(-t * 60)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / sr); X *= np.exp(-((f - 4000) / 3000) ** 2)
    return np.fft.irfft(X, n) * 0.5


class Mix:
    def __init__(self, seconds, sr=44100):
        self.sr = sr; self.buf = np.zeros((int(seconds * sr) + sr, 2), np.float32)
    def add(self, x, at, g=1.0):
        x = np.asarray(x, np.float32)
        if x.ndim == 1: x = np.stack([x, x], 1)
        i = int(at * self.sr)
        if i >= len(self.buf) or i < 0: return
        x = x[:len(self.buf) - i]; self.buf[i:i + len(x)] += g * x
    def out(self, seconds, peak=0.95):
        b = self.buf[:int(seconds * self.sr)]
        b = b / (np.abs(b).max() + 1e-9) * peak
        f = int(0.4 * self.sr); b[-f:] *= np.linspace(1, 0, f)[:, None]
        return b


# ---- CC0 music beds (Freesound, CC0 1.0) ----
CC0 = MUSIC
def cc0_bed(mp3, seconds, ref_wav=None, offset=0.0, fade=1.5, sr=44100):
    """Decode a CC0 track, trim to `seconds`, fade out, and match RMS of the old synth bed."""
    own = f"{ROOT}/music/{mp3}"   # tracks downloaded for this project win over the bundled ones
    src = own if os.path.exists(own) else f"{CC0}/{mp3}"
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{offset:.3f}", "-i", src, "-t", f"{seconds + 0.5:.3f}",
                          "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    n = int(seconds * sr)
    if len(a) < n: a = np.vstack([a, np.zeros((n - len(a), 2), np.float32)])
    a = a[:n]
    fi = int(0.03 * sr); a[:fi] *= np.linspace(0, 1, fi)[:, None]
    fo = int(fade * sr); a[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5
    if ref_wav:   # target RMS level (float, ~0.1-0.15 for a bed) or a reference .wav path
        from engine import read_wav
        tgt = float(ref_wav) if isinstance(ref_wav, (int, float)) else float(np.sqrt((read_wav(ref_wav) ** 2).mean()))
        a *= tgt / (np.sqrt((a ** 2).mean()) + 1e-9)
    return a
