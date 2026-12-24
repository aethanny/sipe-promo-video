"""Endless zoom: each photo sits inside the one before it (as a print, a phone or a pot lid) and the last one holds the first, so the video loops.
Made 23 Dec 2026. Shows the code pattern: the clips and the music (Freesound 713517, CC0) are not in the skill. Do not reuse the idea or the track."""
from kit import *
import cmath, math
from PIL import ImageChops
NW, NH = 1620, 2880; C0 = complex(NW/2, NH/2); K = NH/2600
BPM = 120; SEG = 2.0; HOLD = 4.7; END = 1.3; TOTAL = 26.0
INKC, WH, RD = (14, 14, 14), (250, 248, 242), (120, 24, 28)
# photo, crop x0 (source px), inset centre (source px), inset height (source px), clockwise angle, kind, border colour, caption
N = [
 ("3969", 330, (1452, 1318), 420, 18, "print", WH, None),
 ("4007", 230, None, 0, 0, "print", WH, "LAUK MASIH DALAM BEKAS"),
 ("4050", 470, (1603, 988), 372, -11, "phone", INKC, "PAK AJI ISI & SEAL PEK"),
 ("4095", 488, (1702, 1688), 372, -10, "phone", INKC, "GILIRAN MESIN RETORT"),
 ("4122", 488, (1688, 245), 380, -40, "phone", INKC, "TUTUP RAPAT"),
 ("f4125", 0, (180, 1262), 235, 6, "phone", INKC, "NAIK ATAS API"),
 ("4140", 240, (968, 1478), 330, 0, "circle", None, "SIAP. BUKA SEMULA"),
 ("4163", 300, (1088, 1598), 262, 0, "circle", None, "BALANG KELUAR"),
 ("4170", 240, (965, 1400), 900, 0, "print", WH, "RENDANG DALAM PEK"),
 ("4228", None, None, 0, 0, "print", RD, "4 PESERTA, 4 SIJIL"),
 ("CTA", None, None, 0, 0, "print", WH, None)]

def raw(i):
    n, x0 = N[i][0], N[i][1]
    if n == "CTA":
        fr = Image.new("RGBA", (W, H)); cta(fr, 9, ["GAMBAR SETERUSNYA:", "ANDA?"], y0=170)
        return fr.convert("RGB").resize((NW, NH), Image.LANCZOS), complex(810, 2215), 720, -3
    im = Image.open(photo_path(n)).convert("RGB")
    if n == "4228":
        cv = Image.new("RGB", (NW, NH), PAPER); p = im.crop((0, 560, 1950, 2600)); w = NW - 80; h = int(p.height*w/p.width)
        cv.paste(p.resize((w, h), Image.LANCZOS), (40, 470)); s = w/1950
        t = title("KELAS 23 DISEMBER 2026", 110, INK, maxw=1400); cv.paste(t, (int((NW - t.width)/2), 250), t)
        return cv, complex(40 + 612*s, 470 + (1622 - 560)*s), 268*s, 1
    if n == "f4125": s = NW/1080; q = im.resize((NW, NH), Image.LANCZOS)
    else: s = K; q = im.crop((x0, 0, x0 + 1462, 2600)).resize((NW, NH), Image.LANCZOS)
    c, h, an = N[i][2], N[i][3], N[i][4]
    if n == "4007": c, h, an = (960, 1300), 760, 0
    return q, complex((c[0] - x0)*s, c[1]*s), h*s, an

def shape(kind, g, grow=0.0):
    """outline points in inset node coords; g = border in px of the inset node."""
    if kind == "circle":
        r = NW*0.5*(1 + 1.15*grow); return [C0 + cmath.rect(r, k*math.pi/60) for k in range(120)]
    R = 170*(1 - grow) if kind == "phone" else 0
    x0, y0, x1, y1 = -g, -g, NW + g, NH + g
    if R < 2: return [complex(x0, y0), complex(x1, y0), complex(x1, y1), complex(x0, y1)]
    out = []
    for cx, cy, a0 in ((x1 - R, y0 + R, -90), (x1 - R, y1 - R, 0), (x0 + R, y1 - R, 90), (x0 + R, y0 + R, 180)):
        out += [complex(cx, cy) + cmath.rect(R, math.radians(a0 + d)) for d in range(0, 91, 15)]
    return out

def poly(size, pts, sc=1.0):
    m = Image.new("L", (size[0]*2, size[1]*2), 0)
    ImageDraw.Draw(m).polygon([(p.real*2*sc, p.imag*2*sc) for p in pts], fill=255); return m.resize(size, Image.BOX)

