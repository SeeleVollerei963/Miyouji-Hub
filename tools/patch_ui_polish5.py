# -*- coding: utf-8 -*-
import io

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
p = ROOT + r"\watch\src\ui.cpp"
s = io.open(p, encoding="utf-8").read()

pairs = [
    # 皮肤卡：不用 image scale（对象尺寸不变会被裁），改回原尺寸+居中排版
    ("lv_image_set_scale(g_skin_chibi[i].img, 300);", ""),
    ("lv_obj_set_pos(g_skin_chibi[i].img, 36, 6);", "lv_obj_set_pos(g_skin_chibi[i].img, 41, 10);"),
    ("lv_obj_t *card = box(p, cx, cy, 178, 164, C_CARD, LV_OPA_70, 18, C_CARD_EDGE);",
     "lv_obj_t *card = box(p, cx, cy, 178, 150, C_CARD, LV_OPA_70, 18, C_CARD_EDGE);"),
    ("int cy = 92 + (i / 2) * 176;", "int cy = 92 + (i / 2) * 162;"),
    ("g_skin_lbl[i] = text(card, names[i], F_CN, C_SUB, 0, 132);",
     "g_skin_lbl[i] = text(card, names[i], F_CN, C_SUB, 0, 122);"),
]
for a, b in pairs:
    assert a in s, a
    s = s.replace(a, b)

# 打开设置时刷新数值；tick 里每秒刷一次
if "refresh_settings();" not in s.split("void open_settings(bool on)")[1][:400]:
    i = s.find("void open_settings(bool on) {")
    j = s.find("\n}", i)
    body = s[i:j]
    s = s[:i] + body + "\n  if (on) refresh_settings();\n  if (on) refresh_face();" + s[j:]

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
