# -*- coding: utf-8 -*-
"""补回被误删的 build_resin / build_events / build_skins / build_overlays 四个函数。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

anchor = "void refresh_time() {"
assert anchor in s

block = '''void build_resin() {
  lv_obj_t *p = g_page[PAGE_RESIN];
  text(p, T_RESIN_PAGE, F_CN, C_TEXT, MARGIN + 6, 62);

  lv_obj_t *c1 = box(p, MARGIN, 96, W - MARGIN * 2, 128, C_CARD, LV_OPA_60, 18, C_CARD_EDGE);
  g_resin_big = text(c1, "118", F_XL, C_TEXT, 18, 8);
  text(c1, "/ 200", F_CN, C_SUB, 130, 44);
  g_resin_bar = bar(c1, 18, 82, W - MARGIN * 2 - 36, 6, accent(), 100);
  g_resin_sub = text(c1, "4分后 满", F_SM, C_DIM, 18, 96);

  lv_obj_t *c2 = box(p, MARGIN, 236, W - MARGIN * 2, 82, C_CARD, LV_OPA_60, 18, C_CARD_EDGE);
  text(c2, T_DAILY, F_SM, C_SUB, 16, 8);
  g_daily_cnt = text(c2, "4 / 4", F_LG, C_TEXT, 16, 26);
  for (int i = 0; i < 4; i++) dot(c2, W - MARGIN * 2 - 96 + i * 18, 36, 10, C_OK);

  lv_obj_t *c3 = box(p, MARGIN, 330, W - MARGIN * 2, 120, C_CARD, LV_OPA_60, 18, C_CARD_EDGE);
  text(c3, T_TODAY_LOG, F_SM, C_SUB, 16, 10);
  for (int i = 0; i < 3; i++) g_log_row[i] = text(c3, T_NO_LOG, F_SM, C_DIM, 16, 38 + i * 26);
}

void build_events() {
  lv_obj_t *p = g_page[PAGE_EVENT];
  text(p, T_EVENT_PAGE, F_CN, C_TEXT, MARGIN + 6, 62);
  text(p, T_ALL, F_SM, C_SUB, W - MARGIN - 40, 64);

  for (int i = 0; i < 5; i++) {
    g_event_card[i] = box(p, MARGIN, 92 + i * 74, W - MARGIN * 2, 66, C_CARD, LV_OPA_60, 16, C_CARD_EDGE);
    g_event_row[i] = text(g_event_card[i], T_NO_MORE, F_CN, C_TEXT, 16, 8);
    g_event_time[i] = text(g_event_card[i], "", F_SM, C_DIM, 16, 32);
  }
}

void build_skins() {
  lv_obj_t *p = g_page[PAGE_SKIN];
  text(p, T_SKIN_PAGE, F_CN, C_TEXT, MARGIN + 6, 62);
  text(p, T_LONG_PREVIEW, F_SM, C_SUB, W - MARGIN - 74, 64);

  for (int i = 0; i < SKIN_COUNT; i++) {
    const int cx = MARGIN + (i % 4) * 94;
    const int cy = 92 + (i / 4) * 114;
    g_skin_card[i] = box(p, cx, cy, 88, 106, C_CARD, LV_OPA_60, 14, C_CARD_EDGE);
    g_skin_chibi[i].img = lv_image_create(g_skin_card[i]);
    lv_obj_remove_style_all(g_skin_chibi[i].img);
    lv_obj_set_pos(g_skin_chibi[i].img, 16, 2);
    lv_image_set_src(g_skin_chibi[i].img, &g_skin_chibi[i].dsc);
    lv_obj_set_size(g_skin_chibi[i].img, g_skin_chibi[i].w, g_skin_chibi[i].h);
    g_skin_lbl[i] = text(g_skin_card[i], SKIN_NAME[i], F_SM, C_SUB, 0, 70);
    lv_obj_set_width(g_skin_lbl[i], 84);
    lv_label_set_long_mode(g_skin_lbl[i], LV_LABEL_LONG_MODE_WRAP);
    lv_obj_set_style_text_align(g_skin_lbl[i], LV_TEXT_ALIGN_CENTER, 0);
    lv_obj_set_style_text_line_space(g_skin_lbl[i], -6, 0);
    lv_obj_set_style_pad_all(g_skin_lbl[i], 0, 0);
  }
}

void build_overlays() {
  // toast：底部黑色药丸，1.4 秒后由 tick() 隐藏
  g_toast = box(g_scr, 66, H - 128, W - 132, 34, 0x000000, LV_OPA_60, 17, 0);
  lv_obj_add_flag(g_toast, LV_OBJ_FLAG_HIDDEN);
  g_toast_lbl = text(g_toast, "", F_SM, C_TEXT, 0, 9);
  lv_obj_set_width(g_toast_lbl, W - 132);
  lv_obj_set_style_text_align(g_toast_lbl, LV_TEXT_ALIGN_CENTER, 0);
}

'''
s = s.replace(anchor, block + anchor, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("build_* restored")
