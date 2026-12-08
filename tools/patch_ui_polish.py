# -*- coding: utf-8 -*-
"""UI 美化补丁：表盘人像框 / 语音页整理 / 事件空态 / 树脂记录文案。
按函数名定位整段替换，避免匹配中文乱码。"""
import io
import re

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
src = io.open(P, encoding="utf-8").read()

# ---------- 1) 新增句柄 ----------
if "g_face_frame" not in src:
    src = src.replace(
        "lv_obj_t *g_img_chibi = nullptr;",
        "lv_obj_t *g_img_chibi = nullptr;\n"
        "lv_obj_t *g_face_frame = nullptr;   // 人像框（跟随皮肤强调色）\n"
        "lv_obj_t *g_mic_ring = nullptr;     // 语音页麦克风外圈",
    )

# ---------- 2) 表盘 ----------
FACE = '''void build_face() {
  lv_obj_t *p = g_page[PAGE_FACE];

  g_lbl_time = text(p, "21:48", F_XL, C_TEXT, W - MARGIN - 168, 30);
  g_lbl_date = text(p, "11月23日 周四", F_CN, C_SUB, W - MARGIN - 128, 92);
  g_lbl_state = text(p, T_ONLINE, F_SM, C_DIM, W - MARGIN - 44, 92);

  // 左列三卡
  lv_obj_t *c1 = box(p, MARGIN, 138, 168, 94, C_CARD, LV_OPA_70, 16, C_CARD_EDGE);
  text(c1, T_RESIN, F_CN, C_SUB, 14, 8);
  g_lbl_resin = text(c1, "118 / 200", F_MD, C_TEXT, 14, 30);
  g_bar_resin = bar(c1, 14, 62, 140, 5, accent(), 59);
  g_lbl_resin_sub = text(c1, "4分后满", F_SM, C_DIM, 14, 70);

  lv_obj_t *c2 = box(p, MARGIN, 242, 168, 84, C_CARD, LV_OPA_70, 16, C_CARD_EDGE);
  text(c2, T_DAILY, F_CN, C_SUB, 14, 8);
  g_lbl_daily = text(c2, "4/4", F_LG, C_TEXT, 14, 26);
  for (int i = 0; i < 4; i++) {
    g_dots_daily[i] = dot(c2, 88 + i * 16, 44, 9, C_OK);
  }

  lv_obj_t *c3 = box(p, MARGIN, 336, 168, 88, C_CARD, LV_OPA_70, 16, C_CARD_EDGE);
  dot(c3, 14, 14, 7, C_WARN);
  g_lbl_ev_head = text(c3, T_RESIN_FULL, F_CN, C_TEXT, 28, 7);
  g_lbl_ev_body = text(c3, "2分钟前", F_SM, C_DIM, 14, 34);
  g_lbl_ev_sub = text(c3, T_RESIN_FULL_SUB, F_SM, C_SUB, 14, 56);

  // 右侧人像：圆角卡 + 强调色描边，小人居中显示（3 倍像素 = 288x360 太大，用 2 倍）
  g_face_frame = box(p, 190, 132, 208, 268, C_CARD, LV_OPA_50, 104, accent());
  lv_obj_set_style_border_width(g_face_frame, 2, 0);
  lv_obj_set_style_border_opa(g_face_frame, LV_OPA_30, 0);

  g_face_chibi.img = lv_image_create(g_face_frame);
  lv_obj_remove_style_all(g_face_chibi.img);
  lv_image_set_src(g_face_chibi.img, &g_face_chibi.dsc);
  lv_obj_center(g_face_chibi.img);
  lv_obj_add_flag(g_face_chibi.img, LV_OBJ_FLAG_CLICKABLE);
  lv_obj_add_event_cb(
      g_face_chibi.img,
      [](lv_event_t *) {
        set_expr(EXPR_HAPPY);
        toast(T_SKIN_YUSHENG);
        m.expr = EXPR_HAPPY;
      },
      LV_EVENT_CLICKED, nullptr);

  g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 190, 404);
  lv_obj_set_width(g_lbl_skin_name, 208);
  lv_obj_set_style_text_align(g_lbl_skin_name, LV_TEXT_ALIGN_CENTER, 0);

  // 底部语音按钮
  lv_obj_t *btn = box(p, MARGIN, 444, W - MARGIN * 2, 46, accent(), LV_OPA_30, 23, accent());
  lv_obj_set_style_border_opa(btn, LV_OPA_60, 0);
  lv_obj_set_style_border_width(btn, 1, 0);
  lv_obj_t *t = text(btn, T_PUSH_TALK, F_CN, C_TEXT, 0, 0);
  lv_obj_center(t);
  lv_obj_add_flag(btn, LV_OBJ_FLAG_CLICKABLE);
  lv_obj_add_event_cb(
      btn,
      [](lv_event_t *) {
        set_page(PAGE_VOICE);
        m.listening = true;
        refresh_voice();
      },
      LV_EVENT_CLICKED, nullptr);
}'''

