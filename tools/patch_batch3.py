# -*- coding: utf-8 -*-
"""批量改造：10 套皮肤（希儿 4 + 爱莉希雅 6）、卡片 60% 透明、状态栏电量左移、
时间日期右移、自动省电模式。"""

import io
import os

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
UI = os.path.join(ROOT, "watch", "src", "ui.cpp")
STR = os.path.join(ROOT, "watch", "src", "ui_strings.h")
MAIN = os.path.join(ROOT, "watch", "src", "main.cpp")
GEN = os.path.join(ROOT, "tools", "gen_watch_assets.py")

# ---------------------------------------------------------------- 1) 生成器
g = io.open(GEN, encoding="utf-8").read()
g = g.replace(
    'SKINS = ["yusheng", "bishi", "sizhi", "sisheng", "elysia"]',
    'SKINS = ["yusheng", "bishi", "sizhi", "sisheng",\n'
    '         "ely1", "ely2", "ely3", "ely4", "ely5", "ely6"]',
)
old_map = '''SPINE_MAP = {
    "yusheng": "seele_01",
    "bishi": "seele_02",
    "sizhi": "seele_03",
    "sisheng": "seele_04",
    "elysia": "elysia_02",
}'''
new_map = '''SPINE_MAP = {
    "yusheng": "seele_01",
    "bishi": "seele_02",
    "sizhi": "seele_03",
    "sisheng": "seele_04",
    "ely1": "elysia_01",
    "ely2": "elysia_02",
    "ely3": "elysia_03",
    "ely4": "elysia_04",
    "ely5": "elysia_05",
    "ely6": "elysia_06",
}'''
assert old_map in g
g = g.replace(old_map, new_map)
io.open(GEN, "w", encoding="utf-8", newline="\n").write(g)

# ---------------------------------------------------------------- 2) 文案
s = io.open(STR, encoding="utf-8").read()
if "T_SKIN_ELY6" not in s:
    s += (
        '\n#define T_SKIN_ELY1 "爱莉希雅·初见"\n'
        '#define T_SKIN_ELY2 "爱莉希雅·誓约"\n'
        '#define T_SKIN_ELY3 "爱莉希雅·花冠"\n'
        '#define T_SKIN_ELY4 "爱莉希雅·夜曲"\n'
        '#define T_SKIN_ELY5 "爱莉希雅·轻舞"\n'
        '#define T_SKIN_ELY6 "爱莉希雅·晨光"\n'
    )
io.open(STR, "w", encoding="utf-8", newline="\n").write(s)

# ---------------------------------------------------------------- 3) ui.cpp
u = io.open(UI, encoding="utf-8").read()

u = u.replace(
    "const uint32_t ACCENT[SKIN_COUNT] = {0x8FBF7F, 0xA8D8FF, 0xFF9DB0, 0xE2E8FF, 0xFFB7D5};",
    "const uint32_t ACCENT[SKIN_COUNT] = {0x7FB2FF, 0xA8D8FF, 0xFF9DB0, 0xE2E8FF,\n"
    "                                     0xFFB7D5, 0xFFC8DE, 0xFF9EC4, 0xFFA9CE,\n"
    "                                     0xFFD3E4, 0xFFB0D2};",
)

names_old = """  const char *names[SKIN_COUNT] = {T_SKIN_YUSHENG, T_SKIN_BISHI, T_SKIN_SIZHI,
                                   T_SKIN_SISHENG, T_SKIN_ELYSIA};"""
names_new = """  const char *names[SKIN_COUNT] = {T_SKIN_YUSHENG, T_SKIN_BISHI, T_SKIN_SIZHI,
                                   T_SKIN_SISHENG, T_SKIN_ELY1,  T_SKIN_ELY2,
                                   T_SKIN_ELY3,    T_SKIN_ELY4,  T_SKIN_ELY5,
                                   T_SKIN_ELY6};"""
assert names_old in u
u = u.replace(names_old, names_new)

# 皮肤页布局：4 列 3 行
u = u.replace("    int cx = MARGIN + (i % 3) * 122;", "    int cx = MARGIN + (i % 4) * 94;")
u = u.replace("    int cy = 96 + (i / 3) * 168;", "    int cy = 92 + (i / 4) * 114;")
u = u.replace("lv_obj_t *card = box(p, cx, cy, 116, 158, C_CARD, LV_OPA_90, 16, C_CARD_EDGE);",
              "lv_obj_t *card = box(p, cx, cy, 88, 106, C_CARD, LV_OPA_60, 14, C_CARD_EDGE);")
