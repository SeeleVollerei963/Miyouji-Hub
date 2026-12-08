// UI 实现：深色渐变底 + 圆角卡片 + 像素小人，全部 LVGL 9 对象。
#include "ui.h"
#include <time.h>

// 由 main.cpp 提供：点一下的提示音
extern void ui_sound_tap();
#define CHIBI_CX0 6
#define CHIBI_CX1 121
#define CHIBI_CY0 8
#define CHIBI_CY1 159

#include <stdio.h>
#include <string.h>

#include <esp_heap_caps.h>
#include <esp_random.h>

#include "lvgl.h"
#include "bg_default.h"
#include "skins_data.h"
#include "skinpack.h"
#include "ui_strings.h"

extern const lv_font_t lv_font_cn16;

extern bool power_save_on();
extern void power_save_toggle();

namespace ui {

Model m;

namespace {

// ---------- 尺寸与配色 ----------
constexpr int W = 410;
constexpr int H = 502;
constexpr int MARGIN = 26;

constexpr uint32_t C_BG_TOP = 0x0B0A12;    // 顶部近黑
constexpr uint32_t C_BG_BOT = 0x24203A;    // 底部紫灰
constexpr uint32_t C_CARD = 0x1A1726;      // 卡片底
constexpr uint32_t C_CARD_EDGE = 0x3A3350; // 卡片描边
constexpr uint32_t C_TEXT = 0xF2EEFF;
constexpr uint32_t C_SUB = 0x8E86A8;
constexpr uint32_t C_DIM = 0x5C5573;
constexpr uint32_t C_OK = 0x6FE3A8;
constexpr uint32_t C_WARN = 0xFF9DB0;

// 每套皮肤的强调色（与方案里的 accent 一致）
void alarm_cycle();
void alarm_off();
void refresh_settings();

enum SettingRow { R_BLE = 0, R_WIFI, R_BRIGHT, R_STEPS, R_POWER, R_ABOUT,
                  R_CLOSE, R_SET_BATTERY };
static bool g_power_on = false;

// 希儿四套：统一蓝；爱莉希雅六套：统一粉
const uint32_t ACCENT[SKIN_COUNT] = {0x7FB2FF, 0x8FC0FF, 0x6FA8F5, 0x9CC9FF,
                                     0xFFB7D5, 0xFFA6CB, 0xFFC2DC, 0xFF9EC4,
                                     0xFFB0D2, 0xFFCBE2};

const lv_font_t *F_CN = &lv_font_cn16;
const lv_font_t *F_SM = &lv_font_cn16;
const lv_font_t *F_MD = &lv_font_cn16;
const lv_font_t *F_LG = &lv_font_montserrat_32;
const lv_font_t *F_XL = &lv_font_montserrat_48;

// ---------- 控件句柄 ----------
lv_obj_t *g_scr = nullptr;
lv_obj_t *g_bg_img = nullptr;   // 背景图层（内嵌树景第一帧）
lv_obj_t *g_bg_veil = nullptr;  // 压罩，保证前景文字够对比
lv_obj_t *g_bg_tint = nullptr;  // 皮肤色调层：换皮肤只改这层的颜色
lv_obj_t *g_page[PAGE_COUNT] = {nullptr};

// 状态栏
lv_obj_t *g_status = nullptr;   // 顶部状态栏容器（AOD 时整条隐藏）
lv_obj_t *g_dot_ble = nullptr;
lv_obj_t *g_dot_wifi = nullptr;
lv_obj_t *g_lbl_batt = nullptr;
lv_obj_t *g_bar_batt = nullptr;
lv_obj_t *g_ic_alarm = nullptr;

// 表盘
lv_obj_t *g_face_root = nullptr;   // AOD 时要整体隐藏
lv_obj_t *g_lbl_time = nullptr;
lv_obj_t *g_lbl_date = nullptr;
lv_obj_t *g_lbl_state = nullptr;
lv_obj_t *g_unread_badge = nullptr;
lv_obj_t *g_unread_lbl = nullptr;
lv_obj_t *g_lbl_resin = nullptr;
lv_obj_t *g_bar_resin = nullptr;
lv_obj_t *g_lbl_resin_sub = nullptr;
lv_obj_t *g_lbl_daily = nullptr;
lv_obj_t *g_dots_daily[4] = {nullptr};
lv_obj_t *g_lbl_ev_head = nullptr;
lv_obj_t *g_lbl_ev_body = nullptr;
lv_obj_t *g_lbl_ev_sub = nullptr;
lv_obj_t *g_lbl_skin_name = nullptr;
lv_obj_t *g_img_chibi = nullptr;
lv_obj_t *g_face_frame = nullptr;   // 人像框（跟随皮肤强调色）
lv_obj_t *g_mic_ring = nullptr;     // 语音页麦克风外圈

// 树脂页
lv_obj_t *g_resin_big = nullptr;
lv_obj_t *g_resin_bar = nullptr;
lv_obj_t *g_resin_sub = nullptr;
lv_obj_t *g_daily_cnt = nullptr;
lv_obj_t *g_log_row[3] = {nullptr};

// 事件页
lv_obj_t *g_event_row[5] = {nullptr};
lv_obj_t *g_event_time[5] = {nullptr};
lv_obj_t *g_event_card[5] = {nullptr};

// 语音页
lv_obj_t *g_wave[11] = {nullptr};

// 皮肤页
lv_obj_t *g_skin_card[SKIN_COUNT] = {nullptr};
lv_obj_t *g_skin_img[SKIN_COUNT] = {nullptr};
lv_obj_t *g_skin_lbl[SKIN_COUNT] = {nullptr};

// 覆盖层
lv_obj_t *g_settings = nullptr;
lv_obj_t *g_settings_val[8] = {nullptr};
lv_obj_t *g_selftest = nullptr;
lv_obj_t *g_selftest_lbl[8] = {nullptr};
lv_obj_t *g_toast = nullptr;
lv_obj_t *g_toast_lbl = nullptr;
uint32_t g_toast_until = 0;   // 悬浮窗到期时间（ms）
uint32_t g_expr_until = 0;    // 临时表情到期时间（ms）
uint32_t g_breath_next = 0;   // 下一次呼吸位移时间（ms）
uint32_t g_blink_next = 0;    // 下一次眨眼时间（ms）
uint32_t g_blink_until = 0;   // 眨眼结束时间（ms）
int8_t g_breath_off = 0;      // 当前呼吸位移（0/1）

// 像素小人缓冲
struct ChibiView {
  uint16_t *buf = nullptr;
  lv_image_dsc_t dsc;
  lv_obj_t *img = nullptr;
  int scale = 1;
  int w = CHIBI_W;   // 显示宽（像素），可以不等于 CHIBI_W*scale
  int h = CHIBI_H;   // 显示高
  int skin = -1;
  int expr = -1;
};

ChibiView g_face_chibi;
ChibiView g_skin_chibi[SKIN_COUNT];

// ---------- 小工具 ----------
uint32_t accent() { return ACCENT[m.skin % SKIN_COUNT]; }

lv_obj_t *box(lv_obj_t *parent, int x, int y, int w, int h, uint32_t bg, lv_opa_t opa,
              int radius, uint32_t edge) {
  lv_obj_t *o = lv_obj_create(parent);
  lv_obj_remove_style_all(o);
  lv_obj_set_pos(o, x, y);
  lv_obj_set_size(o, w, h);
  lv_obj_set_style_bg_color(o, lv_color_hex(bg), 0);
  lv_obj_set_style_bg_opa(o, opa, 0);
  lv_obj_set_style_radius(o, radius, 0);
  lv_obj_set_style_border_width(o, edge ? 1 : 0, 0);
  lv_obj_set_style_border_color(o, lv_color_hex(edge), 0);
  lv_obj_set_style_border_opa(o, edge ? LV_OPA_40 : LV_OPA_TRANSP, 0);
  lv_obj_remove_flag(o, LV_OBJ_FLAG_SCROLLABLE);
  return o;
}

lv_obj_t *text(lv_obj_t *parent, const char *s, const lv_font_t *font, uint32_t color, int x, int y) {
  lv_obj_t *l = lv_label_create(parent);
  lv_obj_remove_style_all(l);
  lv_label_set_text(l, s);
  lv_obj_set_style_text_font(l, font, 0);
  lv_obj_set_style_text_color(l, lv_color_hex(color), 0);
  lv_obj_set_pos(l, x, y);
  return l;
}

lv_obj_t *bar(lv_obj_t *parent, int x, int y, int w, int h, uint32_t color, int value) {
  lv_obj_t *b = lv_bar_create(parent);
  lv_obj_remove_style_all(b);
  lv_obj_set_pos(b, x, y);
  lv_obj_set_size(b, w, h);
  lv_bar_set_range(b, 0, 100);
  lv_bar_set_value(b, value, LV_ANIM_OFF);
  lv_obj_set_style_bg_color(b, lv_color_hex(0x2C2742), 0);
  lv_obj_set_style_bg_opa(b, LV_OPA_COVER, 0);
  lv_obj_set_style_radius(b, h / 2, 0);
  lv_obj_set_style_bg_color(b, lv_color_hex(color), LV_PART_INDICATOR);
  lv_obj_set_style_bg_opa(b, LV_OPA_COVER, LV_PART_INDICATOR);
  lv_obj_set_style_radius(b, h / 2, LV_PART_INDICATOR);
  return b;
}

lv_obj_t *dot(lv_obj_t *parent, int x, int y, int d, uint32_t color) {
  lv_obj_t *o = box(parent, x, y, d, d, color, LV_OPA_COVER, d / 2, 0);
  return o;
}

void set_bg_gradient(lv_obj_t *o, uint32_t top, uint32_t bot) {
  lv_obj_set_style_bg_color(o, lv_color_hex(top), 0);
  lv_obj_set_style_bg_grad_color(o, lv_color_hex(bot), 0);
  lv_obj_set_style_bg_grad_dir(o, LV_GRAD_DIR_VER, 0);
  lv_obj_set_style_bg_opa(o, LV_OPA_COVER, 0);
}

// ---------- 像素小人 ----------
void chibi_alloc(ChibiView &v, int w, int h) {
  v.w = w;
  v.h = h;
  // RGB565 颜色面 + A8 透明度面，索引 0 才能真透明
  v.buf = (uint16_t *)heap_caps_malloc((size_t)w * h * 3, MALLOC_CAP_SPIRAM);
  if (!v.buf) {
    Serial.println("[ui] 小人缓冲分配失败");
    return;
  }
  memset(&v.dsc, 0, sizeof(v.dsc));
  v.dsc.header.magic = LV_IMAGE_HEADER_MAGIC;
  v.dsc.header.cf = LV_COLOR_FORMAT_RGB565A8;
  v.dsc.header.w = w;
  v.dsc.header.h = h;
  v.dsc.header.stride = w * 2;  // 颜色面行宽；alpha 面紧跟在后面
  v.dsc.data = (const uint8_t *)v.buf;
  v.dsc.data_size = (uint32_t)w * h * 3;
}

// 4bpp 索引 → RGB565，顺便按 scale 放大（最近邻）
void chibi_decode(ChibiView &v, int skin, int expr) {
  if (!v.buf) return;
  skin = skin % SKIN_COUNT;
  expr = expr % EXPR_COUNT;
  if (v.skin == skin && v.expr == expr) return;
  v.skin = skin;
  v.expr = expr;

  // SD 皮肤包优先（存在就用包里的帧与调色板，否则用固件内嵌的）
  const uint8_t *px = nullptr;
  const uint16_t *pal = nullptr;
  if (skinpack::ready() && skin < skinpack::skin_count() && expr < skinpack::expr_count() &&
      skinpack::width() == CHIBI_W && skinpack::height() == CHIBI_H) {
    px = skinpack::frame(skin, expr);
    pal = skinpack::pal(skin);
  }
  if (!px || !pal) {
    px = SKIN_FRAME[skin][expr];
    pal = SKIN_PAL[skin];
  }
  const int w = v.w;
  const int h = v.h;
  uint8_t *alpha = (uint8_t *)v.buf + (size_t)w * h * 2;

  // 48x60 画布里真正有像素的区域是 x=8..41 / y=0..57，按它铺满目标框，人物才显得大
  for (int y = 0; y < h; y++) {
    int sy = CHIBI_CY0 + (y * (CHIBI_CY1 - CHIBI_CY0)) / h;
    uint16_t *row = v.buf + (size_t)y * w;
    for (int x = 0; x < w; x++) {
      int sx = CHIBI_CX0 + (x * (CHIBI_CX1 - CHIBI_CX0)) / w;
      int idx = sy * CHIBI_W + sx;
      uint8_t b = px[idx >> 1];
      uint8_t nib = (idx & 1) ? (b & 0x0F) : (uint8_t)(b >> 4);
      row[x] = pal[nib];
      alpha[(size_t)y * w + x] = (nib == 0) ? 0 : 255;
    }
  }
  if (v.img) {
    lv_obj_set_size(v.img, v.w, v.h);
    lv_obj_invalidate(v.img);
  }
}

// ---------- 页面构建 ----------
void build_statusbar() {
  g_status = box(g_scr, 0, 0, W, 46, 0x000000, LV_OPA_TRANSP, 0, 0);
  lv_obj_clear_flag(g_status, LV_OBJ_FLAG_SCROLLABLE);
    // BLE 已移除，状态栏不再显示蓝牙
  g_dot_wifi = dot(g_status, 104, 33, 7, 0x555068);
  text(g_status, T_WIFI, F_SM, C_SUB, 114, 28);

  // 电量：百分比 + 电池图标（外框 + 按电量伸缩的填充 + 正极）
  g_lbl_batt = text(g_status, "80%", F_SM, C_SUB, W - 132, 26);
  lv_obj_set_width(g_lbl_batt, 54);
  lv_obj_set_style_text_align(g_lbl_batt, LV_TEXT_ALIGN_RIGHT, 0);

  g_bar_batt = bar(g_status, W - 72, 27, 32, 15, C_OK, 80);
  lv_obj_set_style_radius(g_bar_batt, 3, LV_PART_MAIN);
  lv_obj_set_style_border_width(g_bar_batt, 1, LV_PART_MAIN);
  lv_obj_set_style_border_color(g_bar_batt, lv_color_hex(C_SUB), LV_PART_MAIN);
  lv_obj_set_style_bg_opa(g_bar_batt, LV_OPA_TRANSP, LV_PART_MAIN);
  lv_obj_set_style_pad_all(g_bar_batt, 2, LV_PART_MAIN);
  lv_obj_set_style_radius(g_bar_batt, 2, LV_PART_INDICATOR);
  box(g_status, W - 39, 31, 3, 7, C_SUB, LV_OPA_COVER, 1, C_SUB);

  // 闹钟图标（铃铛）：alarm_on 时出现在百分比左侧
  g_ic_alarm = box(g_status, W - 160, 26, 12, 14, 0x000000, LV_OPA_TRANSP, 0, 0);
  box(g_ic_alarm, 4, 0, 4, 2, accent(), LV_OPA_COVER, 1, 0);
  box(g_ic_alarm, 2, 2, 8, 8, accent(), LV_OPA_COVER, 4, 0);
  box(g_ic_alarm, 1, 9, 10, 2, accent(), LV_OPA_COVER, 1, 0);
  box(g_ic_alarm, 5, 11, 2, 2, accent(), LV_OPA_COVER, 1, 0);
  lv_obj_add_flag(g_ic_alarm, LV_OBJ_FLAG_HIDDEN);

  // 设置入口：点电量区进设置（另可按 PWR 长按）
  lv_obj_t *gear = box(g_status, W - 152, 24, 132, 28, 0, LV_OPA_TRANSP, 0, 0);
  lv_obj_add_flag(gear, LV_OBJ_FLAG_CLICKABLE);
  lv_obj_add_event_cb(
      gear,
      [](lv_event_t *) {
        open_settings(!m.settings_open);
      },
      LV_EVENT_CLICKED, nullptr);
}

// 点小人：随机挑一个动作演一遍（动作会自己回到 idle）
static void act_random() {
  static const Expr pool[4] = {EXPR_HAPPY, EXPR_WAVE, EXPR_THINK, EXPR_BLINK};
  const Expr e = pool[esp_random() % 4];
  set_expr(e);
  ui_sound_tap();
}

void build_face() {
  lv_obj_t *p = g_page[PAGE_FACE];

  g_lbl_time = text(p, "21:48", F_XL, C_TEXT, MARGIN + 6, 62);
  g_lbl_date = text(p, "11月23日 周四", F_CN, C_SUB, MARGIN + 10, 110);
  g_lbl_state = text(p, T_ONLINE, F_SM, C_DIM, MARGIN + 138, 114);
  lv_obj_set_width(g_lbl_state, 76);
  lv_obj_set_style_text_align(g_lbl_state, LV_TEXT_ALIGN_LEFT, 0);

  // 左列三卡
  lv_obj_t *c1 = box(p, MARGIN, 140, 160, 84, C_CARD, LV_OPA_60, 16, C_CARD_EDGE);
  text(c1, T_RESIN, F_CN, C_SUB, 14, 6);
  g_lbl_resin = text(c1, "118 / 200", F_MD, C_TEXT, 14, 24);
  g_bar_resin = bar(c1, 14, 52, 140, 5, accent(), 59);
  g_lbl_resin_sub = text(c1, "4分后满", F_SM, C_DIM, 14, 60);

  lv_obj_t *c2 = box(p, MARGIN, 230, 160, 84, C_CARD, LV_OPA_60, 16, C_CARD_EDGE);
  text(c2, T_DAILY, F_CN, C_SUB, 14, 8);
  g_lbl_daily = text(c2, "4/4", F_LG, C_TEXT, 14, 22);
  for (int i = 0; i < 4; i++) {
    g_dots_daily[i] = dot(c2, 92 + i * 15, 46, 9, C_OK);
  }

  lv_obj_t *c3 = box(p, MARGIN, 320, 160, 84, C_CARD, LV_OPA_60, 16, C_CARD_EDGE);
  dot(c3, 14, 16, 7, C_WARN);
  g_lbl_ev_head = text(c3, T_RESIN_FULL, F_CN, C_TEXT, 28, 8);
  g_lbl_ev_body = text(c3, "2分钟前", F_SM, C_DIM, 14, 38);
  g_lbl_ev_sub = text(c3, T_RESIN_FULL_SUB, F_SM, C_SUB, 14, 58);

  // 右侧人像：圆角卡 + 强调色描边，小人居中显示（3 倍像素 = 288x360 太大，用 2 倍）
  // 不再画人像盘：容器透明，只放小人（视野更大，也不挡背景）
  g_face_frame = box(p, 201, 128, 196, 246, 0x000000, LV_OPA_TRANSP, 0, 0);
  lv_obj_set_style_border_width(g_face_frame, 0, 0);
  lv_obj_add_flag(g_face_frame, LV_OBJ_FLAG_CLICKABLE);
  lv_obj_add_event_cb(
      g_face_frame,
      [](lv_event_t *) { act_random(); },
      LV_EVENT_CLICKED, nullptr);

  g_face_chibi.img = lv_image_create(g_face_frame);
  lv_obj_remove_style_all(g_face_chibi.img);
  lv_image_set_src(g_face_chibi.img, &g_face_chibi.dsc);
  lv_obj_set_size(g_face_chibi.img, g_face_chibi.w, g_face_chibi.h);
  lv_obj_center(g_face_chibi.img);
  lv_obj_add_flag(g_face_chibi.img, LV_OBJ_FLAG_CLICKABLE);
  lv_obj_add_event_cb(
      g_face_chibi.img,
      [](lv_event_t *) {
        set_expr(EXPR_HAPPY);
        // 开机不弹皮肤名 toast（会压住名字标签）
        m.expr = EXPR_HAPPY;
      },
      LV_EVENT_CLICKED, nullptr);

  g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 201, 380);
  lv_obj_set_width(g_lbl_skin_name, 196);
  lv_obj_set_style_text_align(g_lbl_skin_name, LV_TEXT_ALIGN_CENTER, 0);

