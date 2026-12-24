"""Class recap: one big true number per flat colour card, with the footage in a window.
Made 23 Dec 2026. Shows the code pattern: the clips and the music (Freesound 686610, CC0) are not in the skill. Do not reuse the idea or the track."""
from kit import *
B = 60/115; OFF = 24.0 + ((0.485 - 24.0) % B)
RED2 = (206, 62, 40); GRN = (24, 112, 74)
NAMES = ["PRODUK 1", "PRODUK 2", "PRODUK 3", "PRODUK 4", "PRODUK 5", "PRODUK 6", "PRODUK 7", "PRODUK 8"]
CARDS = [5, 5, 9, 6, 5, 6]; ST = np.cumsum([0] + CARDS)*B; TOTAL = round((ST[-1] + 10*B)*FPS)/FPS

@functools.lru_cache(None)
def big(t, s, c): return title(t, s, c, maxw=1000)

@functools.lru_cache(None)
def pic(n, bx, w, h, r=36):
    im = Image.open(photo_path(n)).convert("RGB"); im = im.crop(bx) if bx else im
    s = max(w/im.width, h/im.height); im = im.resize((int(im.width*s) + 1, int(im.height*s) + 1), Image.LANCZOS)
    x, y = (im.width - w)//2, (im.height - h)//2; return rounded(im.crop((x, y, x + w, y + h)), r)

def bars(fr, cols, a):
    """moving stripes at the bottom edge: gives each number card motion on the beat"""
    d = ImageDraw.Draw(fr); n = 12; w = W/n
    for i in range(n):
        h = 70 + 70*abs(np.sin(a*np.pi/B/2 + i*0.7)); d.rectangle((i*w, H - h, (i + 1)*w - 10, H), fill=cols[i % len(cols)] + (255,))

def make():
    f1 = Feed([("4129", 0.3, CARDS[1]*B, dict(speed=2.7))], 920, 860, ST[1]); f3 = Feed([("4190", 2.4, 3*B, {}), ("4166", 2.6, 3*B, {})], 920, 860, ST[3])
    def draw(fr, t):
        i = max(j for j in range(len(ST)) if t >= ST[j] - 1e-6); a = t - ST[i]; s = back_out(a/0.28, 1.3) if a < 0.28 and i else 1; up = 60*(1 - ease_out(a/0.3)) if i else 0
        if i == 6: return cta(fr, a, ["REKAP SETERUSNYA:", "ANDA PULA?"], y0=360)
        bg = [YEL, INK, RED2, GRN, PAPER, YEL][i]; fr.paste(bg + (255,), (0, 0, W, H))
        bars(fr, [(INK, RED2), (YEL, RED2), (YEL, INK), (YEL, PAPER), (RED2, GRN), (INK, GRN)][i], t)
        if i == 0:
            hd = stack([big("REKAP KELAS", 190, INK), big("23 DISEMBER", 184, INK), big("DALAM NOMBOR", 120, RED2)], 0, "center")
            place(fr, hd, W/2, 210 + hd.height/2, anchor="c", scale=1 + 0.04*(1 - ease_out(t/0.35)))
            for k, (n, r, x) in enumerate((("4172", -8, 275), ("4168", 4, 540), ("4173", 9, 805))):
                p = pic(n, (150, 450, 1800, 2350), 400, 560, 24); place(fr, p, x, 1190 + 14*np.sin(t*4 + k), anchor="c", rot=-r)
            place(fr, text_img("Meru, Klang  ·  Kursus Retort Bersemuka", "Bold", 42, INK), W/2, 1590, anchor="tc")
        elif i == 1:
            place(fr, big("4", 520, YEL2), W/2, 400, anchor="c", scale=s); place(fr, big("PESERTA", 170, WHITE), W/2, 640, anchor="tc")
            place(fr, rounded(full(f1.get(t)), 44), 80, 830 + up)
        elif i == 2:
            place(fr, big("8", 380, YEL2), 90, 170, scale=1); place(fr, stack([big("RESIPI", 170, WHITE), title("DALAM SEHARI", 100, WHITE, maxw=640)], 0), 370, 260)
            for k, n in enumerate(NAMES):
                if a >= (k*0.75 + 0.5)*B:
                    q = ease_out((a - (k*0.75 + 0.5)*B)/0.2); y = 600 + k*122
                    th = pic(str(4168 + k), (450, 750, 1450, 1950), 104, 104, 18); place(fr, th, 90 - 60*(1 - q), y, alpha=q)
                    tx = title(n, 72, WHITE, maxw=770); place(fr, tx, 225 - 60*(1 - q), y + 52 - tx.height/2, alpha=q)
        elif i == 3:
            k = 0 if a < 3*B - 1e-6 else 1; aa = a - k*3*B; s = back_out(aa/0.28, 1.3) if aa < 0.28 else 1
            place(fr, big("30+" if k == 0 else "8", 460, YEL2), W/2, 400, anchor="c", scale=s); place(fr, big("PEK" if k == 0 else "BALANG", 170, WHITE), W/2, 610, anchor="tc")
            place(fr, rounded(full(f3.get(t)), 44), 80, 830)
        elif i == 4:
            place(fr, big("SATU HARI", 190, INK), W/2, 210, anchor="tc"); d = ImageDraw.Draw(fr)
            for k, (h, p, l, n, bx) in enumerate((("10:37", "PAGI", "KLIP PERTAMA", "f3961", (0, 700, 1080, 1540)), ("4:13", "PETANG", "GAMBAR TERAKHIR", "4228", (0, 1000, 1950, 2500)))):
                if a >= k*2*B:
                    y = 470 + k*570; place(fr, pic(n, bx, 540, 420, 36), 60, y); tx = stack([big(h, 200, RED2), big(p, 90, INK), text_img(l.capitalize(), "Bold", 42, INK)], 14)
                    place(fr, tx, 630, y + 210 - tx.height/2)
        elif i == 5:
            place(fr, big("4 SIJIL", 300, INK), W/2, 320, anchor="c", scale=s); place(fr, big("SEMUA BALIK DENGAN SIJIL", 84, INK), W/2, 500, anchor="tc")
            place(fr, pic("4228", (0, 850, 1950, 2600), 960, 862, 44), W/2, 720 + up, anchor="tc")
        place(fr, logo(80), 1010, 60, anchor="tr")
    return draw

def audio():
    m = Mix(TOTAL); m.add(cc0_bed("686610_13228046.mp3", TOTAL, 0.17, OFF, fade=1.2), 0)
    for s in ST[1:]: m.add(whoosh(0.3), s - 0.18, 0.5); m.add(hit(), s, 0.3)
    for k in range(8): m.add(pop(), ST[2] + (k*0.75 + 0.5)*B, 0.45)
    m.add(hit(), ST[3] + 3*B, 0.3); m.add(pop(), ST[4] + 2*B, 0.5); m.add(pop(), ST[-1] + 0.3, 0.6); return m.out(TOTAL)
if __name__ == "__main__": run("recap_in_numbers", TOTAL, make, audio)
