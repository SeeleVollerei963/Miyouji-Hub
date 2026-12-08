# -*- coding: utf-8 -*-
"""生成 SD 皮肤包 skin_pack.bin（与固件里内嵌的 skins_data.h 同源）。

格式（小端）：
  "SKN1" | u8 ver=1 | u8 skins | u8 exprs | u8 rsvd | u16 cw | u16 ch
  每个皮肤：char name[8] | u16 pal[16] | exprs × (cw*ch/2) 字节（4bpp，索引 0=透明）
"""
import io
import struct

import gen_watch_assets as ga

OUT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\assets\pixel\skin_pack.bin"


def rgb565(c):
    r, g, b = c[:3]
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)


frames = ga.build_skin_frames()
skins = ga.SKINS
exprs = ga.EXPRS
cw, ch = ga.CW, ga.CH

buf = bytearray()
buf += b"SKN1"
buf += struct.pack("<BBBBHH", 1, len(skins), len(exprs), 0, cw, ch)

for s in skins:
    name = s.encode("utf-8")[:7].ljust(8, b"\0")
    buf += name
    pal = frames[s + "_pal"][:16]
    while len(pal) < 16:
        pal.append((0, 0, 0))
    for c in pal:
        buf += struct.pack("<H", rgb565(c))
    for data in frames[s]:
        assert len(data) == cw * ch // 2, len(data)
        buf += data

io.open(OUT, "wb").write(buf)
print("->", OUT, len(buf), "bytes,", len(skins), "skins x", len(exprs), "exprs")
