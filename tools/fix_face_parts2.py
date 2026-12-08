# -*- coding: utf-8 -*-
"""表情帧 v2：只做「眨眼（闭眼）」和「开心（><）」，锚点用虹膜检测并夹紧到合理范围。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\tools\face_parts.py"
s = io.open(P, encoding="utf-8").read()

# 1) 锚点夹紧：y 落在 30%~52%，高度不超过 18px
s = s.replace(
    """    yy, xx = np.nonzero(sub)
    return (
        gx0 + int(np.percentile(xx, 3)),
        gy0 + int(np.percentile(yy, 3)),
        gx0 + int(np.percentile(xx, 97)),
        gy0 + int(np.percentile(yy, 97)),
    )""",
    """    yy, xx = np.nonzero(sub)
    bx0 = gx0 + int(np.percentile(xx, 3))
    bx1 = gx0 + int(np.percentile(xx, 97))
    by0 = gy0 + int(np.percentile(yy, 3))
    by1 = gy0 + int(np.percentile(yy, 97))
    # 夹紧到脸部合理区间，避免把刘海/发饰算进来
    ymid_lo = int(h * 0.30)
    ymid_hi = int(h * 0.52)
    if by1 - by0 > 18 or by0 < ymid_lo or by1 > ymid_hi:
        cy_y = (ymid_lo + ymid_hi) // 2
        by0, by1 = cy_y - 5, cy_y + 5
    if bx1 - bx0 < 14:
        cxc = int(w * 0.5)
        bx0, bx1 = cxc - 16, cxc + 16
    return bx0, by0, bx1, by1""",
)

# 2) blink：按带子画两条闭眼线；happy：仅希儿用 卖萌眼睛，爱莉希雅沿用底图
old_blink = s[s.index('    if expr == "blink":'):s.index('    return base\n\n\ndef run()')]
new_blink = '''    if expr == "blink":
        d = ImageDraw.Draw(art)
        col = (52, 42, 64, 255)
        ymid = cy + 1
        for side in (-1, 1):
            ex = cx + side * int(bw * 0.24)
            half = max(4, int(bw * 0.18))
            d.line((ex - half, ymid - 1, ex + half, ymid - 1), fill=col, width=2)
            d.line((ex - half + 1, ymid, ex + half - 1, ymid), fill=col, width=1)
        return art
'''
s = s.replace(old_blink, new_blink)

s = s.replace('            paste_scaled(art, load_part("seele", "卖萌_眼睛"), cx, cy, int(bw * 1.45))',
              '            paste_scaled(art, load_part("seele", "卖萌_眼睛"), cx, cy + 1, int(bw * 1.05))')

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("expr v2")
