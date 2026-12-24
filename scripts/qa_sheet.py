"""Contact sheet of a rendered video at given seconds (5 per row, 324px wide).
python qa_sheet.py out/final/X.mp4 work/qa_X.jpg 0 0.5 3 8 12 ..."""
import sys, subprocess
from PIL import Image
v, out = sys.argv[1], sys.argv[2]; ts = [float(x) for x in sys.argv[3:]]
ims = []
for t in ts:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", v, "-frames:v", "1", "-vf", "scale=324:576", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    ims.append(Image.frombytes("RGB", (324, 576), raw))
cols = 5; rows = (len(ims) + cols - 1) // cols
S = Image.new("RGB", (cols * 324, rows * 576))
for i, im in enumerate(ims): S.paste(im, ((i % cols) * 324, (i // cols) * 576))
S.save(out); print(out)
