# -*- coding: utf-8 -*-
"""v7：去掉额头大白块、袖子收小、裙子改成明显外扩。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\tools\pixel_v4.py"
s = io.open(P, encoding="utf-8").read()

# 额头高光收窄（原来是一条横贯整脸的亮带）
s = s.replace('d.ellipse((22, 16 + cy, 42, 23 + cy), fill=p["skin_hi"])',
              'd.ellipse((25, 17 + cy, 39, 22 + cy), fill=p["skin_hi"])')

# 袖子收小、下移
s = s.replace('d.ellipse((15, 43 + cy, 25, 53 + cy), fill=p["dress_hi"])',
              'd.ellipse((17, 45 + cy, 25, 53 + cy), fill=p["dress_hi"])')
s = s.replace('d.ellipse((39, 43 + cy, 49, 53 + cy), fill=p["dress_hi"])',
              'd.ellipse((39, 45 + cy, 47, 53 + cy), fill=p["dress_hi"])')
s = s.replace('d.ellipse((15, 49 + cy, 25, 53 + cy), fill=p["dress_sh"])',
              'd.ellipse((17, 50 + cy, 25, 53 + cy), fill=p["dress_sh"])')
s = s.replace('d.ellipse((39, 49 + cy, 49, 53 + cy), fill=p["dress_sh"])',
              'd.ellipse((39, 50 + cy, 47, 53 + cy), fill=p["dress_sh"])')

# 裙子：从腰 46 明显外扩到 66
old = '''    d.polygon([(23, 43 + cy), (41, 43 + cy), (46, 66 + cy), (18, 66 + cy)], fill=p["dress_mid"])
    d.polygon([(23, 43 + cy), (31, 43 + cy), (31, 66 + cy), (18, 66 + cy)], fill=p["dress_hi"])
    d.polygon([(41, 43 + cy), (46, 66 + cy), (37, 66 + cy), (36, 43 + cy)], fill=p["dress_sh"])'''
new = '''    d.polygon([(25, 43 + cy), (39, 43 + cy), (44, 50 + cy), (48, 66 + cy), (16, 66 + cy), (20, 50 + cy)],
              fill=p["dress_mid"])
    d.polygon([(25, 43 + cy), (32, 43 + cy), (30, 50 + cy), (30, 66 + cy), (16, 66 + cy), (20, 50 + cy)],
              fill=p["dress_hi"])
    d.polygon([(39, 43 + cy), (44, 50 + cy), (48, 66 + cy), (38, 66 + cy), (36, 50 + cy), (36, 43 + cy)],
              fill=p["dress_sh"])'''
assert old in s
s = s.replace(old, new)
s = s.replace('d.rectangle((20, 50 + cy, 44, 51 + cy), fill=p["dress_sh"])',
              'd.rectangle((20, 49 + cy, 44, 50 + cy), fill=p["dress_sh"])')
s = s.replace('d.rectangle((18, 64 + cy, 46, 66 + cy), fill=p["accent"])',
              'd.rectangle((16, 64 + cy, 48, 66 + cy), fill=p["accent"])')

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("v7")
