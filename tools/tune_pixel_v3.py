# -*- coding: utf-8 -*-
"""按预览再修一轮像素小人几何（脸露出、嘴更小、身体加长、环更小）。"""

import io
import re

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\tools\pixel_v2.py"
s = io.open(P, encoding="utf-8").read()

# 1) 后发收窄
s = s.replace("d.ellipse((13, 7 + cy, 51, 45 + cy), fill=p[\"hair_mid\"])",
              "d.ellipse((15, 8 + cy, 49, 44 + cy), fill=p[\"hair_mid\"])")
s = s.replace("d.ellipse((12, 22 + cy, 22, 56 + cy), fill=p[\"hair_mid\"])",
              "d.ellipse((13, 22 + cy, 21, 54 + cy), fill=p[\"hair_mid\"])")
s = s.replace("d.ellipse((42, 22 + cy, 52, 56 + cy), fill=p[\"hair_mid\"])",
              "d.ellipse((43, 22 + cy, 51, 54 + cy), fill=p[\"hair_mid\"])")
s = s.replace("d.ellipse((12, 44 + cy, 22, 56 + cy), fill=p[\"hair_sh\"])",
              "d.ellipse((13, 44 + cy, 21, 54 + cy), fill=p[\"hair_sh\"])")
s = s.replace("d.ellipse((42, 44 + cy, 52, 56 + cy), fill=p[\"hair_sh\"])",
              "d.ellipse((43, 44 + cy, 51, 54 + cy), fill=p[\"hair_sh\"])")

# 2) 爱莉希雅：后发收窄、发环变小并上移
s = s.replace("d.ellipse((12, 6 + cy, 52, 46 + cy), fill=p[\"hair_mid\"])",
              "d.ellipse((14, 7 + cy, 50, 45 + cy), fill=p[\"hair_mid\"])")
s = s.replace("d.ellipse((10, 22 + cy, 22, 60 + cy), fill=p[\"hair_mid\"])",
              "d.ellipse((11, 22 + cy, 20, 58 + cy), fill=p[\"hair_mid\"])")
s = s.replace("d.ellipse((42, 22 + cy, 54, 60 + cy), fill=p[\"hair_mid\"])",
              "d.ellipse((44, 22 + cy, 53, 58 + cy), fill=p[\"hair_mid\"])")
s = s.replace("d.ellipse((10, 46 + cy, 22, 60 + cy), fill=p[\"hair_sh\"])",
              "d.ellipse((11, 46 + cy, 20, 58 + cy), fill=p[\"hair_sh\"])")
s = s.replace("d.ellipse((42, 46 + cy, 54, 60 + cy), fill=p[\"hair_sh\"])",
              "d.ellipse((44, 46 + cy, 53, 58 + cy), fill=p[\"hair_sh\"])")
s = s.replace("""        for cx0 in (14, 36):
            d.arc((cx0, 0 + cy, cx0 + 14, 16 + cy), 0, 360, fill=p["hair_mid"], width=4)
            d.arc((cx0 + 2, 2 + cy, cx0 + 12, 14 + cy), 0, 360, fill=p["hair_sh"], width=1)""",
              """        for cx0 in (17, 35):
            d.arc((cx0, 2 + cy, cx0 + 12, 14 + cy), 0, 360, fill=p["hair_hi"], width=3)
            d.arc((cx0 + 1, 3 + cy, cx0 + 11, 13 + cy), 0, 360, fill=p["accent"], width=1)""")

# 3) 脸更大更露出；底部阴影只留 2px
s = s.replace("""    d.ellipse((20, 15 + cy, 44, 41 + cy), fill=p["skin_mid"])
    d.ellipse((20, 15 + cy, 44, 26 + cy), fill=p["skin_hi"])
    d.ellipse((20, 36 + cy, 44, 41 + cy), fill=p["skin_sh"])""",
              """    d.ellipse((21, 16 + cy, 43, 42 + cy), fill=p["skin_mid"])
    d.ellipse((22, 17 + cy, 42, 25 + cy), fill=p["skin_hi"])
    d.rectangle((22, 40 + cy, 42, 41 + cy), fill=p["skin_sh"])""")

# 4) 刘海只到 22，尖端到 28
s = s.replace('    d.rectangle((20, 13 + cy, 44, 22 + cy), fill=p["hair_mid"])',
              '    d.rectangle((21, 13 + cy, 43, 21 + cy), fill=p["hair_mid"])')
s = s.replace('d.polygon([(19, 22 + cy), (26, 30 + cy), (24, 18 + cy)], fill=p["hair_mid"])',
              'd.polygon([(21, 21 + cy), (27, 28 + cy), (25, 17 + cy)], fill=p["hair_mid"])')
