# -*- coding: utf-8 -*-
"""把背景 JPEG 帧编成 C 数组（放 flash），给 bgplay 用 —— 绕开 LittleFS 的兼容问题。

输出 seele-agest/watch/src/bg_frames.h：
  const uint8_t *const BG_FRAMES[] / BG_FRAME_SIZE[] / BG_FRAME_COUNT
"""
import io
import os

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
SRC = os.path.join(ROOT, "watch", "data", "bg")
OUT = os.path.join(ROOT, "watch", "src", "bg_frames.h")
N = 10

allf = sorted(f for f in os.listdir(SRC) if f.lower().endswith(".jpg"))
step = max(1, len(allf) // N)
files = [allf[i * step] for i in range(N) if i * step < len(allf)]
print("frames:", len(files), "bytes:", sum(os.path.getsize(os.path.join(SRC, f)) for f in files))

lines = []
a = lines.append
a("// 自动生成：python tools/gen_bg_frames.py —— 勿手改")
a("// %d 帧背景 JPEG（410x502，tree30），运行时用 JPEGDEC 解到 PSRAM" % len(files))
a("#pragma once")
a("#include <stdint.h>")
a("")
for i, f in enumerate(files, 1):
    data = open(os.path.join(SRC, f), "rb").read()
    a("static const uint8_t BG_JPG_%02d[%d] = {" % (i, len(data)))
    row = []
    for j, b in enumerate(data):
        row.append("0x%02X" % b)
        if len(row) == 24:
            a(",".join(row) + ",")
            row = []
    if row:
        a(",".join(row) + ",")
    a("};")
    a("")

a("static const uint8_t *const BG_FRAMES[] = {%s};" % ", ".join("BG_JPG_%02d" % i for i in range(1, len(files) + 1)))
a("static const uint32_t BG_FRAME_SIZE[] = {%s};" % ", ".join("%d" % os.path.getsize(os.path.join(SRC, f)) for f in files))
a("#define BG_FRAME_COUNT %d" % len(files))

io.open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
print("->", OUT, os.path.getsize(OUT) // 1024, "KB")
