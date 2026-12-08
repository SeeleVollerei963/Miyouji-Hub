# -*- coding: utf-8 -*-
"""表盘重排：左列三卡等高 84+8 间距，填满 148..416；右列小人 148..380。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

pairs = [
    # 树脂卡
    ('lv_obj_t *c1 = box(p, MARGIN, 148, 168, 94, C_CARD, LV_OPA_70, 16, C_CARD_EDGE);',
     'lv_obj_t *c1 = box(p, MARGIN, 148, 168, 84, C_CARD, LV_OPA_70, 16, C_CARD_EDGE);'),
    ('text(c1, T_RESIN, F_CN, C_SUB, 14, 8);', 'text(c1, T_RESIN, F_CN, C_SUB, 14, 6);'),
    ('g_lbl_resin = text(c1, "118 / 200", F_MD, C_TEXT, 14, 30);',
     'g_lbl_resin = text(c1, "118 / 200", F_MD, C_TEXT, 14, 24);'),
    ('g_bar_resin = bar(c1, 14, 62, 140, 5, accent(), 59);',
     'g_bar_resin = bar(c1, 14, 60, 140, 5, accent(), 59);'),
    ('g_lbl_resin_sub = text(c1, "4分后满", F_SM, C_DIM, 14, 70);',
     'g_lbl_resin_sub = text(c1, "4分后满", F_SM, C_DIM, 14, 68);'),
    # 委托卡
    ('lv_obj_t *c2 = box(p, MARGIN, 252, 168, 84, C_CARD, LV_OPA_70, 16, C_CARD_EDGE);',
     'lv_obj_t *c2 = box(p, MARGIN, 240, 168, 84, C_CARD, LV_OPA_70, 16, C_CARD_EDGE);'),
    ('g_lbl_daily = text(c2, "4/4", F_LG, C_TEXT, 14, 26);',
     'g_lbl_daily = text(c2, "4/4", F_LG, C_TEXT, 14, 22);'),
    ('g_dots_daily[i] = dot(c2, 88 + i * 16, 44, 9, C_OK);',
     'g_dots_daily[i] = dot(c2, 92 + i * 15, 46, 9, C_OK);'),
    # 事件卡
    ('lv_obj_t *c3 = box(p, MARGIN, 348, 168, 70, C_CARD, LV_OPA_70, 16, C_CARD_EDGE);',
     'lv_obj_t *c3 = box(p, MARGIN, 332, 168, 84, C_CARD, LV_OPA_70, 16, C_CARD_EDGE);'),
    ('dot(c3, 14, 14, 7, C_WARN);', 'dot(c3, 14, 16, 7, C_WARN);'),
    ('g_lbl_ev_head = text(c3, T_RESIN_FULL, F_CN, C_TEXT, 28, 7);',
     'g_lbl_ev_head = text(c3, T_RESIN_FULL, F_CN, C_TEXT, 28, 8);'),
    ('g_lbl_ev_body = text(c3, "2分钟前", F_SM, C_DIM, 14, 28);',
     'g_lbl_ev_body = text(c3, "2分钟前", F_SM, C_DIM, 14, 38);'),
    ('g_lbl_ev_sub = text(c3, T_RESIN_FULL_SUB, F_SM, C_SUB, 14, 48);',
     'g_lbl_ev_sub = text(c3, T_RESIN_FULL_SUB, F_SM, C_SUB, 14, 58);'),
    # 小人下移贴齐卡底
    ('g_face_frame = box(p, 196, 146, 188, 232, 0x000000, LV_OPA_TRANSP, 0, 0);',
     'g_face_frame = box(p, 196, 148, 188, 232, 0x000000, LV_OPA_TRANSP, 0, 0);'),
    ('g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 196, 384);',
     'g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 196, 386);'),
]
for a, b in pairs:
    assert a in s, a[:52]
    s = s.replace(a, b)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
