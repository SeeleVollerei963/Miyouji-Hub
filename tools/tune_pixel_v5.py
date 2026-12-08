# -*- coding: utf-8 -*-
"""v5：去掉侧发"猫耳"、刘海不再起尖、嘴改用 hair_sh。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\tools\pixel_v4.py"
s = io.open(P, encoding="utf-8").read()

# 侧发下移、变窄，不再高过脸颊
s = s.replace('d.ellipse((14, 24 + cy, 21, 48 + cy), fill=p["hair_mid"])',
              'd.rectangle((17, 26 + cy, 20, 46 + cy), fill=p["hair_mid"])')
s = s.replace('d.ellipse((43, 24 + cy, 50, 48 + cy), fill=p["hair_mid"])',
              'd.rectangle((43, 26 + cy, 46, 46 + cy), fill=p["hair_mid"])')
s = s.replace('d.ellipse((14, 42 + cy, 21, 48 + cy), fill=p["hair_sh"])',
              'd.rectangle((17, 42 + cy, 20, 46 + cy), fill=p["hair_sh"])')
s = s.replace('d.ellipse((43, 42 + cy, 50, 48 + cy), fill=p["hair_sh"])',
              'd.rectangle((43, 42 + cy, 46, 46 + cy), fill=p["hair_sh"])')
# 爱莉希雅同理
s = s.replace('d.ellipse((13, 25 + cy, 20, 50 + cy), fill=p["hair_mid"])',
              'd.rectangle((16, 26 + cy, 19, 48 + cy), fill=p["hair_mid"])')
s = s.replace('d.ellipse((44, 25 + cy, 51, 50 + cy), fill=p["hair_mid"])',
              'd.rectangle((44, 26 + cy, 47, 48 + cy), fill=p["hair_mid"])')
s = s.replace('d.ellipse((13, 43 + cy, 20, 50 + cy), fill=p["hair_sh"])',
              'd.rectangle((16, 43 + cy, 19, 48 + cy), fill=p["hair_sh"])')
s = s.replace('d.ellipse((44, 43 + cy, 51, 50 + cy), fill=p["hair_sh"])',
              'd.rectangle((44, 43 + cy, 47, 48 + cy), fill=p["hair_sh"])')

# 刘海：平齐到 20，两侧只留小三角，不再有高尖
s = s.replace('d.polygon([(21, 20 + cy), (26, 25 + cy), (25, 15 + cy)], fill=p["hair_mid"])',
              'd.polygon([(21, 20 + cy), (25, 24 + cy), (24, 20 + cy)], fill=p["hair_mid"])')
s = s.replace('d.polygon([(43, 20 + cy), (38, 25 + cy), (39, 15 + cy)], fill=p["hair_mid"])',
              'd.polygon([(43, 20 + cy), (39, 24 + cy), (40, 20 + cy)], fill=p["hair_mid"])')
s = s.replace('d.polygon([(24, 20 + cy), (27, 20 + cy), (26, 23 + cy)], fill=p["hair_sh"])',
              'd.polygon([(24, 20 + cy), (26, 20 + cy), (25, 22 + cy)], fill=p["hair_sh"])')
s = s.replace('d.polygon([(37, 20 + cy), (40, 20 + cy), (38, 23 + cy)], fill=p["hair_sh"])',
              'd.polygon([(38, 20 + cy), (40, 20 + cy), (39, 22 + cy)], fill=p["hair_sh"])')

# 嘴：hair_sh（palette 内最接近"深色嘴"）
s = s.replace('d.rectangle((31, ey + 7, 33, ey + 9), fill=p["accent_dk"])',
              'd.rectangle((31, ey + 7, 33, ey + 9), fill=p["hair_sh"])')
s = s.replace('d.line((31, ey + 8, 34, ey + 8), fill=p["skin_sh"])',
              'd.line((31, ey + 8, 34, ey + 8), fill=p["hair_sh"])')
s = s.replace('d.rectangle((31, ey + 8, 33, ey + 8), fill=p["skin_sh"])',
              'd.rectangle((31, ey + 8, 32, ey + 8), fill=p["hair_sh"])')

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("v5")
