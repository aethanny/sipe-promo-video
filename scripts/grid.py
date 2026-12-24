"""Draw a labelled coordinate grid on a photo so you can read box coordinates from ONE look.
python grid.py work/photo/IMG_3265.jpg work/grid_3265.jpg [step=100]"""
import sys
from PIL import Image, ImageDraw
im = Image.open(sys.argv[1]).convert("RGB"); step = int(sys.argv[3]) if len(sys.argv) > 3 else 100
d = ImageDraw.Draw(im)
for x in range(0, im.width, step): d.line((x, 0, x, im.height), fill=(255, 0, 0), width=1); d.text((x + 2, 2), str(x), fill=(255, 255, 0))
for y in range(0, im.height, step): d.line((0, y, im.width, y), fill=(0, 200, 255), width=1); d.text((2, y + 2), str(y), fill=(255, 255, 0))
im.save(sys.argv[2], quality=85); print(sys.argv[2], im.size)
