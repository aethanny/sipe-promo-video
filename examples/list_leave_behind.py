"""'Benda nak tinggal di 2026': a numbered list types itself over calm clips, each line gets crossed out, then the one thing to keep.
Made 23 Dec 2026. Shows the code pattern: the clips and the music (Freesound 573973, CC0) are not in the skill. Do not reuse the idea or the track."""
from kit import *
B = 60/124; OFF = 0.439 % B
# calm clip behind each line: clip, in-point, beats, look
S = [("4188", 0.1, 6, {}), ("4060", 0.4, 6, dict(z0=1.16, z1=1.22, dx=1)), ("4048", 4.0, 6, {}), ("4130", 1.0, 6, {}), ("4098", 0.6, 6, {}), ("4112", 2.3, 6, {}), ("4190", 2.4, 8, {}), ("4166", 1.5, 0, {})]
ITEMS = ["LAUK CEPAT BASI", "PEK KEMBUNG & BOCOR", "AGAK-AGAK SUHU & MASA", "CUBA-CUBA SENDIRI", "NANTI-NANTI BELAJAR"]
NB = [s[2] for s in S if s[2]]; ST = np.cumsum([0] + NB)*B; CT = ST[-1]; TOTAL = round((CT + 10*B)*FPS)/FPS

@functools.lru_cache(None)
def item(k, n):
    t = ITEMS[k]; num = title(f"{k+1}.", 76, YEL2, shadow=True); f = font("horse", 76); size = 76
    while f.getlength(t) > 800: size -= 2; f = font("horse", size)
    im = Image.new("RGBA", (960, 150), (0, 0, 0, 0)); im.alpha_composite(num, (0, 10))
    if n: x = text_img(t[:n], "horse", size, WHITE, shadow=True); im.alpha_composite(x, (100, 10 + (num.height - text_img(t, "horse", size, WHITE, shadow=True).height)//2))
    return im, f.getlength(t), num.height

def make():
    F = Feed([(c, i, b*B + 0.02, {"z0": 1.02, "z1": 1.09, **k}) for c, i, b, k in S if b])
    dark = Image.new("RGBA", (W, H), (8, 8, 10, 64))
    def draw(fr, t):
        if t >= CT - 1e-6:
            return cta(fr, t - CT, ["APA YANG ANDA NAK", "TINGGAL? KOMEN!"], y0=360)
        fr.paste(full(F.get(t)), (0, 0)); si = max(j for j in range(len(NB)) if t >= ST[j] - 1e-6); a = t - ST[si]
        fr.alpha_composite(dark); shade(fr, 0.6, 0.35); place(fr, logo(80), 1010, 150, anchor="tr")
        if si < 6:
            z = 1 + 0.05*(1 - ease_out(t/0.35))
            y = 330 if si == 0 else 330
            hd = stack([title("BENDA NAK TINGGAL", 128, WHITE, maxw=930, shadow=True), title("DI 2026", 190, YEL2, maxw=930, shadow=True), title("VERSI PENIAGA MAKANAN", 62, WHITE, maxw=930, shadow=True)], -14, "center")
            place(fr, hd, W/2, 250 + hd.height/2, anchor="c", scale=z)
            for k in range(si):
                aa = t - ST[k + 1]; n = min(len(ITEMS[k]), int(aa/0.045) + 1); im, wd, nh = item(k, n); y = 800 + k*140
                place(fr, im, 70, y)
                s = clamp((aa - 3.6*B)/0.3)
                if s > 0:
                    d = ImageDraw.Draw(fr); yy = y + 10 + nh*0.6; d.line([(70 + 122, yy), (70 + 122 + (wd + 16)*ease_out(s), yy - 6)], fill=YEL2 + (255,), width=7)
        else:
            im = stack([title("YANG NAK DIBAWA", 110, WHITE, maxw=930, shadow=True), title("KE 2027:", 110, WHITE, maxw=930, shadow=True)], -10, "center"); place(fr, im, W/2, 300, anchor="tc")
            if a > 2*B:
                b = pill("ILMU RETORT", size=170, maxw=860); place(fr, b, W/2, 740, anchor="c", scale=0.85 + 0.15*back_out((a - 2*B)/0.25))
            if a > 4*B: caption(fr, "BELAJAR DALAM SEHARI, DENGAN PAK AJI", a - 4*B, y=930, size=56, bg=INK, fg=WHITE, maxw=880)
    return draw

def audio():
    m = Mix(TOTAL); m.add(cc0_bed("573973_10962806.mp3", TOTAL, 0.17, OFF, fade=1.2), 0)
    for k in range(5):
        for j in range(0, len(ITEMS[k]), 2): m.add(tick(), ST[k + 1] + j*0.045, 0.45)
        m.add(whoosh(0.3), ST[k + 1] + 3.6*B, 0.4)
    m.add(hit(), ST[6] + 2*B, 0.5); m.add(pop(), CT + 0.3, 0.6); return m.out(TOTAL)
if __name__ == "__main__": run("list_leave_behind", TOTAL, make, audio)
