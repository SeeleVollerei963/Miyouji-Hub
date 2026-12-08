# -*- coding: utf-8 -*-
"""把 gen_watch_assets 切到 pixel_v3 的 64x80 版本。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\tools\gen_watch_assets.py"
s = io.open(P, encoding="utf-8").read()

s = s.replace("CW, CH = 48, 60", "CW, CH = 64, 80")
s = s.replace(
    "    import watch_v2_visuals as v2\n    import elysia_sprite as es\n",
    "    import pixel_v3 as pv3\n",
)

old = '''            if skin == "elysia":
                # 爱莉希雅在新模块里按 48x60 画，这里放大到 96x120 统一采样
                im = es.elysia(expr, 0).resize((CW * 2, CH * 2), Image.NEAREST).convert("RGBA")
            else:
                im = v2.chibi_v2(skin, expr, scale=1).convert("RGBA")'''
new = '''            im = pv3.sprite(skin, expr, 0).convert("RGBA")'''
assert old in s
s = s.replace(old, new)

s = s.replace(
    "px[min(x * 2, im.width - 1), min(y * 2, im.height - 1)]",
    "px[min(x, im.width - 1), min(y, im.height - 1)]",
)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("gen -> pixel_v3 64x80")