  // 未读角标（事件卡右上角）
  g_unread_badge = box(p, MARGIN + 118, 326, 30, 20, 0xD0402A, LV_OPA_COVER, 10, 0xD0402A);
  lv_obj_add_flag(g_unread_badge, LV_OBJ_FLAG_HIDDEN);
  g_unread_lbl = text(g_unread_badge, "0", F_SM, C_TEXT, 0, 0);
  lv_obj_center(g_unread_lbl);

  // 底部语音按钮已删除（音频通路放弃）
}

void build_settings() {
  g_settings = box(g_scr, 0, 0, W, H, 0x0B0A12, LV_OPA_COVER, 0, 0);
  lv_obj_add_flag(g_settings, LV_OBJ_FLAG_HIDDEN);
  text(g_settings, T_SETTINGS, F_CN, C_TEXT, MARGIN, 56);

  static const char *rows[] = {T_WIFI, T_WIFI, T_BRIGHTNESS, T_STEPS, T_POWER_ROW, T_ABOUT, T_CLOSE_ROW};
  const int nrow = (int)(sizeof(rows) / sizeof(rows[0]));
  for (int i = 0; i < nrow; i++) {
    lv_obj_t *r = box(g_settings, MARGIN, 88 + i * 46, W - MARGIN * 2, 40, C_CARD, LV_OPA_60, 12, C_CARD_EDGE);
    text(r, rows[i], F_CN, C_TEXT, 14, 10);
    g_settings_val[i] = text(r, "--", F_CN, C_SUB, W - MARGIN * 2 - 96, 10);

    if (i == R_STEPS) {
      lv_obj_add_flag(r, LV_OBJ_FLAG_CLICKABLE);
      lv_obj_add_event_cb(
          r,
          [](lv_event_t *) {
            hw::steps_zero();
            toast(T_STEPS_ZERO);
            refresh_settings();
          },
          LV_EVENT_CLICKED, nullptr);
    }
    if (i == R_CLOSE) {
      lv_obj_add_flag(r, LV_OBJ_FLAG_CLICKABLE);
      lv_obj_add_event_cb(
          r,
          [](lv_event_t *) { open_settings(false); },
          LV_EVENT_CLICKED, nullptr);
    }
    if (i == R_POWER) {
      lv_obj_add_flag(r, LV_OBJ_FLAG_CLICKABLE);
      lv_obj_add_event_cb(
          r,
          [](lv_event_t *) {
            power_save_toggle();
            g_power_on = power_save_on();
            refresh_settings();
          },
          LV_EVENT_CLICKED, nullptr);
    }
  }
  text(g_settings, T_POWER_OFF, F_CN, C_WARN, MARGIN, 88 + nrow * 46 + 6);

  // 自检层
  g_selftest = box(g_scr, 0, 0, W, H, 0x0B0A12, LV_OPA_COVER, 0, 0);
  lv_obj_add_flag(g_selftest, LV_OBJ_FLAG_HIDDEN);
  lv_obj_add_flag(g_selftest, LV_OBJ_FLAG_HIDDEN);
  text(g_selftest, T_SELFTEST, F_CN, C_TEXT, MARGIN, 56);
  const char *items[8] = {T_LCD, T_TP, T_PMU, T_RTC, T_IMU, T_SD, T_AUDIO, T_BLE};
  for (int i = 0; i < 8; i++) {
    lv_obj_t *r = box(g_selftest, MARGIN, 96 + i * 42, W - MARGIN * 2, 34, C_CARD, LV_OPA_60, 10, C_CARD_EDGE);
    text(r, items[i], F_CN, C_TEXT, 12, 8);
    g_selftest_lbl[i] = text(r, T_LOADING, F_CN, C_SUB, W - MARGIN * 2 - 76, 8);
  }

  // Toast
  g_toast = box(g_scr, 66, H - 128, W - 132, 34, 0x000000, LV_OPA_60, 17, 0);
  lv_obj_add_flag(g_toast, LV_OBJ_FLAG_HIDDEN);
  lv_obj_add_flag(g_toast, LV_OBJ_FLAG_HIDDEN);
  lv_obj_t *t = text(g_toast, "", F_CN, C_TEXT, 0, 0);
  lv_obj_set_width(t, W - 132);
  lv_obj_set_style_text_align(t, LV_TEXT_ALIGN_CENTER, 0);
  lv_obj_center(t);
}

// ---------- 刷新 ----------
void build_resin() {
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
  text(p, T_EVENTS, F_CN, C_TEXT, MARGIN + 6, 62);
  text(p, T_ALL, F_SM, C_SUB, W - MARGIN - 40, 64);

  for (int i = 0; i < 5; i++) {
    g_event_card[i] = box(p, MARGIN, 92 + i * 74, W - MARGIN * 2, 66, C_CARD, LV_OPA_60, 16, C_CARD_EDGE);
    g_event_row[i] = text(g_event_card[i], T_NO_MORE, F_CN, C_TEXT, 16, 8);
    g_event_time[i] = text(g_event_card[i], "", F_SM, C_DIM, 16, 32);
  }
}

static const char *names_txt[SKIN_COUNT] = {
    T_SKIN_YUSHENG, T_SKIN_BISHI,   T_SKIN_SIZHI,   T_SKIN_SISHENG, T_SKIN_ELY1,
    T_SKIN_ELY2,    T_SKIN_ELY3,    T_SKIN_ELY4,    T_SKIN_ELY5,    T_SKIN_ELY6};

void build_skins() {
  lv_obj_t *p = g_page[PAGE_SKIN];
  text(p, T_SKIN_PAGE, F_CN, C_TEXT, MARGIN + 6, 62);
  text(p, T_LONG_PRESS, F_SM, C_SUB, W - MARGIN - 74, 64);

  for (int i = 0; i < SKIN_COUNT; i++) {
    const int cx = MARGIN + (i % 4) * 94;
    const int cy = 92 + (i / 4) * 114;
    g_skin_card[i] = box(p, cx, cy, 88, 106, C_CARD, LV_OPA_60, 14, C_CARD_EDGE);
    g_skin_chibi[i].img = lv_image_create(g_skin_card[i]);
    lv_obj_remove_style_all(g_skin_chibi[i].img);
    lv_obj_set_pos(g_skin_chibi[i].img, 16, 2);
    lv_image_set_src(g_skin_chibi[i].img, &g_skin_chibi[i].dsc);
    lv_obj_set_size(g_skin_chibi[i].img, g_skin_chibi[i].w, g_skin_chibi[i].h);
    g_skin_lbl[i] = text(g_skin_card[i], names_txt[i], F_SM, C_SUB, 0, 70);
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
  g_toast_lbl = text(g_toast, "", F_SM, C_TEXT, 15, 9);
  lv_obj_set_width(g_toast_lbl, W - 132);
  lv_obj_set_style_text_align(g_toast_lbl, LV_TEXT_ALIGN_CENTER, 0);
}

void refresh_time() {
  static int lh = -1, lm = -1, lmday = -1, lday = -1, lmon = -1;
  if (m.time_valid ? (m.time.hour == lh && m.time.minute == lm && m.time.day == lday &&
                      m.time.month == lmon)
                   : (lh == 99)) {
    return;
  }
  lh = m.time_valid ? m.time.hour : 99;
  lm = m.time.minute;
  lday = m.time.day;
  lmon = m.time.month;
  char buf[32];
  if (m.time_valid) {
    snprintf(buf, sizeof(buf), "%02d:%02d", m.time.hour, m.time.minute);
  } else {
    snprintf(buf, sizeof(buf), "--:--");
  }
  lv_label_set_text(g_lbl_time, buf);

  if (m.time_valid) {
    const char *wk = T_WEEK;
    int w = m.time.week % 7;
    char ch[4] = {0};
    // T_WEEK 是 UTF-8 七天串，按 3 字节取一个汉字
    int idx = w * 3;
    if (idx + 2 < (int)strlen(wk)) {
      ch[0] = wk[idx];
      ch[1] = wk[idx + 1];
      ch[2] = wk[idx + 2];
    }
    snprintf(buf, sizeof(buf), "%d月%d日 周%s", m.time.month, m.time.day, ch);
  } else {
    snprintf(buf, sizeof(buf), "%s", T_TIME_UNSET);
  }
  lv_label_set_text(g_lbl_date, buf);
}

void refresh_battery() {
  static int lb = -999;
  static bool lchg = false, lble = false, lwifi = false, lbledot = false, lwifidot = false;
  static bool lalarm = false;
  if (m.battery == lb && m.charging == lchg && m.ble_conn == lble && m.wifi_conn == lwifi &&
      (m.ble_conn || m.ble_on) == lbledot && (m.wifi_conn || m.wifi_on) == lwifidot &&
      m.alarm_on == lalarm) {
    return;
  }
  lb = m.battery;
  lchg = m.charging;
  lble = m.ble_conn;
  lwifi = m.wifi_conn;
  lbledot = (m.ble_conn || m.ble_on);
  lwifidot = (m.wifi_conn || m.wifi_on);
  lalarm = m.alarm_on;
  if (m.alarm_on) lv_obj_clear_flag(g_ic_alarm, LV_OBJ_FLAG_HIDDEN);
  else lv_obj_add_flag(g_ic_alarm, LV_OBJ_FLAG_HIDDEN);
  char buf[16];
  if (m.battery < 0) {
    snprintf(buf, sizeof(buf), "--%%");
    lv_bar_set_value(g_bar_batt, 0, LV_ANIM_OFF);
  } else {
    snprintf(buf, sizeof(buf), "%d%%", m.battery);
    lv_bar_set_value(g_bar_batt, m.battery, LV_ANIM_OFF);
    lv_obj_set_style_bg_color(g_bar_batt, lv_color_hex(m.battery < 20 ? C_WARN : C_OK),
                              LV_PART_INDICATOR);
  }
  lv_label_set_text(g_lbl_batt, buf);

  if (g_dot_ble) lv_obj_set_style_bg_color(g_dot_ble, lv_color_hex(m.ble_conn ? C_OK : (m.ble_on ? 0x8E86A8 : 0x3A3350)), 0);
  lv_obj_set_style_bg_color(g_dot_wifi, lv_color_hex(m.wifi_conn ? C_OK : (m.wifi_on ? 0x8E86A8 : 0x3A3350)), 0);
}

void notify_refresh() {
  if (!g_unread_badge || !g_unread_lbl) return;
  if (m.unread == 0) {
    lv_obj_add_flag(g_unread_badge, LV_OBJ_FLAG_HIDDEN);
  } else {
    char b[8];
    snprintf(b, sizeof(b), "%u", (unsigned)m.unread);
    lv_label_set_text(g_unread_lbl, b);
    lv_obj_remove_flag(g_unread_badge, LV_OBJ_FLAG_HIDDEN);
  }
}

void refresh_face() {
  static int lresin = -1, lmax = -1, ldaily = -1, lfullin = -1, lskin = -1, lexpr = -1;
  static int lstate = -1, levts = -1;
  const int state = m.ble_conn ? 2 : (m.wifi_conn ? 1 : 0);
  if (m.resin == lresin && m.resin_max == lmax && m.daily_done == ldaily &&
      m.resin_full_in == lfullin && m.skin == lskin && m.expr == lexpr && state == lstate &&
      m.event_count == levts) {
    return;
  }
  lresin = m.resin;
  lmax = m.resin_max;
  ldaily = m.daily_done;
  lfullin = m.resin_full_in;
  lskin = m.skin;
  lexpr = m.expr;
  lstate = state;
  levts = m.event_count;
  char buf[48];
  snprintf(buf, sizeof(buf), "%d / %d", m.resin, m.resin_max);
  lv_label_set_text(g_lbl_resin, buf);
  lv_bar_set_value(g_bar_resin, m.resin_max ? (m.resin * 100 / m.resin_max) : 0, LV_ANIM_OFF);
  lv_obj_set_style_bg_color(g_bar_resin, lv_color_hex(m.resin >= m.resin_max ? C_WARN : accent()),
                            LV_PART_INDICATOR);

  if (m.resin >= m.resin_max) {
    lv_label_set_text(g_lbl_resin_sub, T_FULL);
  } else {
    snprintf(buf, sizeof(buf), "%d分后满", (m.resin_full_in + 59) / 60);
    lv_label_set_text(g_lbl_resin_sub, buf);
  }

  snprintf(buf, sizeof(buf), "%d/%d", m.daily_done, m.daily_max);
  lv_label_set_text(g_lbl_daily, buf);
  for (int i = 0; i < 4; i++) {
    lv_obj_set_style_bg_color(g_dots_daily[i], lv_color_hex(i < m.daily_done ? C_OK : 0x3A3350), 0);
  }

  lv_label_set_text(g_lbl_state, m.ble_conn ? T_ONLINE : (m.wifi_conn ? T_ONLINE : T_OFFLINE));

  const char *names[SKIN_COUNT] = {T_SKIN_YUSHENG, T_SKIN_BISHI, T_SKIN_SIZHI,
                                   T_SKIN_SISHENG, T_SKIN_ELY1,  T_SKIN_ELY2,
                                   T_SKIN_ELY3,    T_SKIN_ELY4,  T_SKIN_ELY5,
                                   T_SKIN_ELY6};
  lv_label_set_text(g_lbl_skin_name, names[m.skin % SKIN_COUNT]);
  chibi_decode(g_face_chibi, m.skin, m.expr);

  if (m.event_count > 0) {
    lv_label_set_text(g_lbl_ev_head, m.events[0].text);
    uint32_t age = (millis() - m.events[0].ts) / 1000;
    if (age < 60) {
      lv_label_set_text(g_lbl_ev_body, T_JUST_NOW);
    } else {
      snprintf(buf, sizeof(buf), "%u分钟前", (unsigned)(age / 60));
      lv_label_set_text(g_lbl_ev_body, buf);
    }
    lv_label_set_text(g_lbl_ev_sub, T_RESIN_FULL_SUB);
  }
}

void refresh_resin() {
  char buf[48];
  snprintf(buf, sizeof(buf), "%d", m.resin);
  lv_label_set_text(g_resin_big, buf);
  lv_bar_set_value(g_resin_bar, m.resin_max ? (m.resin * 100 / m.resin_max) : 0, LV_ANIM_OFF);
  if (m.resin >= m.resin_max) {
    lv_label_set_text(g_resin_sub, T_RESIN_FULL);
  } else {
    snprintf(buf, sizeof(buf), "%d分后 满", (m.resin_full_in + 59) / 60);
    lv_label_set_text(g_resin_sub, buf);
  }
  snprintf(buf, sizeof(buf), "%d / %d", m.daily_done, m.daily_max);
  lv_label_set_text(g_daily_cnt, buf);

  for (int i = 0; i < 3; i++) {
    if (i < m.event_count) {
      lv_label_set_text(g_log_row[i], m.events[i].text);
    } else {
      lv_label_set_text(g_log_row[i], "");
    }
  }
}

void refresh_events() {
  if (m.event_count == 0) {
    for (int i = 0; i < 5; i++) {
      if (i == 0) {
        lv_obj_remove_flag(g_event_card[0], LV_OBJ_FLAG_HIDDEN);
        lv_label_set_text(g_event_row[0], T_NO_EVENT);
        lv_obj_set_style_text_color(g_event_row[0], lv_color_hex(C_SUB), 0);
        lv_obj_set_pos(g_event_row[0], 16, 16);
        lv_label_set_text(g_event_time[0], "下拉刷新");
        lv_obj_set_pos(g_event_time[0], 16, 38);
      } else {
        lv_obj_remove_flag(g_event_card[i], LV_OBJ_FLAG_HIDDEN);
        lv_label_set_text(g_event_row[i], T_NO_MORE);
        lv_obj_set_style_text_color(g_event_row[i], lv_color_hex(C_DIM), 0);
        lv_obj_set_pos(g_event_row[i], 16, 20);
        lv_label_set_text(g_event_time[i], "");
      }
    }
    return;
  }
  for (int i = 0; i < 5; i++) {
    if (i < m.event_count) {
      uint32_t age = (millis() - m.events[i].ts) / 1000;
      lv_obj_remove_flag(g_event_card[i], LV_OBJ_FLAG_HIDDEN);
      lv_label_set_text(g_event_row[i], m.events[i].text);
      lv_obj_set_style_text_color(g_event_row[i], lv_color_hex(C_TEXT), 0);
      lv_obj_set_pos(g_event_row[i], 16, 8);
      lv_obj_set_pos(g_event_time[i], 16, 32);
      if (age < 60) {
        lv_label_set_text(g_event_time[i], T_JUST_NOW);
      } else if (age < 3600) {
        lv_label_set_text_fmt(g_event_time[i], "%u分钟前", (unsigned)(age / 60));
      } else {
        lv_label_set_text_fmt(g_event_time[i], "%u小时前", (unsigned)(age / 3600));
      }
    } else {
      lv_obj_remove_flag(g_event_card[i], LV_OBJ_FLAG_HIDDEN);
      lv_label_set_text(g_event_row[i], T_NO_MORE);
      lv_obj_set_style_text_color(g_event_row[i], lv_color_hex(C_DIM), 0);
      lv_obj_set_pos(g_event_row[i], 16, 16);
      lv_label_set_text(g_event_time[i], "");
    }
  }
}


static const uint8_t ALARM_PRESET[][2] = {{6, 30}, {7, 0}, {7, 30}, {8, 0}, {9, 0}, {12, 0}, {18, 0}, {22, 30}};
static const int ALARM_N = (int)(sizeof(ALARM_PRESET) / sizeof(ALARM_PRESET[0]));

void alarm_off() {
  m.alarm_on = false;
  refresh_settings();
  toast("闹钟已关闭");
}

void alarm_cycle() {
  if (!m.alarm_on) {
    m.alarm_h = ALARM_PRESET[0][0];
    m.alarm_m = ALARM_PRESET[0][1];
    m.alarm_on = true;
  } else {
    int idx = 0;
    for (int i = 0; i < ALARM_N; i++) {
      if (ALARM_PRESET[i][0] == m.alarm_h && ALARM_PRESET[i][1] == m.alarm_m) idx = i;
    }
    idx = (idx + 1) % (ALARM_N + 1);  // 最后一个是"关"
    if (idx == ALARM_N) {
      m.alarm_on = false;
    } else {
      m.alarm_h = ALARM_PRESET[idx][0];
      m.alarm_m = ALARM_PRESET[idx][1];
    }
  }
  refresh_settings();
  char b[32];
}

void refresh_settings() {
  char b[24];
  lv_label_set_text(g_settings_val[R_BLE], m.ble_conn ? T_CONNECTED : T_READY);
  lv_label_set_text(g_settings_val[R_WIFI], m.wifi_conn ? T_CONNECTED : T_OFF_LABEL);
  snprintf(b, sizeof(b), "%u%%", (unsigned)m.bright_pct);
  lv_label_set_text(g_settings_val[R_BRIGHT], b);
  snprintf(b, sizeof(b), "%u%%", (unsigned)m.volume);
  snprintf(b, sizeof(b), "%u 步", (unsigned)m.steps);
  lv_label_set_text(g_settings_val[R_STEPS], b);
  lv_label_set_text(g_settings_val[R_POWER], g_power_on ? T_ON_LABEL : T_OFF_LABEL2);
  lv_label_set_text(g_settings_val[R_CLOSE], "");
  lv_label_set_text(g_settings_val[R_ABOUT], "v2.0");
}

// ---------------------------------------------------------------- 闹钟页 ---
static lv_obj_t *g_alarm_time = nullptr;
static lv_obj_t *g_alarm_state = nullptr;

static void refresh_alarm() {
  if (!g_alarm_time) return;
  char buf[8];
  snprintf(buf, sizeof(buf), "%02u:%02u", (unsigned)m.alarm_h, (unsigned)m.alarm_m);
  lv_label_set_text(g_alarm_time, buf);
  lv_obj_set_style_text_color(g_alarm_time, lv_color_hex(m.alarm_on ? accent() : C_TEXT), 0);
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
}

static void build_alarm() {
  lv_obj_t *p = g_page[PAGE_ALARM];
  text(p, T_ALARM_PAGE, F_CN, C_TEXT, MARGIN, 56);

  g_alarm_time = text(p, "07:30", F_XL, C_TEXT, 0, 88);
  lv_obj_set_width(g_alarm_time, W);
  lv_obj_set_style_text_align(g_alarm_time, LV_TEXT_ALIGN_CENTER, 0);

  g_alarm_state = text(p, T_OFF_LABEL, F_CN, C_DIM, 0, 152);
  lv_obj_set_width(g_alarm_state, W);
  lv_obj_set_style_text_align(g_alarm_state, LV_TEXT_ALIGN_CENTER, 0);

  struct Btn { const char *label; int dh; int dm; int x; int y; };
  const int BW = (W - MARGIN * 2 - 16) / 2;  // 171
  const Btn btns[4] = {
      {"- 时", -1, 0, MARGIN, 190},
      {"+ 时", 1, 0, MARGIN + BW + 16, 190},
      {"- 分", 0, -1, MARGIN, 268},
      {"+ 分", 0, 1, MARGIN + BW + 16, 268},
  };
  for (int i = 0; i < 4; i++) {
    lv_obj_t *b = box(p, btns[i].x, btns[i].y, BW, 68, C_CARD, LV_OPA_60, 20, C_CARD_EDGE);
    lv_obj_t *t = text(b, btns[i].label, F_CN, C_TEXT, 0, 0);
    lv_obj_center(t);
    lv_obj_add_flag(b, LV_OBJ_FLAG_CLICKABLE);
    const int dh = btns[i].dh, dm = btns[i].dm;
    lv_obj_add_event_cb(b, [](lv_event_t *e) {
      const intptr_t v = (intptr_t)lv_event_get_user_data(e);
      alarm_step((int)(v / 10), (int)(v % 10));
    }, LV_EVENT_CLICKED, (void *)(intptr_t)(btns[i].dh > 0 ? 10 : (btns[i].dh < 0 ? -10 : (btns[i].dm > 0 ? 1 : -1))));
  }

  lv_obj_t *tg = box(p, MARGIN, 348, W - MARGIN * 2, 58, C_CARD, LV_OPA_60, 22, accent());
  lv_obj_t *tt = text(tg, "开 / 关", F_CN, C_TEXT, 0, 0);
  lv_obj_center(tt);
  lv_obj_add_flag(tg, LV_OBJ_FLAG_CLICKABLE);
  lv_obj_add_event_cb(tg, [](lv_event_t *) {
    m.alarm_on = !m.alarm_on;
    if (!m.alarm_on) m.alarm_fire = false;
    refresh_alarm();
  }, LV_EVENT_CLICKED, nullptr);

  text(p, T_ALARM_SET "：点时/分按钮加减，开关键切换", F_SM, C_DIM, MARGIN, 414);
}

void refresh_skins() {
  for (int i = 0; i < SKIN_COUNT; i++) {
    chibi_decode(g_skin_chibi[i], i, EXPR_IDLE);
    lv_obj_set_style_border_width(g_skin_card[i], i == m.skin ? 2 : 1, 0);
    lv_obj_set_style_border_color(g_skin_card[i],
                                  lv_color_hex(i == m.skin ? ACCENT[i] : C_CARD_EDGE), 0);
    lv_obj_set_style_border_opa(g_skin_card[i], i == m.skin ? LV_OPA_COVER : LV_OPA_40, 0);
    lv_obj_set_style_text_color(g_skin_lbl[i], lv_color_hex(i == m.skin ? C_TEXT : C_SUB), 0);
  }
}

void refresh_accent() {
  if (g_bg_tint) {
    lv_obj_set_style_bg_color(g_bg_tint, lv_color_hex(accent()), 0);
    lv_obj_set_style_bg_grad_color(g_bg_tint, lv_color_hex(0x05040A), 0);
    // 四套皮肤给不同浓度：愈生佑翎最淡，死之律者最重
    static const lv_opa_t tint_opa[SKIN_COUNT] = {
        LV_OPA_50, LV_OPA_50, LV_OPA_50, LV_OPA_50, LV_OPA_50,
        LV_OPA_50, LV_OPA_50, LV_OPA_50, LV_OPA_50, LV_OPA_50};
    lv_obj_set_style_bg_opa(g_bg_tint, tint_opa[m.skin % SKIN_COUNT], 0);
  }
  if (g_face_frame) {
    lv_obj_set_style_border_color(g_face_frame, lv_color_hex(accent()), 0);
  }
  if (g_mic_ring) {
    lv_obj_set_style_border_color(g_mic_ring, lv_color_hex(accent()), 0);
    lv_obj_set_style_bg_color(g_mic_ring, lv_color_hex(accent()), 0);
  }
  // 强调色跟随皮肤：底部按钮、进度条等
}

}  // namespace

// ---------- 对外接口 ----------
void init() {
  g_scr = lv_screen_active();
  lv_obj_remove_style_all(g_scr);
  set_bg_gradient(g_scr, C_BG_TOP, C_BG_BOT);

  // 背景图层：整屏一张 RGB565，页面本身是透明的，直接叠在上面
  {
    static lv_image_dsc_t bgs;
    bgs.header.magic = LV_IMAGE_HEADER_MAGIC;
    bgs.header.cf = LV_COLOR_FORMAT_RGB565;
    bgs.header.w = BG_DEFAULT_W;
    bgs.header.h = BG_DEFAULT_H;
    bgs.header.stride = BG_DEFAULT_W * 2;
    bgs.data = BG_DEFAULT_RGB565;
    bgs.data_size = sizeof(BG_DEFAULT_RGB565);
    g_bg_img = lv_image_create(g_scr);
    lv_image_set_src(g_bg_img, &bgs);
    lv_obj_set_pos(g_bg_img, 0, 0);
    lv_obj_remove_flag(g_bg_img, LV_OBJ_FLAG_SCROLLABLE);

    // 皮肤色调层：上浓下淡的渐变，叠在背景图上（在压罩之下）
    g_bg_tint = lv_obj_create(g_scr);
    lv_obj_remove_style_all(g_bg_tint);
    lv_obj_set_pos(g_bg_tint, 0, 0);
    lv_obj_set_size(g_bg_tint, W, H);
    lv_obj_set_style_bg_opa(g_bg_tint, LV_OPA_50, 0);
    lv_obj_set_style_bg_color(g_bg_tint, lv_color_hex(ACCENT[0]), 0);
    lv_obj_set_style_bg_grad_color(g_bg_tint, lv_color_hex(0x000000), 0);
    lv_obj_set_style_bg_grad_dir(g_bg_tint, LV_GRAD_DIR_VER, 0);
    lv_obj_remove_flag(g_bg_tint, LV_OBJ_FLAG_CLICKABLE);

    g_bg_veil = lv_obj_create(g_scr);
    lv_obj_remove_style_all(g_bg_veil);
    lv_obj_set_pos(g_bg_veil, 0, 0);
    lv_obj_set_size(g_bg_veil, W, H);
    lv_obj_set_style_bg_color(g_bg_veil, lv_color_hex(0x000000), 0);
    lv_obj_set_style_bg_opa(g_bg_veil, LV_OPA_60, 0);
    lv_obj_remove_flag(g_bg_veil, LV_OBJ_FLAG_CLICKABLE);
  }

  for (int i = 0; i < PAGE_COUNT; i++) {
    g_page[i] = lv_obj_create(g_scr);
    lv_obj_remove_style_all(g_page[i]);
    lv_obj_set_pos(g_page[i], 0, 0);
    lv_obj_set_size(g_page[i], W, H);
    lv_obj_set_style_bg_opa(g_page[i], LV_OPA_TRANSP, 0);
    lv_obj_add_flag(g_page[i], LV_OBJ_FLAG_HIDDEN);
  }

  chibi_alloc(g_face_chibi, 196, 246);
  for (int i = 0; i < SKIN_COUNT; i++) chibi_alloc(g_skin_chibi[i], 56, 70);

  build_statusbar();
  build_face();
  build_resin();
  build_events();
  build_skins();
  build_alarm();
  build_settings();
  build_overlays();

  set_page(PAGE_FACE);
  refresh_time();
  refresh_battery();

  // SNTP 同步：WiFi 上电后把系统时间写进 RTC（开机时 RTC 可能是 2000 年）
  static bool ntp_done = false;
  if (!ntp_done && m.wifi_conn) {
    time_t nowt = time(nullptr);
    if (nowt > 1700000000) {
      struct tm tmv;
      localtime_r(&nowt, &tmv);
      hw::Time tt{};
      tt.year = tmv.tm_year + 1900;
      tt.month = tmv.tm_mon + 1;
      tt.day = tmv.tm_mday;
      tt.hour = tmv.tm_hour;
      tt.minute = tmv.tm_min;
      tt.second = tmv.tm_sec;
      hw::rtc_set(tt);
      ntp_done = true;
      Serial.printf("[rtc] SNTP 同步 -> %04d-%02d-%02d %02d:%02d\n",
                    tt.year, tt.month, tt.day, tt.hour, tt.minute);
    }
  }

  refresh_face();
  refresh_resin();
  refresh_events();
  refresh_skins();
}

void tick() {
  static uint32_t last = 0;
  uint32_t now = millis();
  if (now - last < 200) return;
  last = now;

  refresh_battery();

  // 闹钟：每拍比一次，命中就置 alarm_fire 让 main 去亮屏 + 响铃
  if (m.alarm_on && m.time_valid && m.time.hour == m.alarm_h && m.time.minute == m.alarm_m) {
    static int last_fire_min = -1;
    const int cur = m.time.hour * 60 + m.time.minute;
    if (last_fire_min != cur) {
      last_fire_min = cur;
      m.alarm_fire = true;
      m.alarm_on = false;
      toast(T_ALARM_RING);
      set_expr(EXPR_HAPPY);
    }
  }

  refresh_time();
  refresh_battery();

  switch (m.page) {
    case PAGE_FACE: refresh_face(); break;
    case PAGE_RESIN: refresh_resin(); break;
    case PAGE_EVENT: refresh_events(); break;
    case PAGE_SKIN: refresh_skins(); break;
    default: break;
  }

  // --- 小人动作：呼吸 + 眨眼（只在表盘亮屏时跑） ---
  if (g_face_chibi.img && m.page == PAGE_FACE && !m.aod) {
    uint32_t now = millis();
    if ((int32_t)(now - g_breath_next) >= 0) {
      g_breath_off = g_breath_off ? 0 : 2;
      g_breath_next = now + 620;
      lv_obj_set_style_translate_y(g_face_chibi.img, g_breath_off, 0);
      Serial.printf("[anim] breath off=%d\n", g_breath_off);
    }
    if (g_blink_until && (int32_t)(now - g_blink_until) >= 0) {
      g_blink_until = 0;
      set_expr(EXPR_IDLE);
    }
    if (!g_blink_until && (int32_t)(now - g_blink_next) >= 0) {
      if (m.expr == EXPR_IDLE) {
        set_expr(EXPR_BLINK);
        g_expr_until = 0;  // 眨眼自己管回归，别走 2.5s 的通用回退
        g_blink_until = now + 140;
      }
      g_blink_next = now + 3600 + (esp_random() % 1400);
    }
  }

  if (g_expr_until && (int32_t)(millis() - g_expr_until) >= 0) {
    g_expr_until = 0;
    set_expr(EXPR_IDLE);
  }
  if (g_toast && g_toast_until && (int32_t)(lv_tick_get() - g_toast_until) >= 0) {
    lv_obj_add_flag(g_toast, LV_OBJ_FLAG_HIDDEN);
    g_toast_until = 0;
  }
}

void set_page(int p) {
  if (p < 0 || p >= PAGE_COUNT) return;
  g_breath_next = millis() + 400;
  g_blink_next = millis() + 2500;
  const int prev = m.page;
  m.page = p;
  for (int i = 0; i < PAGE_COUNT; i++) {
    if (i == p) {
      lv_obj_remove_flag(g_page[i], LV_OBJ_FLAG_HIDDEN);
    } else {
      lv_obj_add_flag(g_page[i], LV_OBJ_FLAG_HIDDEN);
    }
  }
  // 滑入动画：从切换方向偏 28px 的位置滑进来，200ms 归位
  if (p != prev) {
    lv_obj_t *np = g_page[p];
    const int dir = (p == (prev + 1) % PAGE_COUNT) ? 1 : -1;
    lv_obj_set_style_translate_x(np, dir * 28, 0);
    lv_obj_set_style_opa(np, LV_OPA_40, 0);
    lv_anim_t a;
    lv_anim_init(&a);
    lv_anim_set_var(&a, np);
    lv_anim_set_time(&a, 200);
    lv_anim_set_exec_cb(&a, [](void *obj, int32_t v) {
      lv_obj_set_style_translate_x((lv_obj_t *)obj, v, 0);
    });
    lv_anim_set_values(&a, dir * 28, 0);
    lv_anim_start(&a);

    lv_anim_t b;
    lv_anim_init(&b);
    lv_anim_set_var(&b, np);
    lv_anim_set_time(&b, 200);
    lv_anim_set_exec_cb(&b, [](void *obj, int32_t v) {
      lv_obj_set_style_opa((lv_obj_t *)obj, (lv_opa_t)v, 0);
    });
    lv_anim_set_values(&b, LV_OPA_40, LV_OPA_COVER);
    lv_anim_start(&b);
  }

  if (p == PAGE_EVENT) {
    m.unread = 0;
    notify_refresh();
  }
  if (p == PAGE_SKIN) refresh_skins();
  if (p == PAGE_ALARM) refresh_alarm();
}

void on_swipe(int dx, int dy) {
  if (m.settings_open || m.selftest_open) return;
  if (dx <= -50) {
    set_page((m.page + 1) % PAGE_COUNT);
  } else if (dx >= 50) {
    set_page((m.page + PAGE_COUNT - 1) % PAGE_COUNT);
  } else if (dy >= 50 && m.page != PAGE_FACE) {
    set_page(PAGE_FACE);          // 下滑回表盘
  } else if (dy <= -50 && m.page != PAGE_EVENT) {
    set_page(PAGE_EVENT);         // 上滑看事件
  }
}

void set_skin(int s) {
  if (s < 0 || s >= SKIN_COUNT) return;
  m.skin = s;
  m.expr = EXPR_HAPPY;
  refresh_accent();
  refresh_face();
  refresh_skins();
  // 皮肤名已显示在表盘/皮肤页上，不再弹 toast（会和名字标签重叠）
}

void reload_skins() {
  // 把缓存标记打掉，下一帧强制重新解码（chibi_decode 里 skin/expr 相同就跳过）
  g_face_chibi.skin = -1;
  g_face_chibi.expr = -1;
  for (int i = 0; i < SKIN_COUNT; i++) {
    g_skin_chibi[i].skin = -1;
    g_skin_chibi[i].expr = -1;
  }
  refresh_face();
  refresh_skins();
  Serial.printf("[skin] 皮肤已重载（%s）\n", skinpack::ready() ? "SD 包" : "内嵌");
}

void set_expr(int e) {
  m.expr = e % EXPR_COUNT;
  // happy/blink/think 这类临时表情 2.5 秒后自己回 idle；listening 保持到松手
  if (m.expr == EXPR_IDLE || m.expr == EXPR_LISTEN) {
    g_expr_until = 0;
  } else {
    g_expr_until = millis() + 2500;
  }
  chibi_decode(g_face_chibi, m.skin, m.expr);
}

void toast(const char *s) {
  if (!g_toast) return;
  lv_obj_t *t = lv_obj_get_child(g_toast, 0);
  if (t) lv_label_set_text(t, s);
  lv_obj_remove_flag(g_toast, LV_OBJ_FLAG_HIDDEN);
  lv_obj_move_foreground(g_toast);
  g_toast_until = lv_tick_get() + 1400;
}

void open_settings(bool on) {
  m.settings_open = on;
  if (!g_settings) return;
  if (on) {
    lv_obj_remove_flag(g_settings, LV_OBJ_FLAG_HIDDEN);
    lv_obj_move_foreground(g_settings);
  } else {
    lv_obj_add_flag(g_settings, LV_OBJ_FLAG_HIDDEN);
  }
  if (on) refresh_settings();
  if (on) refresh_face();
}

void open_selftest(bool on) {
  m.selftest_open = on;
  if (!g_selftest) return;
  if (!g_selftest) return;
  if (on) {
    lv_obj_remove_flag(g_selftest, LV_OBJ_FLAG_HIDDEN);
    lv_obj_move_foreground(g_selftest);
  } else {
    lv_obj_add_flag(g_selftest, LV_OBJ_FLAG_HIDDEN);
  }
}

void selftest_set(int idx, bool ok) {
  if (idx < 0 || idx >= 8 || !g_selftest_lbl[idx]) return;
  lv_label_set_text(g_selftest_lbl[idx], ok ? T_OK : T_FAIL);
  lv_obj_set_style_text_color(g_selftest_lbl[idx], lv_color_hex(ok ? C_OK : C_WARN), 0);
}

void push_event(const char *text, uint8_t kind) {
  constexpr int N = (int)(sizeof(m.events) / sizeof(m.events[0]));
  for (int i = N - 1; i > 0; i--) m.events[i] = m.events[i - 1];
  snprintf(m.events[0].text, sizeof(m.events[0].text), "%s", text ? text : "");
  m.events[0].kind = kind;
  m.events[0].ts = millis();
  if (m.event_count < N) m.event_count++;
  refresh_face();
  refresh_events();
  refresh_resin();
  set_expr(EXPR_HAPPY);  // 有新事件：笑一下（2.5s 后自己回 idle）

  // 通知：亮屏 + 提示音交给 main；这里只置标志与未读
  m.notify = true;
  snprintf(m.notify_text, sizeof(m.notify_text), "%s", text ? text : "");
  if (m.unread < 99) m.unread++;
  notify_refresh();
}



void settings_tap(int y) {
  const int row = (y - 88) / 46;
  if (y < 88 || row < 0 || row >= R_SET_BATTERY) return;
  if (row == R_CLOSE) {
    open_settings(false);
  } else if (row == R_STEPS) {
    hw::steps_zero();
    toast(T_STEPS_ZERO);
    refresh_settings();
  } else if (row == R_POWER) {
    power_save_toggle();
    g_power_on = power_save_on();
    refresh_settings();
  }
}

void set_power(bool on) {
  g_power_on = on;
  refresh_settings();
}

void set_bright(uint8_t pct) {
  m.bright_pct = pct;
  refresh_settings();
}

void set_volume(uint8_t v) {
  m.volume = v;
  refresh_settings();
}

void set_bg_frame(uint16_t *rgb565) {
  if (!g_bg_img || !rgb565) return;
  static lv_image_dsc_t dsc;
  static bool inited = false;
  if (!inited) {
    memset(&dsc, 0, sizeof(dsc));
    dsc.header.magic = LV_IMAGE_HEADER_MAGIC;
    dsc.header.cf = LV_COLOR_FORMAT_RGB565;
    dsc.header.w = W;
    dsc.header.h = H;
    inited = true;
  }
  dsc.header.stride = W * 2;
  dsc.data = (const uint8_t *)rgb565;
  dsc.data_size = (uint32_t)W * H * 2;
  lv_image_set_src(g_bg_img, &dsc);
  lv_obj_invalidate(g_bg_img);
}

void set_aod(bool on) {
  m.aod = on;
  if (on) set_page(PAGE_FACE);

  if (g_status) {
    if (on) {
      lv_obj_add_flag(g_status, LV_OBJ_FLAG_HIDDEN);
    } else {
      lv_obj_remove_flag(g_status, LV_OBJ_FLAG_HIDDEN);
    }
  }
  if (g_bg_img) {
    if (on) {
      // AOD：纯黑底。AMOLED 黑像素不发光，背景图整屏点亮反而最费电。
      lv_obj_add_flag(g_bg_img, LV_OBJ_FLAG_HIDDEN);
      lv_obj_add_flag(g_bg_tint, LV_OBJ_FLAG_HIDDEN);
      lv_obj_remove_flag(g_bg_veil, LV_OBJ_FLAG_HIDDEN);
      lv_obj_set_style_bg_opa(g_bg_veil, LV_OPA_COVER, 0);
    } else {
      lv_obj_remove_flag(g_bg_img, LV_OBJ_FLAG_HIDDEN);
      lv_obj_remove_flag(g_bg_tint, LV_OBJ_FLAG_HIDDEN);
      lv_obj_remove_flag(g_bg_veil, LV_OBJ_FLAG_HIDDEN);
      lv_obj_set_style_bg_opa(g_bg_veil, LV_OPA_60, 0);
      lv_obj_set_style_bg_opa(g_bg_tint, LV_OPA_40, 0);
      refresh_accent();
    }
  }

  // AOD 只留时间/日期：其余子对象全部隐藏，压低 AMOLED 功耗
  if (!g_page[PAGE_FACE]) return;
  uint32_t n = lv_obj_get_child_count(g_page[PAGE_FACE]);
  for (uint32_t i = 0; i < n; i++) {
    lv_obj_t *c = lv_obj_get_child(g_page[PAGE_FACE], i);
    if (!c || c == g_lbl_time || c == g_lbl_date || c == g_lbl_state) continue;
    if (on) {
      lv_obj_add_flag(c, LV_OBJ_FLAG_HIDDEN);
    } else {
      lv_obj_remove_flag(c, LV_OBJ_FLAG_HIDDEN);
    }
  }
}

}  // namespace ui
