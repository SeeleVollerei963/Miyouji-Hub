# -*- coding: utf-8 -*-
"""悬浮窗自动消失：toast 1.4 秒后自动隐藏（之前从不隐藏，会一直盖住卡片）。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

if "g_toast_until" not in s:
    s = s.replace("lv_obj_t *g_toast = nullptr;",
                  "lv_obj_t *g_toast = nullptr;\n"
                  "uint32_t g_toast_until = 0;   // 悬浮窗到期时间（ms）")

s = s.replace(
    '''  lv_obj_remove_flag(g_toast, LV_OBJ_FLAG_HIDDEN);
  lv_obj_move_foreground(g_toast);
}''',
    '''  lv_obj_remove_flag(g_toast, LV_OBJ_FLAG_HIDDEN);
  lv_obj_move_foreground(g_toast);
  g_toast_until = lv_tick_get() + 1400;
}''',
)

# tick() 里加到期隐藏
i = s.find("void tick() {")
assert i > 0
j = s.find("\n}", i)
body = s[i:j]
if "g_toast_until" not in body:
    s = (s[:i] + body +
         "\n  if (g_toast && g_toast_until && (int32_t)(lv_tick_get() - g_toast_until) >= 0) {\n"
         "    lv_obj_add_flag(g_toast, LV_OBJ_FLAG_HIDDEN);\n"
         "    g_toast_until = 0;\n"
         "  }" + s[j:])

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("toast auto-hide ok")