# ---------- 3) 事件页 ----------
EVENTS = '''void build_events() {
  lv_obj_t *p = g_page[PAGE_EVENT];
  text(p, T_EVENTS, F_CN, C_TEXT, MARGIN, 52);
  text(p, T_ALL, F_CN, C_SUB, W - MARGIN - 32, 52);
  for (int i = 0; i < 3; i++) {
    lv_obj_t *row = box(p, MARGIN, 92 + i * 92, W - MARGIN * 2, 80, C_CARD, LV_OPA_70, 16,
                        C_CARD_EDGE);
    g_event_row[i] = text(row, T_NO_EVENT, F_CN, C_SUB, 16, 14);
  }
}'''

# ---------- 4) 语音页 ----------
VOICE = '''void build_voice() {
  lv_obj_t *p = g_page[PAGE_VOICE];
  text(p, T_VOICE_PAGE, F_CN, C_TEXT, MARGIN, 52);

  // 麦克风：外圈 + 机身 + 支架
  g_mic_ring = box(p, W / 2 - 34, 84, 68, 68, accent(), LV_OPA_30, 34, accent());
  lv_obj_set_style_border_width(g_mic_ring, 1, 0);
  lv_obj_set_style_border_opa(g_mic_ring, LV_OPA_60, 0);
  box(g_mic_ring, 27, 16, 14, 22, C_TEXT, LV_OPA_COVER, 7, 0);
  box(g_mic_ring, 33, 42, 2, 8, C_TEXT, LV_OPA_COVER, 0, 0);
  box(g_mic_ring, 27, 50, 14, 2, C_TEXT, LV_OPA_COVER, 0, 0);

  for (int i = 0; i < 11; i++) {
    g_wave[i] = box(p, 84 + i * 22, 164, 10, 6, accent(), LV_OPA_80, 5, 0);
  }
  g_lbl_listen = text(p, T_LISTENING, F_CN, C_SUB, W / 2 - 28, 190);

  lv_obj_t *q = box(p, MARGIN, 224, W - MARGIN * 2, 62, C_CARD, LV_OPA_70, 16, C_CARD_EDGE);
  g_lbl_voice_q = text(q, T_HOLD, F_CN, C_TEXT, 16, 12);
  lv_label_set_long_mode(g_lbl_voice_q, LV_LABEL_LONG_MODE_WRAP);
  lv_obj_set_width(g_lbl_voice_q, W - MARGIN * 2 - 32);

  lv_obj_t *a = box(p, MARGIN, 298, W - MARGIN * 2, 156, C_CARD, LV_OPA_70, 16, C_CARD_EDGE);
  text(a, T_SEELE, F_CN, accent(), 16, 10);
  g_lbl_voice_a = text(a, T_HOLD, F_CN, C_TEXT, 16, 38);
  lv_label_set_long_mode(g_lbl_voice_a, LV_LABEL_LONG_MODE_WRAP);
  lv_obj_set_width(g_lbl_voice_a, W - MARGIN * 2 - 32);

  lv_obj_t *back = box(p, MARGIN, 466, W - MARGIN * 2, 30, 0, LV_OPA_TRANSP, 0, 0);
  lv_obj_add_flag(back, LV_OBJ_FLAG_CLICKABLE);
  lv_obj_add_event_cb(
      back,
      [](lv_event_t *) {
        set_page(PAGE_FACE);
      },
      LV_EVENT_CLICKED, nullptr);
}'''

