# -*- coding: utf-8 -*-
"""按用户反馈修三处：四角遮挡 / 悬浮窗 / 小人比框小一点。"""
import io

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
UI = ROOT + r"\watch\src\ui.cpp"
MAIN = ROOT + r"\watch\src\main.cpp"

u = io.open(UI, encoding="utf-8").read()

# ---------- 1) 状态栏整体内缩，躲开圆角 ----------
pairs = [
    ("g_dot_ble = dot(g_scr, MARGIN, 16, 7, 0x555068);",
     "g_dot_ble = dot(g_scr, MARGIN + 6, 27, 7, 0x555068);"),
    ("text(g_scr, T_BLE, F_SM, C_SUB, MARGIN + 10, 11);",
     "text(g_scr, T_BLE, F_SM, C_SUB, MARGIN + 16, 22);"),
    ("g_dot_wifi = dot(g_scr, MARGIN + 52, 16, 7, 0x555068);",
     "g_dot_wifi = dot(g_scr, MARGIN + 58, 27, 7, 0x555068);"),
    ("text(g_scr, T_WIFI, F_SM, C_SUB, MARGIN + 62, 11);",
     "text(g_scr, T_WIFI, F_SM, C_SUB, MARGIN + 68, 22);"),
    ("g_bar_batt = bar(g_scr, W - MARGIN - 46, 15, 46, 9, C_OK, 80);",
     "g_bar_batt = bar(g_scr, W - MARGIN - 54, 26, 46, 9, C_OK, 80);"),
    ('g_lbl_batt = text(g_scr, "80%", F_SM, C_SUB, W - MARGIN - 96, 11);',
     'g_lbl_batt = text(g_scr, "80%", F_SM, C_SUB, W - MARGIN - 104, 22);'),
    ("lv_obj_t *gear = box(g_scr, W - MARGIN - 104, 8, 104, 22, 0, LV_OPA_TRANSP, 0, 0);",
     "lv_obj_t *gear = box(g_scr, W - MARGIN - 112, 18, 112, 26, 0, LV_OPA_TRANSP, 0, 0);"),
    # 表盘时间/日期整体下移，避开顶部圆角
    ('g_lbl_time = text(p, "21:48", F_XL, C_TEXT, W - MARGIN - 168, 30);',
     'g_lbl_time = text(p, "21:48", F_XL, C_TEXT, W - MARGIN - 172, 40);'),
    ('g_lbl_date = text(p, "11月23日 周四", F_CN, C_SUB, W - MARGIN - 128, 92);',
     'g_lbl_date = text(p, "11月23日 周四", F_CN, C_SUB, W - MARGIN - 132, 102);'),
    ("g_lbl_state = text(p, T_ONLINE, F_SM, C_DIM, W - MARGIN - 52, 116);",
     "g_lbl_state = text(p, T_ONLINE, F_SM, C_DIM, W - MARGIN - 56, 126);"),
    # 左列三卡跟着下移
    ("lv_obj_t *c1 = box(p, MARGIN, 138, 168, 94, C_CARD, LV_OPA_70, 16, C_CARD_EDGE);",
     "lv_obj_t *c1 = box(p, MARGIN, 148, 168, 94, C_CARD, LV_OPA_70, 16, C_CARD_EDGE);"),
    ("lv_obj_t *c2 = box(p, MARGIN, 242, 168, 84, C_CARD, LV_OPA_70, 16, C_CARD_EDGE);",
     "lv_obj_t *c2 = box(p, MARGIN, 252, 168, 84, C_CARD, LV_OPA_70, 16, C_CARD_EDGE);"),
    ("lv_obj_t *c3 = box(p, MARGIN, 336, 168, 88, C_CARD, LV_OPA_70, 16, C_CARD_EDGE);",
     "lv_obj_t *c3 = box(p, MARGIN, 346, 168, 88, C_CARD, LV_OPA_70, 16, C_CARD_EDGE);"),
    # 人像框比小人大一圈（框 224x296，小人 192x240）
    ("g_face_frame = box(p, 190, 132, 208, 268, C_CARD, LV_OPA_COVER, 104, accent());",
     "g_face_frame = box(p, 178, 136, 224, 296, C_CARD, LV_OPA_COVER, 112, accent());"),
    ("g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 190, 404);",
     "g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 178, 438);"),
    ("lv_obj_set_width(g_lbl_skin_name, 208);", "lv_obj_set_width(g_lbl_skin_name, 224);"),
    # 底部按钮抬高，避开底部圆角
    ("lv_obj_t *btn = box(p, MARGIN, 444, W - MARGIN * 2, 46, accent(), LV_OPA_30, 23, accent());",
     "lv_obj_t *btn = box(p, MARGIN, 448, W - MARGIN * 2, 40, accent(), LV_OPA_30, 20, accent());"),
    # 悬浮窗：上移一点、更矮、更透明，且不吞点击
    ("g_toast = box(g_scr, 40, H - 96, W - 80, 40, 0x000000, LV_OPA_70, 20, 0);",
     "g_toast = box(g_scr, 56, H - 120, W - 112, 34, 0x000000, LV_OPA_60, 17, 0);"),
]
for a, b in pairs:
    assert a in u, a
    u = u.replace(a, b)

# 各页标题下移 6px（躲顶部圆角）
for old, new in [
    ('text(p, T_RESIN_PAGE, F_CN, C_TEXT, MARGIN, 58);', 'text(p, T_RESIN_PAGE, F_CN, C_TEXT, MARGIN + 6, 64);'),
    ('text(p, T_EVENTS, F_CN, C_TEXT, MARGIN, 52);', 'text(p, T_EVENTS, F_CN, C_TEXT, MARGIN + 6, 62);'),
    ('text(p, T_VOICE_PAGE, F_CN, C_TEXT, MARGIN, 52);', 'text(p, T_VOICE_PAGE, F_CN, C_TEXT, MARGIN + 6, 62);'),
    ('text(p, T_SKIN_PAGE, F_CN, C_TEXT, MARGIN, 58);', 'text(p, T_SKIN_PAGE, F_CN, C_TEXT, MARGIN + 6, 64);'),
]:
    if old in u:
        u = u.replace(old, new)

io.open(UI, "w", encoding="utf-8", newline="\n").write(u)
print("ui.cpp ok")

# ---------- 2) 触摸调试默认关，悬浮窗不再常驻 ----------
m = io.open(MAIN, encoding="utf-8").read()
m = m.replace("static bool g_tp_debug = true;", "static bool g_tp_debug = false;")
io.open(MAIN, "w", encoding="utf-8", newline="\n").write(m)
print("main.cpp ok")
