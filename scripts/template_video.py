"""STARTER. Copy to videos/<name>.py in the project folder, then edit.
Stills:  PREVIEW=0,1,4,8 bash <skill>/scripts/run.sh videos/<name>.py     Full: the same without PREVIEW."""
from kit import *

NAME = "demo"                       # render name
MP3 = "841299_18297633.mp3"         # in <project>/music or <skill>/music. New track for every video.
BPM, FIRST = 123, 0.444             # from bpm.py
B = 60 / BPM                        # one beat: every length below is counted in beats

# clip (or P:photo), in-point in s, beats, look options (z0 z1 dx dy speed focus), caption. Caption = what the shot shows.
SHOTS = [("4155", 3.4, 4, {}, None),
         ("4048", 5.0, 4, {}, "SEAL PEK"),
         ("4112", 2.3, 4, {}, "SUSUN DALAM RETORT"),
         ("P:4170", 0, 4, {}, "RENDANG DALAM PEK")]
HOOK = ("HOOK DI SINI", "BARIS KEDUA")   # replace both: a new idea for every video
CTA_BEATS = 10
ST = np.cumsum([0] + [s[2] for s in SHOTS]) * B
END = float(ST[-1]); TOTAL = round((END + CTA_BEATS * B) * FPS) / FPS


def make():
    feed = Feed([(c, i, b * B, {"z0": 1.02, "z1": 1.08, **k}) for c, i, b, k, _ in SHOTS])
    def draw(fr, t):
        e = t + 1e-6
        if e >= END: return cta(fr, t - END, ["AYAT PENUTUP", "DI SINI"])
        fr.paste(full(feed.get(t)), (0, 0))
        n = max(j for j in range(len(SHOTS)) if e >= ST[j]); a = t - ST[n]
        if n == 0:                  # the hook is readable on frame 0: it settles, it never fades in
            shade(fr, 0.6, 0)
            hd = stack([title(HOOK[0], 170, YEL2, maxw=930, shadow=True), title(HOOK[1], 100, WHITE, maxw=930, shadow=True)], -8, "center")
            place(fr, hd, W / 2, 260 + hd.height / 2, anchor="c", scale=1 + 0.05 * (1 - ease_out(t / 0.3)))
        place(fr, logo(80), 1010, 150, anchor="tr")
        if SHOTS[n][4]: caption(fr, SHOTS[n][4], a, size=72)
    return draw


def audio():
    m = Mix(TOTAL); m.add(cc0_bed(MP3, TOTAL, 0.17, FIRST, fade=1.2), 0)
    for s in ST[1:-1]: m.add(whoosh(0.3), s - 0.15, 0.4)
    m.add(pop(), END + 0.3, 0.6); return m.out(TOTAL)


if __name__ == "__main__": run(NAME, TOTAL, make, audio)
