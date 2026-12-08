# -*- coding: utf-8 -*-
"""呼吸位移改用 style translate_y（align 布局不会把它重置），并打点确认在跑。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

old = """      int h = g_face_chibi.h;
      lv_obj_set_y(g_face_chibi.img, 146 + (240 - h) / 2 + g_breath_off);"""
new = """      lv_obj_set_style_translate_y(g_face_chibi.img, g_breath_off, 0);
      Serial.printf("[anim] breath off=%d\\n", g_breath_off);"""

assert old in s, "breath block not found"
s = s.replace(old, new, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
