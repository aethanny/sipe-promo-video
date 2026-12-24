"""Finished dish first, then UNDUR (rewind) and the real process with a clock taken from the capture times.
Made 23 Dec 2026. Shows the code pattern: the clips and the music (Freesound 512340, CC0) are not in the skill. Do not reuse the idea or the track."""
from kit import *
B = 60/125; OFF = 0.468 % B + 8  # start after the loud intro
# time label, caption, [(source, in, beats, look)...]
def P(n, b, **k): return ("P:" + n, 0, b, k)
def V(n, i, b, **k): return (n, i, b, k)
HOOK = [V("4190", 2.0, 3), V("4166", 3.2, 3)]
REW = [V("4155", 4.6, .5), V("4125", 3, .5), V("4123", 2, .5), V("4112", 3, .5), V("4048", 5, .5), P("4007", .5)]
STEPS = [("12:21", "TENGAH HARI", "LAUK MASIH DALAM BEKAS", [P("4007", 2, z0=1.1, z1=1.2), P("4012", 1, focus=(.6, .4)), P("4013", 1)]),
 ("12:36", "TENGAH HARI", "CEDOK & TIMBANG", [V("4038", 1.2, 4)]),
 ("12:37", "TENGAH HARI", "SEAL PEK", [V("4048", 5.0, 4)]),
 ("12:40", "TENGAH HARI", "ISI BALANG", [P("4055", 4, z0=1.0, z1=1.12, focus=(.45, .7))]),
 ("2:38", "PETANG", "SUSUN DALAM RETORT", [V("4112", 2.3, 5)]),
 ("2:40", "PETANG", "TUTUP RAPAT", [V("4123", 1.5, 4)]),
 ("2:42", "PETANG", "NAIK ATAS API", [V("4125", 2.4, 4)]),
 ("4:00", "PETANG", "BUKA SEMULA", [V("4146", 0.4, 4)]),
 ("4:02", "PETANG", "PEK DI ATAS, BALANG DI BAWAH", [V("4155", 3.4, 4)]),
 ("4:02", "PETANG", "BALANG KELUAR", [V("4166", 2.0, 4)])]
NAMES = [("4168", "PRODUK 1"), ("4169", "PRODUK 2"), ("4170", "PRODUK 3"), ("4171", "PRODUK 4"), ("4172", "PRODUK 5"), ("4173", "PRODUK 6"), ("4174", "PRODUK 7"), ("4175", "PRODUK 8")]
T1 = 6*B; T2 = T1 + 3*B; ST = []; t_ = T2
for s in STEPS: ST.append(t_); t_ += sum(x[2] for x in s[3])*B
T3 = t_; T4 = T3 + 8*B; T5 = T4 + 4*B; TOTAL = round((T5 + 10*B)*FPS)/FPS

def clock(fr, hm, part, a):
    h = title(hm, 150, INK); p = title(part, 50, INK); b = box(stack([h, p], -4, "center"), YEL + (255,), 40, 20, 30)
    place(fr, b, 70, 230, scale=1, alpha=1)

def make():
    sp = HOOK + REW + [x for s in STEPS for x in s[3]] + [P(n, 1, z0=1.0, z1=1.03) for n, _ in NAMES] + [V("4190", 3.6, 4)]
    F = Feed([(s, i, b*B, {"z0": 1.02, "z1": 1.08, **k}) for s, i, b, k in sp])
    def draw(fr, t):
        e = t + 1e-6
        if e >= T5: return cta(fr, t - T5, ["RESIPI KE-9:", "ANDA PUNYA?"], sub="Bawa produk sendiri untuk diuji dalam kelas", y0=360)
        im = full(F.get(t))
        cut = max([s for s in F.st if e >= s]); a = t - cut
        if a < 0.14 and t > 0.2:
            z = 1 + 0.08*(1 - ease_out(a/0.14)); cw, ch = W/z, H/z; im = im.resize((W, H), Image.BILINEAR, box=((W-cw)/2, (H-ch)/2, (W+cw)/2, (H+ch)/2))
        fr.paste(im, (0, 0)); shade(fr, *((0.5, 0) if e < T1 else (0, 0))); place(fr, logo(80), 1010, 150, anchor="tr")
        if e < T1:
            hd = stack([title("INI HASIL DIA.", 170, YEL2, maxw=930, shadow=True), title("8 RESIPI, PEK & BALANG", 92, WHITE, maxw=930, shadow=True)], -8, "center")
            place(fr, hd, W/2, 260 + hd.height/2, anchor="c", scale=1 + 0.05*(1 - ease_out(t/0.3)))
            if e > 3*B: caption(fr, "MACAM MANA MULA?", t - 3*B, size=72)
        elif e < T2:
            u = (t - T1)/(T2 - T1); m = int(round(16*60 + 8 - u*(16*60 + 8 - 741))); h, mm = divmod(m, 60)
            clock(fr, f"{(h-1)%12+1}:{mm:02d}", "PETANG" if h >= 13 else "TENGAH HARI", 1); place(fr, pill("UNDUR", size=96), 610, 1400, anchor="c")
            d = ImageDraw.Draw(fr)
            for q in (0, 1): x = 240 + q*62; d.polygon([(x + 56, 1355), (x + 56, 1445), (x, 1400)], fill=YEL2 + (255,))
        elif e < T3:
            i = max(j for j, s in enumerate(ST) if e >= s); hm, part, cap, _ = STEPS[i]
            if i == 0: hm = "12:21" if e < T2 + 2*B else "12:22" if e < T2 + 3*B else "12:23"  # real time of each photo
            clock(fr, hm, part, t - ST[i]); caption(fr, cap, t - ST[i], size=72)
        elif e < T4:
            k = min(7, int((e - T3)/B)); caption(fr, f"{k+1}/8", 1, y=1265, size=72, bg=INK, fg=YEL2); caption(fr, NAMES[k][1], t - T3 - k*B, size=72, maxw=880)
        else:
            clock(fr, "4:08", "PETANG", 1); caption(fr, "SEMUA SIAP DALAM SEHARI", t - T4, size=70, maxw=900)
    return draw

def audio():
    m = Mix(TOTAL); m.add(cc0_bed("512340_5332360.mp3", TOTAL, 0.17, OFF, fade=1.2), 0)
    m.add(whoosh(3*B)[::-1], T1, 0.8)
    for k in range(6): m.add(tick(), T1 + k*B/2, 0.7)
    for s in ST: m.add(shutter(), s, 0.55)
    for k in range(8): m.add(pop(), T3 + k*B, 0.5)
    m.add(ding(), T4, 0.5); m.add(pop(), T5 + 0.3, 0.6); return m.out(TOTAL)
if __name__ == "__main__": run("result_first_rewind", TOTAL, make, audio)
