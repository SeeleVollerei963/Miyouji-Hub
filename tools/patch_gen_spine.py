# -*- coding: utf-8 -*-
"""把像素小人改成"Spine 模型封面直出"的 96x120 版本。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\tools\gen_watch_assets.py"
s = io.open(P, encoding="utf-8").read()

s = s.replace("CW, CH = 64, 80", "CW, CH = 96, 120")

old = '''def build_skin_frames():
    """生成 5 套皮肤 × 7 表情的 4bpp 索引帧与调色板（SD 皮肤包与内嵌头文件共用）。"""
    import pixel_v4 as pv3

    frames = {}
    for skin in SKINS:
        imgs = []
        for expr in EXPRS:
            im = pv3.sprite(skin, expr, 0).convert("RGBA")
            imgs.append(im)'''
new = '''# Spine 模型封面 → 像素小人：每套皮肤对应一张 96x120 PNG
SPINE_MAP = {
    "yusheng": "seele_01",
    "bishi": "seele_02",
    "sizhi": "seele_03",
    "sisheng": "seele_04",
    "elysia": "elysia_02",
}
SPINE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "pixel", "spine96")


def build_skin_frames():
    """生成 5 套皮肤 × 7 表情的 4bpp 索引帧与调色板（SD 皮肤包与内嵌头文件共用）。"""
    from PIL import Image

    frames = {}
    for skin in SKINS:
        base = Image.open(os.path.join(SPINE_DIR, SPINE_MAP[skin] + ".png")).convert("RGBA")
        imgs = []
        for expr in EXPRS:
            # 表情暂用同一张底图（后续可在底图上叠加脸部件）
            imgs.append(base.copy())'''
assert old in s
s = s.replace(old, new)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("gen -> spine96")
