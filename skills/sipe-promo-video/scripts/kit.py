"""House kit: the Sipe look and the render loop. In a video file:  from kit import *
Holds the caption pill, headline, CTA card, joined-shot Feed and run() (preview, parallel render, audio).
Run video files with scripts/promo.py so that this folder is found."""
import functools, os, subprocess
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import engine2 as E2
from engine2 import *  # noqa: engine drawing, readers, SFX, Mix

WA_GREEN = (18, 122, 60)
os.makedirs(f"{ROOT}/out", exist_ok=True); os.makedirs(f"{ROOT}/work", exist_ok=True)


def title(t, size, fill=WHITE, maxw=960, shadow=False):
    """Headline in Wtf Horseland (all caps). shadow=True when it sits on footage."""
    return text_img(t, "horse", size, fill, maxw=maxw, shadow=shadow)


@functools.lru_cache(None)
def pill(t, size=62, bg=YEL, fg=INK, maxw=860):
    return box(text_img(t, "horse", size, fg, maxw=maxw), bg + (255,), 34, 24, 26)


def caption(fr, t, a, y=1400, **k):
    """Yellow caption pill. a = seconds since it appeared."""
    place(fr, pill(t, **k), W / 2, y, anchor="c", scale=0.9 + 0.1 * ease_out(a / 0.15), alpha=clamp(0.5 + a / 0.12))


def shade(fr, top=0.55, bot=0.5):
    """Soft dark fade behind headline and caption, so white text reads on bright footage."""
    if top: fr.alpha_composite(gradient(True, 760, top))
    if bot: fr.alpha_composite(gradient(False, 760, bot))


def full(arr): return Image.fromarray(arr).convert("RGBA")


def shot_reader(spec, w, h):
    """spec = (source, in-point, seconds, options). source '4155' = clip, 'P:4228' = photo."""
    s, tin, dur, kw = spec
    if s.startswith("P:"):
        return photo_reader(photo_path(s[2:]), dur, kw.get("z0", 1.0), kw.get("z1", 1.06), focus=kw.get("focus", (0.5, 0.5)), w=w, h=h)
    return clip_reader(s, tin, dur, kw.get("z0", 1.0), kw.get("z1", 1.05), dx=kw.get("dx", 0), dy=kw.get("dy", 0),
                       w=w, h=h, speed=kw.get("speed", 1.0), grade=False)   # colour is already baked by promo.py prep


class Feed:
    """Shots joined end to end in one window. get(t) with rising t; a shot is decoded only when needed."""
    def __init__(self, specs, w=W, h=H, t0=0.0):
        self.s, self.w, self.h, self.st, t = specs, w, h, [], t0
        for x in specs: self.st.append(t); t += x[2]
        self.end, self.i, self.k = t, -1, 0
        self.last = np.zeros((h, w, 3), np.uint8)
    def get(self, t):
        i = max([j for j, s in enumerate(self.st) if t >= s - 1e-4], default=-1)
        if i < 0 or t >= self.end + 1e-4: return self.last
        if i != self.i: self.i, self.k, self.g = i, 0, shot_reader(self.s[i], self.w, self.h)
        want = int(round((t - self.st[i]) * FPS))
        while self.k <= want:
            x = next(self.g, None); self.k += 1
            if x is None: break
            self.last = x
        return self.last


def cta(fr, a, head, sub="Kursus Retort Bersemuka bersama Pak Aji", bg=YEL, y0=360):
    """End card. head = 1-2 short lines tied to the concept. a = seconds since it appeared."""
    fr.paste(bg + (255,), (0, 0, W, H))
    place(fr, logo(170), W / 2, y0, anchor="tc"); y = y0 + 220
    for l in head:
        im = title(l, 112, INK, maxw=930)
        place(fr, im, W / 2, y + im.height / 2, anchor="c", scale=1 + 0.08 * (1 - ease_out(a / 0.25))); y += im.height + 22
    place(fr, text_img(sub, "SemiBold", 42, INK, maxw=920), W / 2, y + 14, anchor="tc"); y += 110
    wa = box(stack([text_img("WhatsApp", "SemiBold", 44, WHITE), text_img("019-262 4590", "Bold", 100, WHITE)], 8, "center"), WA_GREEN + (255,), 60, 28, 38)
    pulse = 1 + 0.02 * np.sin((a - 1) * 6) if a > 1 else 1
    if a > 0.3: place(fr, wa, W / 2, y + wa.height / 2 + 20, anchor="c", scale=pulse * back_out((a - 0.3) / 0.3))
    y += wa.height + 70
    place(fr, text_img("sipeglobal.com", "Bold", 58, INK), W / 2, y, anchor="tc")
    place(fr, text_img("SIPE GLOBAL SDN. BHD.  ·  Meru, Klang", "SemiBold", 36, INK), W / 2, y + 88, anchor="tc")


def _frame(draw, i):
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 255)); draw(fr, i / FPS); return fr


def _chunk(job):
    name, make, a, b, p = job; path = f"{ROOT}/out/{name}_part{p}.mp4"; wr, draw = Writer(path), make()
    for i in range(a, b): wr.write(_frame(draw, i))
    wr.close(); return path


def _preview(name, make, times):
    draw, ims, c = make(), [], 5
    for t in sorted(times): ims.append(_frame(draw, round(t * FPS)).convert("RGB").resize((400, 711), Image.LANCZOS))
    S = Image.new("RGB", (400 * c, 711 * -(-len(ims) // c)))
    for i, im in enumerate(ims): S.paste(im, (i % c * 400, i // c * 711))
    out = f"{ROOT}/work/prev_{name}.jpg"; S.save(out, quality=86); print(out)


def run(name, total, make, audio, jobs=4):
    """make() -> draw(frame_rgba, t); audio() -> stereo array. Both must be top-level functions, because the
    render is split over `jobs` processes. PREVIEW=0,1.5,3 makes a sheet of stills. AUDIO_ONLY=1 rebuilds sound."""
    pv = os.environ.get("PREVIEW")
    if pv: return _preview(name, make, [float(x) for x in pv.split(",")])
    n = int(round(total * FPS))
    if os.environ.get("AUDIO_ONLY") != "1":
        with ProcessPoolExecutor(jobs) as ex:
            parts = list(ex.map(_chunk, [(name, make, n * p // jobs, n * (p + 1) // jobs, p) for p in range(jobs)]))
        lst = f"{ROOT}/out/{name}_parts.txt"
        with open(lst, "w", encoding="utf-8") as f: f.write("".join(f"file '{os.path.basename(p)}'\n" for p in parts))   # names only: any folder name works
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                        f"{ROOT}/out/{name}_silent.mp4"], check=True)
        for p in parts + [lst]: os.remove(p)
    write_wav(f"{ROOT}/out/{name}_audio.wav", audio()); print("done", name, f"{total:.2f}s")
