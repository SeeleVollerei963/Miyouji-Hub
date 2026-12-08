# -*- coding: utf-8 -*-
import io

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"

p = ROOT + r"\watch\src\ui.cpp"
s = io.open(p, encoding="utf-8").read()
pairs = [
    ("g_settings = box(g_scr, 0, 0, W, H, 0x08070F, LV_OPA_90, 0, 0);",
     "g_settings = box(g_scr, 0, 0, W, H, 0x0B0A12, LV_OPA_COVER, 0, 0);"),
    ("g_selftest = box(g_scr, 0, 0, W, H, 0x08070F, LV_OPA_90, 0, 0);",
     "g_selftest = box(g_scr, 0, 0, W, H, 0x0B0A12, LV_OPA_COVER, 0, 0);"),
    ("lv_obj_t *card = box(p, cx, cy, 178, 176, C_CARD, LV_OPA_70, 18, C_CARD_EDGE);",
     "lv_obj_t *card = box(p, cx, cy, 178, 164, C_CARD, LV_OPA_70, 18, C_CARD_EDGE);"),
    ("int cy = 92 + (i / 2) * 190;", "int cy = 92 + (i / 2) * 176;"),
    ("lv_obj_set_pos(g_skin_chibi[i].img, 41, 10);",
     "lv_obj_set_pos(g_skin_chibi[i].img, 36, 6);"),
    ("lv_image_set_scale(g_skin_chibi[i].img, 350);",
     "lv_image_set_scale(g_skin_chibi[i].img, 300);"),
    ("g_skin_lbl[i] = text(card, names[i], F_CN, C_SUB, 0, 146);",
     "g_skin_lbl[i] = text(card, names[i], F_CN, C_SUB, 0, 132);"),
]
for a, b in pairs:
    assert a in s, a
    s = s.replace(a, b)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ui.cpp tuned")

p = ROOT + r"\tools\grab_pages.py"
s = io.open(p, encoding="utf-8").read()
s = s.replace('grab(sp, "selftest", "s")',
              'grab(sp, "selftest", "s")\ngrab(sp, "6-settings", "o")')
s = s.replace('grab(sp, "5-settings", "p 0")  # 占位，稍后换成长按设置',
              'sp.write(b"o\\n")\ntime.sleep(0.6)')
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("grab_pages.py tuned")
