# -*- coding: utf-8 -*-
"""把闹钟从设置页搬出来，做成主页可滑到的独立页面 PAGE_ALARM。"""

import io

UI_H = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.h"
UI_CPP = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
STR_H = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui_strings.h"

# ---------- ui.h：加 PAGE_ALARM ----------
h = io.open(UI_H, encoding="utf-8").read()
if "PAGE_ALARM" not in h:
    old_enum = "PAGE_SKIN, PAGE_COUNT"
    assert old_enum in h, "page enum anchor"
    h = h.replace(old_enum, "PAGE_SKIN, PAGE_ALARM, PAGE_COUNT", 1)
    io.open(UI_H, "w", encoding="utf-8", newline="\n").write(h)

# ---------- ui_strings.h：新增文案 ----------
s = io.open(STR_H, encoding="utf-8").read()
for define in [
    '#define T_ALARM_PAGE "闹钟"',
    '#define T_HOUR "时"',
    '#define T_MINUTE "分"',
    '#define T_ALARM_ON "已开启"',
]:
    if define.split('"')[1] not in s:
        s = s.rstrip("\n") + "\n" + define + "\n"
io.open(STR_H, "w", encoding="utf-8", newline="\n").write(s)

# ---------- ui.cpp ----------
c = io.open(UI_CPP, encoding="utf-8").read()

# 1) 设置页恢复 6 行
c = c.replace("enum SettingRow { R_BLE = 0, R_WIFI, R_BRIGHT, R_VOLUME, R_STEPS, R_ABOUT, R_ALARM, R_SET_BATTERY };",
              "enum SettingRow { R_BLE = 0, R_WIFI, R_BRIGHT, R_VOLUME, R_STEPS, R_ABOUT, R_SET_BATTERY };", 1)
c = c.replace("const char *rows[R_SET_BATTERY] = {T_BLE, T_WIFI, T_BRIGHTNESS, T_VOLUME, T_STEPS, T_ABOUT, T_ALARM_SET};",
              "const char *rows[R_SET_BATTERY] = {T_BLE, T_WIFI, T_BRIGHTNESS, T_VOLUME, T_STEPS, T_ABOUT};", 1)

# 2) 删掉设置页里的闹钟行
start = c.find("  // 闹钟行：点一下换一个预设，长按关闭")
end = c.find("  text(g_settings, T_POWER_OFF", start)
assert start > 0 and end > start, "alarm row block"
c = c[:start] + c[end:]

# 3) 关机文字回到 6 行下面
c = c.replace("text(g_settings, T_POWER_OFF, F_CN, C_WARN, MARGIN, 450);",
              "text(g_settings, T_POWER_OFF, F_CN, C_WARN, MARGIN, 92 + 6 * 50 + 14);", 1)

# 4) refresh_settings 里去掉闹钟标签更新
a = c.find("  if (m.alarm_on) {")
if a > 0:
    b = c.find("  }\n", c.find("T_OFF_LABEL", a))
    if b > a:
        c = c[:a] + c[b + 4:]

