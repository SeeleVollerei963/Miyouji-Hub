# -*- coding: utf-8 -*-
"""状态栏包进一个容器 g_status，AOD 时整条隐藏（熄屏只留时间和日期）。

   · build_statusbar() 里把父对象从 g_scr 换成 g_status（透明容器，覆盖顶部 0..46）
   · set_aod() 里 g_status 随 AOD 一起隐藏
"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

# 1) 声明容器
old_decl = "lv_obj_t *g_dot_ble = nullptr;"
if old_decl in s and "g_status = nullptr" not in s:
    s = s.replace(old_decl, "lv_obj_t *g_status = nullptr;   // 顶部状态栏容器（AOD 时整条隐藏）\n" + old_decl, 1)

# 2) build_statusbar 里挂到 g_status
start = s.index("void build_statusbar() {")
end = s.index("\n}", start)
body = s[start:end]

body = body.replace('void build_statusbar() {\n', '''void build_statusbar() {
  g_status = box(g_scr, 0, 0, W, 46, 0x000000, LV_OPA_TRANSP, 0, 0);
  lv_obj_clear_flag(g_status, LV_OBJ_FLAG_SCROLLABLE);
''', 1)
body = body.replace("dot(g_scr,", "dot(g_status,")
body = body.replace("bar(g_scr,", "bar(g_status,")
body = body.replace("text(g_scr,", "text(g_status,")
body = body.replace("box(g_scr, W - 152", "box(g_status, W - 152")
s = s[:start] + body + s[end:]

# 3) AOD 时隐藏状态栏
s = s.replace("""  if (g_bg_img) {
    // AOD 保留背景（熄屏也有画面）""",
              """  if (g_status) {
    if (on) {
      lv_obj_add_flag(g_status, LV_OBJ_FLAG_HIDDEN);
    } else {
      lv_obj_remove_flag(g_status, LV_OBJ_FLAG_HIDDEN);
    }
  }
  if (g_bg_img) {
    // AOD 保留背景（熄屏也有画面）""", 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