u = u.replace("g_skin_lbl[i] = text(card, names[i], F_SM, C_SUB, 0, 128);",
              "g_skin_lbl[i] = text(card, names[i], F_SM, C_SUB, 0, 84);")
u = u.replace("lv_obj_set_width(g_skin_lbl[i], 116);", "lv_obj_set_width(g_skin_lbl[i], 88);")
u = u.replace("chibi_alloc(g_skin_chibi[i], 96, 120);", "chibi_alloc(g_skin_chibi[i], 56, 70);")
u = u.replace("lv_obj_set_pos(g_skin_chibi[i].img, 10, 8);", "lv_obj_set_pos(g_skin_chibi[i].img, 16, 4);")

# 卡片统一 60% 透明
u = u.replace("C_CARD, LV_OPA_90,", "C_CARD, LV_OPA_60,")

# 电量整体左移 12px
u = u.replace("g_lbl_batt = text(g_status, \"80%\", F_SM, C_SUB, W - 118, 26);",
              "g_lbl_batt = text(g_status, \"80%\", F_SM, C_SUB, W - 132, 26);")
u = u.replace("g_bar_batt = bar(g_status, W - 58, 27, 32, 15, C_OK, 80);",
              "g_bar_batt = bar(g_status, W - 72, 27, 32, 15, C_OK, 80);")
u = u.replace("box(g_status, W - 25, 31, 3, 7, C_SUB, LV_OPA_COVER, 1, C_SUB);",
              "box(g_status, W - 39, 31, 3, 7, C_SUB, LV_OPA_COVER, 1, C_SUB);")
u = u.replace("g_ic_alarm = box(g_status, W - 148, 26, 12, 14,", "g_ic_alarm = box(g_status, W - 160, 26, 12, 14,")

# 时间/日期右移
u = u.replace("F_XL, C_TEXT, MARGIN - 4, 66);", "F_XL, C_TEXT, MARGIN + 6, 62);")
u = u.replace("F_CN, C_SUB, MARGIN, 112);", "F_CN, C_SUB, MARGIN + 10, 110);")

# tint 浓度补到 10 套
u = u.replace(
    "    static const lv_opa_t tint_opa[SKIN_COUNT] = {LV_OPA_40, LV_OPA_50, LV_OPA_70, LV_OPA_60,\n"
    "                                               LV_OPA_40};",
    "    static const lv_opa_t tint_opa[SKIN_COUNT] = {\n"
    "        LV_OPA_40, LV_OPA_50, LV_OPA_70, LV_OPA_60, LV_OPA_40,\n"
    "        LV_OPA_40, LV_OPA_45, LV_OPA_45, LV_OPA_40, LV_OPA_40};",
)
io.open(UI, "w", encoding="utf-8", newline="\n").write(u)

# ---------------------------------------------------------------- 4) 省电模式
m = io.open(MAIN, encoding="utf-8").read()
if "power_save_tick" not in m:
    anchor = "static void watch_light_sleep() {"
    assert anchor in m
    block = """// ---------------------------------------------------------------- 自动省电 ---
static bool g_psave = false;
static uint32_t g_ps_next = 0;

static void power_save_apply(bool on) {
  g_psave = on;
  Serial.printf("[ps] 省电模式 %s\\n", on ? "开启" : "关闭");
  hw::set_brightness(on ? 28 : 55);
  setCpuFrequencyMhz(on ? 80 : 240);
  net::set_low_power(on);
  if (on) bgplay::stop(); else bgplay::start_fps(8);
  ui::toast(on ? "省电模式：开" : "省电模式：关");
}

static void power_save_tick() {
  const uint32_t now = millis();
  if (g_ps_next && (int32_t)(now - g_ps_next) < 0) return;
  g_ps_next = now + 5000;
  hw::poll_slow();
  const auto &s = hw::state();
  if (s.battery < 0) return;
  const bool want = (!s.charging && s.battery <= 20);
  if (want != g_psave) power_save_apply(want);
}

"""
    m = m.replace(anchor, block + anchor, 1)

    # loop 里调用（放在 watch_light_sleep 之前的一拍里）
    m = m.replace("  watch_light_sleep();", "  power_save_tick();\n  watch_light_sleep();", 1)

    # 串口命令 p 前缀冲突，改用 ps
    m = m.replace("    case 'p': {", "    case 'P': {\n      power_save_apply(!g_psave);\n      break;\n    }\n    case 'p': {", 1)
io.open(MAIN, "w", encoding="utf-8", newline="\n").write(m)
print("batch3 applied")
