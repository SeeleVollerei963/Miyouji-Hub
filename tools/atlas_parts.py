# -*- coding: utf-8 -*-
"""从 .atlas + 贴图里裁出表情部件（眼睛/嘴巴/眉毛…），输出到 assets/spine/parts/<skel>/。"""

import os
import re

from PIL import Image

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
SPINE = os.path.join(ROOT, "assets", "spine")
OUT = os.path.join(SPINE, "parts")

KEYS = ("眼睛", "嘴巴", "眉毛", "眼线", "笑", "哭", "怒", "闭")


def parse_atlas(path):
    entries = {}
    name = None
    cur = {}
    for raw in open(path, encoding="utf-8"):
        line = raw.rstrip("\n")
        if not line.strip():
            continue
        if not line.startswith((" ", "\t")) and not line.startswith(("size:", "format:", "filter:", "repeat:", "pma:", "scale:", "bounds:", "offsets:", "rotate:", "index:")):
            name = line.strip()
            cur = {}
            entries[name] = cur
            continue
        if ":" in line:
            k, v = line.split(":", 1)
            cur[k.strip()] = v.strip()
    return entries


def crop_region(img, e):
    b = [int(x) for x in e["bounds"].split(",")]
    x, y, w, h = b
    rot = e.get("rotate", "false") in ("true", "90", "180", "270")
    if rot:
        # 旋转区域在贴图里是转置存放的，这里简单按方框裁出来
        piece = img.crop((x, y, x + w, y + h))
        return piece.rotate(-90, expand=True)
    return img.crop((x, y, x + w, y + h))


def run():
    os.makedirs(OUT, exist_ok=True)
    for skel in sorted(os.listdir(SPINE)):
        d = os.path.join(SPINE, skel)
        if not os.path.isdir(d) or skel in ("parts",):
            continue
        atlas = [f for f in os.listdir(d) if f.endswith(".atlas")]
        if not atlas:
            continue
        path = os.path.join(d, atlas[0])
        entries = parse_atlas(path)
        pngs = [f for f in os.listdir(d) if f.endswith(".png") and f != "封面.png"]
        if not pngs:
            continue
        img = Image.open(os.path.join(d, pngs[0])).convert("RGBA")
        od = os.path.join(OUT, skel)
        os.makedirs(od, exist_ok=True)
        hits = 0
        for nm, e in entries.items():
            if "bounds" not in e:
                continue
            if not any(k in nm for k in KEYS):
                continue
            piece = crop_region(img, e)
            safe = re.sub(r"[^\w\u4e00-\u9fa5]+", "_", nm)
            piece.save(os.path.join(od, "%s.png" % safe))
            hits += 1
        print("%-12s parts=%d" % (skel, hits))


if __name__ == "__main__":
    run()
