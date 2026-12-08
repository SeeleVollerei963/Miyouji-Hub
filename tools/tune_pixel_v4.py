# -*- coding: utf-8 -*-
"""v4：眼睛更小更居中、去掉中间那缕刘海、侧发与头合并。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\tools\pixel_v3.py"
s = io.open(P, encoding="utf-8").read()

# 侧发：与头同色相接，不再像耳罩
s = s.replace('d.ellipse((13, 22 + cy, 19, 50 + cy), fill=p["hair_mid"])',
              'd.ellipse((14, 24 + cy, 21, 48 + cy), fill=p["hair_mid"])')
s = s.replace('d.ellipse((45, 22 + cy, 51, 50 + cy), fill=p["hair_mid"])',
              'd.ellipse((43, 24 + cy, 50, 48 + cy), fill=p["hair_mid"])')
s = s.replace('d.ellipse((13, 42 + cy, 19, 50 + cy), fill=p["hair_sh"])',
              'd.ellipse((14, 42 + cy, 21, 48 + cy), fill=p["hair_sh"])')
s = s.replace('d.ellipse((45, 42 + cy, 51, 50 + cy), fill=p["hair_sh"])',
              'd.ellipse((43, 42 + cy, 50, 48 + cy), fill=p["hair_sh"])')
s = s.replace('d.ellipse((13, 24 + cy, 19, 52 + cy), fill=p["hair_mid"])',
              'd.ellipse((13, 25 + cy, 20, 50 + cy), fill=p["hair_mid"])')
s = s.replace('d.ellipse((45, 24 + cy, 51, 52 + cy), fill=p["hair_mid"])',
              'd.ellipse((44, 25 + cy, 51, 50 + cy), fill=p["hair_mid"])')

# 去掉中间的刘海尖
s = s.replace('    d.polygon([(29, 20 + cy), (34, 20 + cy), (32, 24 + cy)], fill=p["hair_mid"])\n', '')

# 眼睛：5 高、虹膜居中、1px 睫毛
old_eye = '''        for x0 in (25, 33):
            d.rectangle((x0, ey, x0 + 6, ey + 6), fill=(255, 255, 255))
            d.rectangle((x0, ey, x0 + 6, ey), fill=OUT)
            d.rectangle((x0 + 1, ey + 1, x0 + 5, ey + 5), fill=p["eye_mid"])
            d.rectangle((x0 + 1, ey + 1, x0 + 3, ey + 2), fill=p["eye_hi"])
            d.rectangle((x0 + 1, ey + 2, x0 + 2, ey + 3), fill=(255, 255, 255))
            d.rectangle((x0 + 4, ey + 4, x0 + 5, ey + 5), fill=p["eye_dk"])'''
new_eye = '''        for x0 in (25, 33):
            d.rectangle((x0, ey, x0 + 5, ey + 4), fill=(255, 255, 255))
            d.rectangle((x0, ey, x0 + 5, ey), fill=OUT)
            d.rectangle((x0 + 1, ey + 1, x0 + 4, ey + 4), fill=p["eye_mid"])
            d.rectangle((x0 + 2, ey + 1, x0 + 3, ey + 2), fill=p["eye_hi"])
            d.rectangle((x0 + 2, ey + 2, x0 + 2, ey + 3), fill=(255, 255, 255))
            d.rectangle((x0 + 4, ey + 3, x0 + 4, ey + 4), fill=p["eye_dk"])'''
assert old_eye in s
s = s.replace(old_eye, new_eye, 1)

# 腮红/嘴相应上移 1
s = s.replace('d.rectangle((22, ey + 8, 24, ey + 8), fill=p["blush"])',
              'd.rectangle((22, ey + 7, 24, ey + 7), fill=p["blush"])')
s = s.replace('d.rectangle((40, ey + 8, 42, ey + 8), fill=p["blush"])',
              'd.rectangle((40, ey + 7, 42, ey + 7), fill=p["blush"])')

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("v4 tweaks")
