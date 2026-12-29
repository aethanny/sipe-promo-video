"""Tempo, first beat and loudness of tracks:  promo.py bpm music/*.mp3
Prints the best 3 tempo guesses as (BPM, first beat in s, score) and the level of every 4 s (find weak intros)."""
import glob, subprocess, sys, numpy as np
SR, HOP, N = 22050, 256, 1024

def onsets(x):
    m = (len(x) - N) // HOP; win = np.hanning(N)
    S = np.stack([np.log1p(30 * np.abs(np.fft.rfft(x[i * HOP:i * HOP + N] * win))) for i in range(m)])
    f = np.maximum(0, np.diff(S, axis=0)).sum(1)
    return f - np.convolve(f, np.ones(43) / 43, "same")

def tempos(f):
    fr = SR / HOP; t = np.arange(len(f)); best = []
    for b in np.arange(70, 170, 0.25):
        p = fr * 60 / b; z1 = (f * np.exp(-2j * np.pi * t / p)).sum(); z2 = (f * np.exp(-4j * np.pi * t / p)).sum()
        best.append((abs(z1) + .5 * abs(z2), float(b), float((np.angle(z1) / (-2 * np.pi) * p % p) / fr)))
    top = []
    for z, b, ph in sorted(best, reverse=True):
        if all(abs(b - q[0]) > 3 for q in top): top = top + [(b, round(ph, 3), int(z))]
        if len(top) == 3: break
    return top

if len(sys.argv) < 2: sys.exit(__doc__)
for f in [x for a in sys.argv[1:] for x in (sorted(glob.glob(a)) or [a])]:   # Windows does not expand *.mp3
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32); k = SR * 4
    lv = [round(float(20 * np.log10(np.sqrt((x[i:i + k] ** 2).mean()) + 1e-9))) for i in range(0, len(x) - k, k)]
    print(f"{f}  {len(x) / SR:.1f}s  {tempos(onsets(x))}  level/4s {lv}")
