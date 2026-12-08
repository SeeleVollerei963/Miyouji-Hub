# -*- coding: utf-8 -*-
"""v6：大眼（白眼球+虹膜+高光+下睫毛）、嘴在眼下、脸略收、胸口领口改小、加裙线。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\tools\pixel_v4.py"
s = io.open(P, encoding="utf-8").read()

# 脸略收、下巴少一点
s = s.replace('d.ellipse((20, 15 + cy, 44, 42 + cy), fill=p["skin_mid"])',
              'd.ellipse((21, 15 + cy, 43, 40 + cy), fill=p["skin_mid"])')
s = s.replace('d.ellipse((21, 16 + cy, 43, 24 + cy), fill=p["skin_hi"])',
              'd.ellipse((22, 16 + cy, 42, 23 + cy), fill=p["skin_hi"])')
s = s.replace('d.rectangle((24, 41 + cy, 40, 42 + cy), fill=p["skin_sh"])',
              'd.rectangle((25, 39 + cy, 39, 40 + cy), fill=p["skin_sh"])')

# 领口只留一条细边
s = s.replace('    d.rectangle((28, 42 + cy, 36, 46 + cy), fill=p["accent"])\n'
              '    d.rectangle((31, 43 + cy, 33, 45 + cy), fill=p["accent_dk"])\n'
              '    d.rectangle((28, 46 + cy, 36, 47 + cy), fill=p["accent_dk"])',
              '    d.rectangle((29, 42 + cy, 35, 43 + cy), fill=p["accent"])\n'
              '    d.rectangle((31, 44 + cy, 33, 45 + cy), fill=p["accent_dk"])\n'
              '    d.rectangle((28, 44 + cy, 30, 45 + cy), fill=p["accent"])\n'
              '    d.rectangle((34, 44 + cy, 36, 45 + cy), fill=p["accent"])')

# 裙线（腰线）
s = s.replace('    d.rectangle((18, 64 + cy, 46, 66 + cy), fill=p["accent"])',
              '    d.rectangle((20, 50 + cy, 44, 51 + cy), fill=p["dress_sh"])\n'
              '    d.rectangle((18, 64 + cy, 46, 66 + cy), fill=p["accent"])')

# 五官整体重画
old = s[s.index("def face(d, p, cy, expr):"):s.index("def sprite(")]
new = '''def face(d, p, cy, expr):
    ey = 25 + cy
    if expr in ("blink", "sleepy"):
        d.line((25, ey + 4, 32, ey + 4), fill=p["OUT"], width=2)
        d.line((33, ey + 4, 40, ey + 4), fill=p["OUT"], width=2)
    elif expr == "happy":
        d.arc((24, ey + 1, 32, ey + 8), 200, 340, fill=p["OUT"], width=2)
        d.arc((33, ey + 1, 41, ey + 8), 200, 340, fill=p["OUT"], width=2)
    else:
        for x0 in (24, 33):
            # 白眼球 7x6
            d.rectangle((x0, ey, x0 + 6, ey + 5), fill=p["dress_hi"])
            # 上睫毛 2px
            d.rectangle((x0, ey, x0 + 6, ey + 1), fill=p["OUT"])
            d.rectangle((x0 - 1, ey, x0 - 1, ey + 2), fill=p["OUT"])
            # 虹膜 5x4
            d.rectangle((x0 + 1, ey + 2, x0 + 5, ey + 5), fill=p["eye_mid"])
            d.rectangle((x0 + 2, ey + 3, x0 + 4, ey + 5), fill=p["eye_dk"])
            # 高光
            d.rectangle((x0 + 2, ey + 2, x0 + 3, ey + 3), fill=p["dress_hi"])
            d.rectangle((x0 + 4, ey + 4, x0 + 4, ey + 4), fill=p["hair_hi"])
    # 腮红
    d.rectangle((23, ey + 7, 25, ey + 7), fill=p["skin_sh"])
    d.rectangle((42, ey + 7, 44, ey + 7), fill=p["skin_sh"])
    # 嘴（眼下 2px）
    if expr in ("happy", "listen"):
        d.rectangle((31, ey + 8, 33, ey + 10), fill=p["accent_dk"])
        d.rectangle((31, ey + 9, 33, ey + 10), fill=p["hair_sh"])
    elif expr == "think":
        d.line((31, ey + 9, 34, ey + 9), fill=p["hair_sh"])
    else:
        d.rectangle((31, ey + 9, 33, ey + 9), fill=p["hair_sh"])


'''
s = s.replace(old, new)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("v6")