def warp(mips, a, b, size):
    """out px z -> source a*z+b"""
    l = min(len(mips) - 1, max(0, int(math.floor(math.log2(max(abs(a), 1e-6)) + 0.25)))); m = 2**l
    return mips[l].transform(size, Image.AFFINE, (a.real/m, -a.imag/m, b.real/m, a.imag/m, a.real/m, b.imag/m), Image.BICUBIC)

def mip(im):
    out = [im]
    while out[-1].width > 60: out.append(out[-1].resize((out[-1].width//2, out[-1].height//2), Image.BOX))
    return out

def comp(base, nxt, c, h, an, kind, col, a, b, size, grow):
    """draw next node on base; screen z -> node a*z+b"""
    A = cmath.rect(h/NH, math.radians(an)); B = c - A*C0
    ia, ib = a/A, (b - B)/A            # screen -> inset node
    inv = lambda z: (z - ib)/ia
    if col: base.paste(col, (0, 0), poly(size, [inv(p) for p in shape(kind, 95 if kind == "print" else 60, grow)]))
    lay = warp(nxt, ia, ib, size)
    m = poly(size, [inv(p) for p in shape(kind, 0, grow)])
    if kind == 'circle': m = ImageChops.darker(m, poly(size, [inv(p) for p in shape('print', 0)]))
    base.paste(lay, (0, 0), m); return base

_S = None
def setup():
    global _S
    if _S: return _S
    R = [raw(i) for i in range(len(N))]; ims = [r[0] for r in R]
    for _ in range(3):
        M = [mip(im) for im in ims]
        ims = [comp(R[i][0].copy(), M[(i + 1) % len(N)], R[i][1], R[i][2], R[i][3], N[i][5], N[i][6], 1+0j, 0j, (NW, NH), 0) for i in range(len(N))]
    _S = R, [mip(im) for im in ims]; return _S

def cam(t):
    n = len(N); i = min(int(t/SEG + 1e-6), n - 1); x = (t - i*SEG)
    if i < n - 1: v = x/SEG; return i, v - 0.62*math.sin(2*math.pi*v)/(2*math.pi), x
    if x < HOLD: return i, 0.012*x/HOLD, x
    v = (x - HOLD)/END; return i, 0.012 + 0.988*(ease_in_out(v)*0.82 + 0.18*v*v), x

def hook(fr, al=1.0):
    g = gradient(True, 760, 0.72); place(fr, g, 0, 0, alpha=al)
    im = stack([title("SEHARI KELAS RETORT", 118, WHITE, maxw=940, shadow=True), title("DALAM SATU ZOOM", 140, YEL2, maxw=940, shadow=True)], -6, "center")
    place(fr, im, W/2, 210, anchor="tc", alpha=al)

def frame(t):
    R, M = setup(); i, u, x = cam(t); j = (i + 1) % len(N); _, c, h, an = R[i]
    A = cmath.rect(h/NH, math.radians(an)); B = c - A*C0; f = B/(1 - A)
    au = cmath.exp(u*cmath.log(A)); a = au*1.5; b = f - au*f
    fr = warp(M[i], a, b, (W, H))
    fr = comp(fr, M[j], c, h, an, N[i][5], N[i][6], a, b, (W, H), clamp((u - 0.35)/0.6)).convert("RGBA")
    if i == 0 and x < 1.5: hook(fr, clamp((1.5 - x)/0.2))
    if i == len(N) - 1 and x > HOLD + END - 0.3: hook(fr, clamp((x - HOLD - END + 0.3)/0.27))
    cap = N[i][7]
    if cap and x < 1.45: caption(fr, cap, x, y=1480, size=66)
    if 0 < i < len(N) - 2: place(fr, logo(80), 1000, 150, anchor="tr")
    return fr

def make(): return lambda fr, t: fr.paste(frame(t), (0, 0))

def audio():
    m = Mix(TOTAL); m.add(cc0_bed("713517_2901280.mp3", TOTAL, 0.17, 0.0, fade=0.02), 0)
    for i in range(1, len(N)): m.add(whoosh(0.7), i*SEG - 0.95, 0.35); m.add(pop(), i*SEG, 0.35)
    m.add(ding(), 20.05, 0.35); m.add(whoosh(1.1), TOTAL - 1.2, 0.45)
    b = m.buf[:int(TOTAL*44100)]; return b/np.abs(b).max()*0.95

if __name__ == "__main__": run("zoom_photo_in_photo", TOTAL, make, audio)
