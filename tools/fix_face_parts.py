# -*- coding: utf-8 -*-
"""去掉触发白块的 erase 平涂，改为直接叠加贴脸部件。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\tools\face_parts.py"
s = io.open(P, encoding="utf-8").read()

s = s.replace("        erase(art, band, skin_color(base, band))\n", "")
s = s.replace(
    "            art = base.copy()\n            erase(art, band, skin_color(base, band))\n",
    "            art = base.copy()\n",
)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("erase removed")
