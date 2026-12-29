"""Neat certificate / document blur (shape-fitted, NOT rectangles). Run from the PROJECT folder.
work/certboxes.json: {"IMG_3265": [[x0,y0,x1,y1], ...], ...}  rough boxes (in work/photo pixel coords) around
each certificate. Use grid.py to read coordinates. Inside each box the light paper is found, cleaned into one
smooth shape, and only that shape gets a frosted blur. Output: work/photo_safe/<name>.jpg (engine2.photo_path
prefers these). Check the result on a contact sheet; widen a box or lower the colour thresholds if paper is missed.
Paper colour test (default = cream paper): r>150, g>135, b>90, r-b>25, r>=g. For white paper use --white."""
import json, os, sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
WHITE = "--white" in sys.argv
boxes = json.load(open("work/certboxes.json", encoding="utf-8")); os.makedirs("work/photo_safe", exist_ok=True)
for name, bl in boxes.items():
    im = Image.open(f"work/photo/{name}.jpg").convert("RGB"); A = np.asarray(im).astype(int)
    full = np.zeros(A.shape[:2], bool)
    for (x0, y0, x1, y1) in bl:
        p = 45; x0, y0, x1, y1 = max(0, x0 - p), max(0, y0 - p), min(im.width, x1 + p), min(im.height, y1 + p)
        a = A[y0:y1, x0:x1]; r, g, b = a[..., 0], a[..., 1], a[..., 2]
        paper = ((r > 185) & (g > 185) & (b > 185)) if WHITE else ((r > 150) & (g > 135) & (b > 90) & (r - b > 25) & (r >= g))
        paper = ndimage.binary_opening(paper, iterations=2)
        lab, k = ndimage.label(paper)
        if k == 0: print("no paper found in box", name, (x0, y0, x1, y1)); continue
        sizes = ndimage.sum(paper, lab, range(1, k + 1)); big = lab == (1 + int(np.argmax(sizes)))
        big = ndimage.binary_fill_holes(ndimage.binary_closing(big, iterations=8))
        big = ndimage.binary_opening(big, structure=np.ones((25, 25)))
        full[y0:y1, x0:x1] |= ndimage.binary_dilation(big, iterations=3)
    m = Image.fromarray((full * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
    Image.composite(im.filter(ImageFilter.GaussianBlur(max(14, im.height // 115))), im, m).save(f"work/photo_safe/{name}.jpg", quality=92)
    print(name, "blurred px:", int(full.sum()))