# 5) 新增闹钟页构建 + 刷新
build_anchor = "void refresh_skins() {"
assert build_anchor in c
alarm_code = '''// ---------------------------------------------------------------- 闹钟页 ---
static lv_obj_t *g_alarm_time = nullptr;
static lv_obj_t *g_alarm_state = nullptr;

static void refresh_alarm() {
  if (!g_alarm_time) return;
  char buf[8];
  snprintf(buf, sizeof(buf), "%02u:%02u", (unsigned)m.alarm_h, (unsigned)m.alarm_m);
  lv_label_set_text(g_alarm_time, buf);
  lv_obj_set_style_text_color(g_alarm_time, lv_color_hex(m.alarm_on ? C_TEXT : C_DIM), 0);
  lv_label_set_text(g_alarm_state, m.alarm_on ? T_ALARM_ON : T_OFF_LABEL);
  lv_obj_set_style_text_color(g_alarm_state, lv_color_hex(m.alarm_on ? accent() : C_DIM), 0);
}

static void alarm_step(int dh, int dm) {
  int total = (int)m.alarm_h * 60 + (int)m.alarm_m + dh * 60 + dm;
  total = (total + 24 * 60) % (24 * 60);
  m.alarm_h = (uint8_t)(total / 60);
  m.alarm_m = (uint8_t)(total % 60);
  m.alarm_on = true;
  refresh_alarm();
  ui_sound_tap();
}

extern void ui_sound_tap();
void ui_sound_tap();

static void build_alarm() {
  lv_obj_t *p = g_page[PAGE_ALARM];
  text(p, T_ALARM_PAGE, F_CN, C_TEXT, MARGIN, 56);

  g_alarm_time = text(p, "07:30", F_XL, C_TEXT, 0, 88);
  lv_obj_set_width(g_alarm_time, W);
  lv_obj_set_style_text_align(g_alarm_time, LV_TEXT_ALIGN_CENTER, 0);

  g_alarm_state = text(p, T_OFF_LABEL, F_CN, C_DIM, 0, 168);
  lv_obj_set_width(g_alarm_state, W);
  lv_obj_set_style_text_align(g_alarm_state, LV_TEXT_ALIGN_CENTER, 0);

  struct Btn { const char *label; int dh; int dm; int x; int y; };
  const Btn btns[4] = {
      {"− 时", -1, 0, MARGIN + 8, 214},
      {"+ 时", 1, 0, MARGIN + 8 + 84, 214},
      {"− 分", 0, -1, MARGIN + 8, 268},
      {"+ 分", 0, 1, MARGIN + 8 + 84, 268},
  };
  for (int i = 0; i < 4; i++) {
    lv_obj_t *b = box(p, btns[i].x, btns[i].y, 76, 44, C_CARD, LV_OPA_90, 14, C_CARD_EDGE);
    lv_obj_t *t = text(b, btns[i].label, F_CN, C_TEXT, 0, 0);
    lv_obj_center(t);
    lv_obj_add_flag(b, LV_OBJ_FLAG_CLICKABLE);
    const int dh = btns[i].dh, dm = btns[i].dm;
    lv_obj_add_event_cb(b, [](lv_event_t *e) {
      const intptr_t v = (intptr_t)lv_event_get_user_data(e);
      alarm_step((int)(v / 10), (int)(v % 10));
    }, LV_EVENT_CLICKED, (void *)(intptr_t)(btns[i].dh > 0 ? 10 : (btns[i].dh < 0 ? -10 : (btns[i].dm > 0 ? 1 : -1))));
  }

  lv_obj_t *tg = box(p, MARGIN, 330, W - MARGIN * 2, 54, C_CARD, LV_OPA_90, 18, accent());
  lv_obj_t *tt = text(tg, "开 / 关", F_CN, C_TEXT, 0, 0);
  lv_obj_center(tt);
  lv_obj_add_flag(tg, LV_OBJ_FLAG_CLICKABLE);
  lv_obj_add_event_cb(tg, [](lv_event_t *) {
    m.alarm_on = !m.alarm_on;
    if (!m.alarm_on) m.alarm_fire = false;
    refresh_alarm();
    ui_sound_tap();
  }, LV_EVENT_CLICKED, nullptr);

  text(p, T_ALARM_SET "：点 时/分 的 + − 调整，开关键切换", F_SM, C_DIM, MARGIN, 400);
}

'''
c = c.replace(build_anchor, alarm_code + build_anchor, 1)

# 6) init 里构建
c = c.replace("  build_skins();", "  build_skins();\n  build_alarm();", 1)

# 7) set_page 里刷新
c = c.replace("  if (p == PAGE_SKIN) refresh_skins();",
              "  if (p == PAGE_SKIN) refresh_skins();\n  if (p == PAGE_ALARM) refresh_alarm();", 1)

io.open(UI_CPP, "w", encoding="utf-8", newline="\n").write(c)
print("alarm page added")
