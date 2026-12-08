import glob
import os

import numpy as np
from PIL import Image, ImageDraw

BASE = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\docs\v2\pages"
OUT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\docs\v2\pages-contact.png"
W, H = 410, 502
NEED = W * H * 2
HEADER = b"[fbraw] 410 502"


def load(path):
    d = open(path, "rb").read()
    i = d.find(HEADER)
    if i >= 0:
        start = d.find(b"\n", i) + 1
        body = d[start:start + NEED]
    else:
        body = b""
    if len(body) < NEED:
        body = d[-NEED:]
    a = np.frombuffer(body, dtype="<u2").reshape(H, W)
    return np.stack([((a >> 11) & 0x1F) << 3, ((a >> 5) & 0x3F) << 2, (a & 0x1F) << 3], -1).astype(
        np.uint8
    )


order = ["0-face.bin", "1-resin.bin", "2-event.bin", "3-voice.bin", "4-skin.bin", "selftest.bin"]
files = [os.path.join(BASE, n) for n in order if os.path.exists(os.path.join(BASE, n))]
labels = [os.path.basename(f).replace(".bin", "") for f in files]

cols, scale = 3, 0.82
tw, th = int(W * scale), int(H * scale)
rows = (len(files) + cols - 1) // cols
sheet = Image.new("RGB", (cols * (tw + 12) + 12, rows * (th + 26) + 12), (10, 9, 16))
d = ImageDraw.Draw(sheet)

for idx, f in enumerate(files):
    arr = load(f)
    img = Image.fromarray(arr).resize((tw, th), Image.NEAREST)
    c, r = idx % cols, idx // cols
    x, y = 12 + c * (tw + 12), 12 + r * (th + 26)
    sheet.paste(img, (x, y))
    d.text((x + 2, y + th + 6), labels[idx], fill=(190, 190, 210))
    Image.fromarray(arr).save(os.path.join(BASE, labels[idx] + ".png"))

sheet.save(OUT)
print("saved", OUT, sheet.size)