s = s.replace('d.polygon([(45, 22 + cy), (38, 30 + cy), (40, 18 + cy)], fill=p["hair_mid"])',
              'd.polygon([(43, 21 + cy), (37, 28 + cy), (39, 17 + cy)], fill=p["hair_mid"])')
s = s.replace('d.polygon([(30, 22 + cy), (34, 22 + cy), (32, 31 + cy)], fill=p["hair_mid"])',
              'd.polygon([(30, 21 + cy), (34, 21 + cy), (32, 27 + cy)], fill=p["hair_mid"])')

# 5) 五官：眼 25..31，腮红 33，嘴 34
s = s.replace("    ey = 26 + cy", "    ey = 25 + cy")
s = s.replace('    if expr in ("happy", "listen"):\n        d.rectangle((31, ey + 8, 33, ey + 10), fill=(196, 92, 100))',
              '    if expr in ("happy", "listen"):\n        d.rectangle((31, ey + 7, 33, ey + 9), fill=(196, 92, 100))')
s = s.replace('        d.line((31, ey + 9, 34, ey + 9), fill=(190, 112, 104))',
              '        d.line((31, ey + 8, 34, ey + 8), fill=(190, 112, 104))')
s = s.replace('        d.rectangle((31, ey + 9, 33, ey + 9), fill=(198, 108, 112))',
              '        d.rectangle((31, ey + 8, 32, ey + 8), fill=(198, 108, 112))')

# 6) 身体加长：裙到 66、腿 66..73、靴 73..79
s = s.replace('d.rectangle((27, 62 + cy, 30, 71 + cy), fill=p["skin_mid"])',
              'd.rectangle((27, 66 + cy, 30, 73 + cy), fill=p["skin_mid"])')
s = s.replace('d.rectangle((34, 62 + cy, 37, 71 + cy), fill=p["skin_mid"])',
              'd.rectangle((34, 66 + cy, 37, 73 + cy), fill=p["skin_mid"])')
s = s.replace('d.rectangle((27, 62 + cy, 28, 71 + cy), fill=p["skin_sh"])',
              'd.rectangle((27, 66 + cy, 28, 73 + cy), fill=p["skin_sh"])')
s = s.replace('d.rectangle((34, 62 + cy, 35, 71 + cy), fill=p["skin_sh"])',
              'd.rectangle((34, 66 + cy, 35, 73 + cy), fill=p["skin_sh"])')
s = s.replace('d.rectangle((26, 71 + cy, 31, 77 + cy), fill=p["boot"])',
              'd.rectangle((26, 73 + cy, 31, 79 + cy), fill=p["boot"])')
s = s.replace('d.rectangle((33, 71 + cy, 38, 77 + cy), fill=p["boot"])',
              'd.rectangle((33, 73 + cy, 38, 79 + cy), fill=p["boot"])')
s = s.replace('d.rectangle((26, 71 + cy, 31, 72 + cy), fill=p["boot_hi"])',
              'd.rectangle((26, 73 + cy, 31, 74 + cy), fill=p["boot_hi"])')
s = s.replace('d.rectangle((33, 71 + cy, 38, 72 + cy), fill=p["boot_hi"])',
              'd.rectangle((33, 73 + cy, 38, 74 + cy), fill=p["boot_hi"])')
s = s.replace('d.polygon([(24, 44 + cy), (40, 44 + cy), (46, 63 + cy), (18, 63 + cy)], fill=p["dress_mid"])',
              'd.polygon([(23, 43 + cy), (41, 43 + cy), (46, 66 + cy), (18, 66 + cy)], fill=p["dress_mid"])')
s = s.replace('d.polygon([(24, 44 + cy), (31, 44 + cy), (31, 63 + cy), (18, 63 + cy)], fill=p["dress_hi"])',
              'd.polygon([(23, 43 + cy), (31, 43 + cy), (31, 66 + cy), (18, 66 + cy)], fill=p["dress_hi"])')
s = s.replace('d.polygon([(40, 44 + cy), (46, 63 + cy), (37, 63 + cy), (36, 44 + cy)], fill=p["dress_sh"])',
              'd.polygon([(41, 43 + cy), (46, 66 + cy), (37, 66 + cy), (36, 43 + cy)], fill=p["dress_sh"])')
s = s.replace('d.rectangle((18, 61 + cy, 46, 63 + cy), fill=p["trim"])',
              'd.rectangle((18, 64 + cy, 46, 66 + cy), fill=p["trim"])')

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("geometry v3")
