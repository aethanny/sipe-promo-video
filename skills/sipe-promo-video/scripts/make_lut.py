"""HLG BT.2020 -> graded SDR BT.709 table. usage: make_lut.py out.cube [exposure stops]
The approved look (darker, muted whites, cool shadows, strong yellow), fitted to a reference photo the user chose; numbers in assets/look.json."""
import numpy as np, sys, json, os
from scipy.interpolate import PchipInterpolator
p = np.array(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "look.json"))))
ev = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
a, bb, c = .17883277, .28466892, .55991073
lin = lambda s: np.where(s <= .5, s**2/3, (np.exp((s-c)/a)+bb)/12)
def hlg(x): x = np.clip(x, 0, None); return np.where(x <= 1/12, np.sqrt(3*x), a*np.log(np.maximum(12*x-bb, 1e-6))+c)
M = np.array([[1.6605,-.5876,-.0728],[-.1246,1.1329,-.0083],[-.0182,-.1006,1.1187]])   # BT.2020 -> BT.709
K = np.array([0, .06, .13, .22, .32, .44, .56, .68, .8, .92, 1.12])
curve = lambda kn, x: PchipInterpolator(K, np.cumsum(np.concatenate([[0], np.exp(kn)])))(np.clip(x, 0, 1.12))
A = np.array([[1-p[0]-p[1], p[0], p[1]], [p[2], 1-p[2]-p[3], p[3]], [p[4], p[5], 1-p[4]-p[5]]]) * np.exp(p[6:9])[:, None]
n = 49; g = np.linspace(0, 1, n); b_, g_, r_ = np.meshgrid(g, g, g, indexing="ij"); s = np.stack([r_, g_, b_], -1).reshape(-1, 3)
y = hlg(lin(s) * 2**ev @ M.T @ A.T)
o = np.clip(np.stack([curve(p[9:19] + p[19+10*i:29+10*i], y[:, i]) for i in range(3)], -1), 0, 1)
open(sys.argv[1], "w", newline="\n").write(f"LUT_3D_SIZE {n}\n" + "\n".join("%.5f %.5f %.5f" % tuple(v) for v in o) + "\n")
