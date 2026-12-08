# -*- coding: utf-8 -*-
"""按页面抓取整帧：p 翻页 / h 回表盘 / s 自检，然后 G 导出，帧头-结束标记同步。"""
import os
import sys
import time

import numpy as np
import serial
from PIL import Image

W, H = 410, 502
NEED = W * H * 2
HEADER = b"[fbraw] 410 502"
END = b"[fbraw] end"
OUT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\docs\v2\pages"
os.makedirs(OUT, exist_ok=True)


def grab(sp, tag, cmd, wait=0.7):
    sp.reset_input_buffer()
    if cmd:
        sp.write(cmd.encode() + b"\n")
        time.sleep(wait)
    sp.write(b"G\n")
    buf = bytearray()
    t0 = time.time()
    while time.time() - t0 < 30:
        chunk = sp.read(65536)
        if chunk:
            buf += chunk
            k = buf.rfind(END)
            if k > 0 and k - buf.find(HEADER) >= NEED:
                break
    raw = bytes(buf)
    i = raw.find(HEADER)
    k = raw.rfind(END)
    if i < 0 or k < 0:
        print(tag, "FAIL", len(raw))
        return False
    body = raw[i + len(HEADER):k].lstrip(b"\r\n")
    if len(body) < NEED:
        print(tag, "SHORT", len(body))
        return False
    a = np.frombuffer(body[:NEED], dtype="<u2").reshape(H, W)
    img = np.stack(
        [((a >> 11) & 0x1F) << 3, ((a >> 5) & 0x3F) << 2, (a & 0x1F) << 3], -1
    ).astype(np.uint8)
    Image.fromarray(img).save(os.path.join(OUT, tag + ".png"))
    open(os.path.join(OUT, tag + ".bin"), "wb").write(raw)
    print(tag, "ok", len(body), round(time.time() - t0, 1), "s")
    return True


port = sys.argv[1] if len(sys.argv) > 1 else "COM3"
sp = serial.Serial(port, 921600, timeout=0.2)
time.sleep(1.0)
sp.reset_input_buffer()
sp.write(b"h\n")          # 回表盘，关浮层
time.sleep(1.0)

grab(sp, "0-face", "p 0")
grab(sp, "1-resin", "p 1")
grab(sp, "2-event", "p 2")
grab(sp, "3-voice", "p 3")
grab(sp, "4-skin", "p 4")
grab(sp, "selftest", "s")
grab(sp, "6-settings", "o")
sp.write(b"o\n")
time.sleep(0.6)
sp.write(b"h\n")
sp.close()
print("done")