# ---------- 5) 刷新：事件空态 / 树脂日志 / 语音 ----------
REFRESH_EVENTS = '''void refresh_events() {
  if (m.event_count == 0) {
    lv_label_set_text(g_event_row[0], T_NO_EVENT);
    lv_label_set_text(g_event_row[1], "");
    lv_label_set_text(g_event_row[2], "");
    return;
  }
  for (int i = 0; i < 3; i++) {
    lv_label_set_text(g_event_row[i], (i < m.event_count) ? m.events[i].text : "");
  }
}'''

REFRESH_VOICE = '''void refresh_voice() {
  if (m.voice_q[0]) {
    lv_label_set_text(g_lbl_voice_q, m.voice_q);
    lv_obj_set_style_text_color(g_lbl_voice_q, lv_color_hex(C_TEXT), 0);
  } else {
    lv_label_set_text(g_lbl_voice_q, T_HOLD);
    lv_obj_set_style_text_color(g_lbl_voice_q, lv_color_hex(C_DIM), 0);
  }
  if (m.voice_a[0]) {
    lv_label_set_text(g_lbl_voice_a, m.voice_a);
    lv_obj_set_style_text_color(g_lbl_voice_a, lv_color_hex(C_TEXT), 0);
  } else {
    lv_label_set_text(g_lbl_voice_a, T_HOLD);
    lv_obj_set_style_text_color(g_lbl_voice_a, lv_color_hex(C_DIM), 0);
  }
  lv_label_set_text(g_lbl_listen, m.listening ? T_LISTENING : T_RELEASE);
  if (g_mic_ring) {
    lv_obj_set_style_bg_opa(g_mic_ring, m.listening ? LV_OPA_40 : LV_OPA_20, 0);
  }
}'''


def replace_func(text, name, new):
    i = text.find("void %s() {" % name)
    assert i > 0, name
    j = i
    while True:
        j = text.find("\n}", j + 1)
        if j < 0:
            raise RuntimeError(name)
        # 函数以列 0 的 "}" 结束
        if text[j + 1:j + 3] == "}\n" or text[j + 1:j + 4] == "}\r\n":
            break
    return text[:i] + new + text[j + 2:]


for name, new in [
    ("build_face", FACE),
    ("build_events", EVENTS),
    ("build_voice", VOICE),
    ("refresh_events", REFRESH_EVENTS),
    ("refresh_voice", REFRESH_VOICE),
]:
    src = replace_func(src, name, new)

# 树脂页日志空态
src = src.replace('lv_label_set_text(g_log_row[i], "--");',
                  'lv_label_set_text(g_log_row[i], i == 0 ? T_NO_LOG : "");')

# 强调色跟随皮肤：人像框 / 麦克风圈
src = src.replace(
    "void refresh_accent() {\n",
    "void refresh_accent() {\n"
    "  if (g_face_frame) {\n"
    "    lv_obj_set_style_border_color(g_face_frame, lv_color_hex(accent()), 0);\n"
    "  }\n"
    "  if (g_mic_ring) {\n"
    "    lv_obj_set_style_border_color(g_mic_ring, lv_color_hex(accent()), 0);\n"
    "    lv_obj_set_style_bg_color(g_mic_ring, lv_color_hex(accent()), 0);\n"
    "  }\n",
    1,
)

io.open(P, "w", encoding="utf-8", newline="\n").write(src)
print("ui.cpp patched")
