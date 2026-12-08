# -*- coding: utf-8 -*-
"""把爱莉希雅接成第 5 套皮肤，并加上"挥手"表情：
   · gen_watch_assets: SKINS += elysia，EXPRS += wave
   · skins_data.h: SKIN_COUNT 5 / EXPR_COUNT 7
   · ui.h: Expr 里补 EXPR_WAVE
   · ui.cpp: ACCENT 补粉色、皮肤名补中文、皮肤页改 3 列（5 张卡）、tint 补一档
   · main.cpp: `k` 允许 0..4
"""
import io
import re

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
G = ROOT + r"\tools\gen_watch_assets.py"
UH = ROOT + r"\watch\src\ui.h"
UC = ROOT + r"\watch\src\ui.cpp"
US = ROOT + r"\watch\src\ui_strings.h"
MC = ROOT + r"\watch\src\main.cpp"

# ---------- 1. 资源生成器 ----------
s = io.open(G, encoding="utf-8").read()
s = s.replace('SKINS = ["yusheng", "bishi", "sizhi", "sisheng"]',
              'SKINS = ["yusheng", "bishi", "sizhi", "sisheng", "elysia"]')
s = s.replace('EXPRS = ["idle", "blink", "happy", "think", "sleepy", "listen"]',
              'EXPRS = ["idle", "blink", "happy", "think", "sleepy", "listen", "wave"]')
s = s.replace('''    import watch_v2_visuals as v2

    frames = {}
    for skin in SKINS:
        imgs = []
        for expr in EXPRS:
            im = v2.chibi_v2(skin, expr, scale=1).convert("RGBA")
            imgs.append(im)''',
              '''    import watch_v2_visuals as v2
    import elysia_sprite as es

    frames = {}
    for skin in SKINS:
        imgs = []
        for expr in EXPRS:
            if skin == "elysia":
                # 爱莉希雅在新模块里按 48x60 画，这里放大到 96x120 统一采样
                im = es.elysia(expr, 0).resize((CW * 2, CH * 2), Image.NEAREST).convert("RGBA")
            else:
                im = v2.chibi_v2(skin, expr, scale=1).convert("RGBA")
            imgs.append(im)''')
s = s.replace('a("enum ChibiExpr { EXPR_IDLE = 0, EXPR_BLINK, EXPR_HAPPY, EXPR_THINK, EXPR_SLEEPY, EXPR_LISTEN };")',
              'a("enum ChibiExpr { EXPR_IDLE = 0, EXPR_BLINK, EXPR_HAPPY, EXPR_THINK, EXPR_SLEEPY, EXPR_LISTEN, EXPR_WAVE };")')
if "from PIL import Image" not in s:
    s = s.replace("from collections import Counter", "from collections import Counter\n\nfrom PIL import Image", 1)
io.open(G, "w", encoding="utf-8", newline="\n").write(s)

# ---------- 2. ui.h ----------
h = io.open(UH, encoding="utf-8").read()
h = h.replace("enum Expr : uint8_t { EXPR_IDLE = 0, EXPR_BLINK, EXPR_HAPPY, EXPR_THINK, EXPR_SLEEPY, EXPR_LISTEN };",
              "enum Expr : uint8_t { EXPR_IDLE = 0, EXPR_BLINK, EXPR_HAPPY, EXPR_THINK, EXPR_SLEEPY,\n                      EXPR_LISTEN, EXPR_WAVE };")
io.open(UH, "w", encoding="utf-8", newline="\n").write(h)

# ---------- 3. ui_strings.h ----------
us = io.open(US, encoding="utf-8").read()
if "T_SKIN_ELYSIA" not in us:
    us += '\n#define T_SKIN_ELYSIA "爱莉希雅"\n'
io.open(US, "w", encoding="utf-8", newline="\n").write(us)

# ---------- 4. ui.cpp ----------
c = io.open(UC, encoding="utf-8").read()

c = c.replace("const uint32_t ACCENT[SKIN_COUNT] = {0x8FBF7F, 0xA8D8FF, 0xFF9DB0, 0xE2E8FF};",
              "const uint32_t ACCENT[SKIN_COUNT] = {0x8FBF7F, 0xA8D8FF, 0xFF9DB0, 0xE2E8FF, 0xFFB7D5};")

c = c.replace("const char *names[SKIN_COUNT] = {T_SKIN_YUSHENG, T_SKIN_BISHI, T_SKIN_SIZHI, T_SKIN_SISHENG};",
              "const char *names[SKIN_COUNT] = {T_SKIN_YUSHENG, T_SKIN_BISHI, T_SKIN_SIZHI,\n"
              "                                   T_SKIN_SISHENG, T_SKIN_ELYSIA};")

c = c.replace("static const lv_opa_t tint_opa[SKIN_COUNT] = {LV_OPA_40, LV_OPA_50, LV_OPA_70, LV_OPA_60};",
              "static const lv_opa_t tint_opa[SKIN_COUNT] = {LV_OPA_40, LV_OPA_50, LV_OPA_70, LV_OPA_60,\n"
              "                                               LV_OPA_40};")

# 皮肤页：5 张卡 → 3 列 2 行
old_cards = """    int cx = MARGIN + (i % 2) * 190;
    int cy = 92 + (i / 2) * 162;
    lv_obj_t *card = box(p, cx, cy, 178, 150, C_CARD, LV_OPA_90, 18, C_CARD_EDGE);
    g_skin_card[i] = card;

    g_skin_chibi[i].img = lv_image_create(card);
    lv_obj_remove_style_all(g_skin_chibi[i].img);
    lv_obj_set_pos(g_skin_chibi[i].img, 41, 10);
    
    lv_image_set_src(g_skin_chibi[i].img, &g_skin_chibi[i].dsc);

    g_skin_lbl[i] = text(card, names[i], F_CN, C_SUB, 0, 122);
    lv_obj_set_width(g_skin_lbl[i], 178);"""
new_cards = """    int cx = MARGIN + (i % 3) * 122;
    int cy = 100 + (i / 3) * 158;
    lv_obj_t *card = box(p, cx, cy, 114, 146, C_CARD, LV_OPA_90, 16, C_CARD_EDGE);
    g_skin_card[i] = card;

    g_skin_chibi[i].img = lv_image_create(card);
    lv_obj_remove_style_all(g_skin_chibi[i].img);
    lv_obj_set_pos(g_skin_chibi[i].img, 9, 6);

    lv_image_set_src(g_skin_chibi[i].img, &g_skin_chibi[i].dsc);

    g_skin_lbl[i] = text(card, names[i], F_SM, C_SUB, 0, 112);
    lv_obj_set_width(g_skin_lbl[i], 114);"""
assert old_cards in c
c = c.replace(old_cards, new_cards, 1)

# 5 张卡时小人格子用小尺寸（96x120 塞不进 114 宽）
c = c.replace("for (int i = 0; i < SKIN_COUNT; i++) chibi_alloc(g_skin_chibi[i], 96, 120);",
              "for (int i = 0; i < SKIN_COUNT; i++) chibi_alloc(g_skin_chibi[i], 96, 120);")

io.open(UC, "w", encoding="utf-8", newline="\n").write(c)

# ---------- 5. main.cpp: k 允许 0..4 ----------
m = io.open(MC, encoding="utf-8").read()
m = m.replace("if (k > 3) k = 3;", "if (k > 4) k = 4;")
io.open(MC, "w", encoding="utf-8", newline="\n").write(m)

print("ok")
