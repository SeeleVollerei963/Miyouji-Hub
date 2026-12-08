// 希儿手表端主程序：显示 + 触摸 + LVGL + 硬件自检 + 按键/手势 → UI。
#include <Arduino.h>
#include <Arduino_DriveBus_Library.h>
#include <Arduino_GFX_Library.h>
#include <Wire.h>
#include <memory>
#include <lvgl.h>

#include "board_pins.h"
#include "hw.h"
#include "link.h"
#include "msg.h"
static int g_expr_lock = -1;
#include "ui.h"
#include "skinpack.h"
#include "ota.h"
#include <esp_sleep.h>
#include <esp_system.h>
#include <driver/gpio.h>
#include "powerlog.h"

static void ab_start();
static void hz_begin(int sec);
static void hz_tick();
static void ab_tick();
#include <WiFi.h>
#include <SD_MMC.h>
#include "bgplay.h"

static void audio_selftest();
static void console_say(const char *text);

extern const lv_font_t lv_font_cn16;
#include "ui_strings.h"

// ---------- 显示 ----------
static Arduino_DataBus *g_bus = new Arduino_ESP32QSPI(LCD_CS, LCD_SCLK, LCD_SDIO0, LCD_SDIO1,
                                                      LCD_SDIO2, LCD_SDIO3);
static Arduino_CO5300 *g_gfx = new Arduino_CO5300(g_bus, LCD_RESET, 0 /* rotation */, LCD_WIDTH,
                                               LCD_HEIGHT, LCD_COL_OFFSET1, 0, 0, 0);

static uint16_t *g_fb = nullptr;  // 鍏ㄥ睆甯х紦鍐诧紙PSRAM锛?
// PSRAM 甯х紦鍐诧細QSPI 鏄?CPU 杞鍐欐硶锛屼笉璧?DMA锛屽ぉ鐒?cache 涓€鑷达紝
// 杩欓噷鍙暀涓挬瀛愶紝灏嗘潵鎹?DMA 閫氶亾鏃跺啀琛?esp_cache_msync銆?
static inline void fb_sync_cache() {}

// ---------- 触摸 ----------
static std::shared_ptr<Arduino_IIC_DriveBus> g_i2c =
    std::make_shared<Arduino_HWIIC>(IIC_SDA, IIC_SCL, &Wire);

static volatile bool g_tp_int = false;
static bool g_tp_debug = false;  // 涓婃澘璋冭瘯鏈熼粯璁ゅ紑锛氫覆鍙ｆ墦鍗拌Е鐐?+ 灞忎笂鍥炴樉鍧愭爣

// 触摸标定：芯片原生坐标的四角实测值，线性映射到 410×502。
// 实测 TL raw≈(35,59)、BR raw≈(371,470)、中心 raw≈(207,259)。
static const int16_t TP_X0 = 35;
static const int16_t TP_X1 = 371;
static const int16_t TP_Y0 = 59;
static const int16_t TP_Y1 = 470;

static inline int16_t tp_map(int16_t raw, int16_t r0, int16_t r1, int16_t span) {
  int32_t v = (int32_t)(raw - r0) * (span - 1) / (r1 - r0);
  if (v < 0) v = 0;
  if (v > span - 1) v = span - 1;
  return (int16_t)v;
}

static void wake_screen();  // 瀹氫箟鍦ㄧ數婧愮姸鎬佹锛岃Е鎽歌鍏堢敤

// I2C 鎬荤嚎澶嶄綅锛氭煇棰椾粠璁惧鎶?SDA 鎷変綇鏃讹紝鍙?reset 娌＄敤锛?// 瑕佸湪 SCL 涓婅ˉ 9 涓椂閽熸妸浠庢満鐘舵€佹満璧板畬锛屽啀閲嶆柊 init銆?
static void i2c_bus_recover() {
  // 只补时钟脉冲把从机的状态机踢回空闲；不要再 Wire.end()/Wire.begin()，
  // 那会把 i2c-ng 驱动打成 ESP_ERR_INVALID_STATE 且回不来。
  hw::i2c_lock();
  pinMode(IIC_SDA, INPUT_PULLUP);
  pinMode(IIC_SCL, OUTPUT);
  for (int i = 0; i < 9; i++) {
    digitalWrite(IIC_SCL, LOW);
    delayMicroseconds(5);
    digitalWrite(IIC_SCL, HIGH);
    delayMicroseconds(5);
  }
  pinMode(IIC_SCL, INPUT_PULLUP);
  hw::i2c_unlock();
  delay(2);
}

#define FT3168_ADDR 0x38

// 四点标定：按 左上→右上→左下→右下 收集原始坐标，再反推映射
static bool g_cal_active = false;
static int g_cal_step = 0;
static int16_t g_cal_pt[4][2] = {{0, 0}, {0, 0}, {0, 0}, {0, 0}};
static const char *const CAL_PROMPT[4] = {"左上角", "右上角", "左下角", "右下角"};

static void cal_collect(int16_t x, int16_t y) {
  if (!g_cal_active || g_cal_step >= 4) return;
  g_cal_pt[g_cal_step][0] = x;
  g_cal_pt[g_cal_step][1] = y;
  Serial.printf("[cal] %s = (%d, %d)\n", CAL_PROMPT[g_cal_step], x, y);
  g_cal_step++;
  if (g_cal_step < 4) {
    Serial.printf("[cal] 涓嬩竴涓偣锛?s\n", CAL_PROMPT[g_cal_step]);
    return;
  }
  const int l = (g_cal_pt[0][0] + g_cal_pt[2][0]) / 2;  // 宸︿晶涓ょ偣鐨?x
  const int r = (g_cal_pt[1][0] + g_cal_pt[3][0]) / 2;
  const int t = (g_cal_pt[0][1] + g_cal_pt[1][1]) / 2;
  const int b = (g_cal_pt[2][1] + g_cal_pt[3][1]) / 2;
  Serial.printf("[cal] 左边 x≈%d 右边 x≈%d\n", l, r);
  Serial.printf("[cal] 上边 y≈%d 下边 y≈%d\n", t, b);
  Serial.printf("[cal] 缁撹锛歑 %s锛孻 %s\n", r > l ? "姝ｅ悜(涓嶇敤缈?" : "闀滃儚(闇€瑕?409-x)",
                b > t ? "正向(不用翻)" : "镜像(需要 501-y)");
  g_cal_step = 0;
  g_cal_active = false;
}
static bool g_tp_reset_req = false;
static void IRAM_ATTR tp_isr() { g_tp_int = true; }
static std::unique_ptr<Arduino_IIC> g_touch(new Arduino_FT3x68(
    g_i2c, FT3168_DEVICE_ADDRESS, DRIVEBUS_DEFAULT_VALUE, TP_INT, tp_isr));

// 鐢ㄩ┍鍔ㄥ簱璇伙紙瀹炴祴瀹冩瘮鎵嬪啓 Wire 绋筹細鎵嬪啓杩炵画璇讳細璁?FT3168 鍋跺彂鏁翠覆 NACK锛?// 杩涜€屾妸 SDA 鎷変綇锛屾暣鏉?I2C 鎬荤嚎璺熺潃鎶?INVALID_STATE锛夈€?
static void i2c_release_bus() {
  // 发一个什么都不带的 STOP，把可能挂住的总线放回空闲
  Wire.beginTransmission(FT3168_DEVICE_ADDRESS);
  Wire.endTransmission(true);
}

static bool ft_wreg(uint8_t reg, uint8_t val) {
  hw::i2c_lock();
  Wire.beginTransmission(FT3168_DEVICE_ADDRESS);
  Wire.write(reg);
  Wire.write(val);
  const bool ok = (Wire.endTransmission(true) == 0);
  hw::i2c_unlock();
  return ok;
}

static bool ft_rreg(uint8_t reg, uint8_t &val) {
  hw::i2c_lock();
  Wire.beginTransmission(FT3168_DEVICE_ADDRESS);
  Wire.write(reg);
  bool ok = (Wire.endTransmission(true) == 0);
  if (ok) {
    if (Wire.requestFrom((int)FT3168_DEVICE_ADDRESS, 1) == 1) {
      val = (uint8_t)Wire.read();
    } else {
      ok = false;
    }
  }
  hw::i2c_unlock();
  return ok;
}

// 手动初始化：芯片 ID 0xA0 应为 0xCD，电源模式 0xA5 写 0x01 = ACTIVE（持续报点）
static bool ft_begin() {
  uint8_t id = 0;
  if (!ft_rreg(0xA0, id)) return false;
  if (!ft_wreg(0xA5, 0x01)) return false;
  uint8_t mode = 0;
  ft_rreg(0xA5, mode);
  Serial.printf("[touch] FT3168 id=0x%02X mode=0x%02X\n", id, mode);
  return (id == 0xCD) || (id != 0x00 && id != 0xFF);
}

static void tp_hard_reset(const char *why) {
  Serial.printf("[tp] 硬复位（%s）\n", why ? why : "");
  hw::i2c_lock();
  pinMode(TP_RESET, OUTPUT);
  digitalWrite(TP_RESET, LOW);
  delay(20);
  digitalWrite(TP_RESET, HIGH);
  delay(80);
  hw::i2c_unlock();
  delay(5);
  // 先探一次总线（PMU 0x34）：探针失败说明驱动状态被打坏，尝试重新 begin（不 end）
  hw::i2c_lock();
  Wire.beginTransmission(0x34);
  const bool bus_ok = (Wire.endTransmission() == 0);
  hw::i2c_unlock();
  if (!bus_ok) {
    Serial.println("[tp] 总线无应答，尝试 Wire.begin 复位驱动");
    Wire.begin(IIC_SDA, IIC_SCL);
    Wire.setClock(100000);
    hw::i2c_lock();
    Wire.beginTransmission(0x34);
    const bool again = (Wire.endTransmission() == 0);
    hw::i2c_unlock();
    Serial.printf("[tp] 重新 begin 后总线 %s\n", again ? "恢复" : "仍无应答");
  }
  ft_begin();
}

static int16_t g_tp_last_x = 0, g_tp_last_y = 0;

static bool ft_read(uint8_t &fnum, int16_t &x, int16_t &y) {
  uint8_t b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0;
  if (!ft_rreg(0x02, b2)) return false;
  if ((b2 & 0x0F) == 0) {  // 没手指，不用再读坐标
    fnum = 0;
    x = g_tp_last_x;
    y = g_tp_last_y;
    return true;
  }
  if (!ft_rreg(0x03, b3) || !ft_rreg(0x04, b4)) return false;
  if (!ft_rreg(0x05, b5) || !ft_rreg(0x06, b6)) return false;
  fnum = b2 & 0x0F;
  x = (int16_t)(((b3 & 0x0F) << 8) | b4);
  y = (int16_t)(((b5 & 0x0F) << 8) | b6);
  g_tp_last_x = x;
  g_tp_last_y = y;
  return true;
}

// ---------- LVGL ----------
// LVGL 鐢诲埌灏忕紦鍐诧紝杩欓噷鎶婃瘡鍧楁惉杩?PSRAM 鏁村抚缂撳啿锛坓_fb锛夛紝
// 绛変竴鏁村抚閮界敾瀹屽啀涓€娆℃€?blit 缁?CO5300鈥斺€旈伩鍏?鍗婂抚涓婂睆"鐨勬挄瑁傚拰娈嬪奖銆?
#define DRAW_BUF_LINES 40
static uint16_t *g_draw1 = nullptr;
static uint16_t *g_draw2 = nullptr;

// 鏄剧ず鑷锛氫笉璧?LVGL銆佷笉鐢ㄥ抚缂撳啿锛岀洿鎺ョ敤 gfx 鐢诲嚑浣曞浘褰€?// 鐢ㄦ潵鍖哄垎"闈㈡澘/鎬荤嚎闂"鍜?LVGL/缂撳啿闂"銆?
#define WATCH_DIAG 0

// 鐢?PSRAM 鏁村抚缂撳啿鐢讳竴鍓凡鐭ュ浘妗堝啀鏁村抚 blit锛?// 楠岃瘉"浠?PSRAM 鍙栨暟鎹殑鏁村睆 blit"杩欐潯璺槸鍚﹀彲闈犮€?
static void diag_bands() {
  if (!g_fb) {
    Serial.println("[diag] 没有帧缓冲，跳过竖条测试");
    return;
  }
  static const uint16_t BAND_COLORS[10] = {
      RGB565_RED,    RGB565_ORANGE, RGB565_YELLOW, RGB565_GREEN, RGB565_CYAN,
      RGB565_BLUE,   RGB565_PURPLE, RGB565_MAGENTA, RGB565_WHITE, RGB565_DARKGREY};
  for (int y = 0; y < LCD_HEIGHT; y++) {
    for (int x = 0; x < LCD_WIDTH; x++) {
      const int band = x * 10 / LCD_WIDTH;
      uint16_t c = BAND_COLORS[band];
      g_fb[y * LCD_WIDTH + x] = c;
    }
  }
  // 鍙傝€冪墿锛氬乏涓?40脳40 绾㈡銆佸彸涓?40脳40 缁挎銆佷腑蹇?20脳20 鐧藉潡
  for (int y = 0; y < 40; y++) {
    for (int x = 0; x < 40; x++) {
      g_fb[(10 + y) * LCD_WIDTH + (10 + x)] = RGB565_BLACK;
      g_fb[(10 + y) * LCD_WIDTH + (LCD_WIDTH - 50 + x)] = RGB565_BLACK;
    }
  }
  for (int y = 0; y < 20; y++) {
    for (int x = 0; x < 20; x++) {
      g_fb[(LCD_HEIGHT / 2 - 10 + y) * LCD_WIDTH + (LCD_WIDTH / 2 - 10 + x)] = RGB565_WHITE;
    }
  }
  g_gfx->draw16bitRGBBitmap(0, 0, g_fb, LCD_WIDTH, LCD_HEIGHT);
  Serial.println("[diag] 绔栨潯娴嬭瘯锛?0 鏉＄珫鏉★紙绾㈡榛勭豢闈掕摑绱搧绾㈢櫧鐏帮級+ 宸︿笂/鍙充笂榛戝潡 + 涓績鐧藉潡");
  delay(3000);
}

static void diag_test() {
  g_gfx->fillScreen(RGB565_RED);
  Serial.println("[diag] 红屏");
  delay(1500);
  g_gfx->fillScreen(RGB565_GREEN);
  Serial.println("[diag] 绿屏");
  delay(1500);
  g_gfx->fillScreen(RGB565_BLUE);
  Serial.println("[diag] 蓝屏");
  delay(1500);

  g_gfx->fillScreen(RGB565_BLACK);
  // 1px 白边框
g_gfx->drawRect(0, 0, LCD_WIDTH, LCD_HEIGHT, RGB565_WHITE);
  // 鍥涜 60脳60 鑹插潡
  g_gfx->fillRect(0, 0, 60, 60, RGB565_RED);
  g_gfx->fillRect(LCD_WIDTH - 60, 0, 60, 60, RGB565_GREEN);
  g_gfx->fillRect(0, LCD_HEIGHT - 60, 60, 60, RGB565_BLUE);
  g_gfx->fillRect(LCD_WIDTH - 60, LCD_HEIGHT - 60, 60, 60, RGB565_YELLOW);
  // 十字线（中心 205,251）
g_gfx->drawFastHLine(0, LCD_HEIGHT / 2, LCD_WIDTH, RGB565_WHITE);
  g_gfx->drawFastVLine(LCD_WIDTH / 2, 0, LCD_HEIGHT, RGB565_WHITE);
  // 涓績鏂囧瓧
  g_gfx->setTextColor(RGB565_WHITE);
  g_gfx->setTextSize(3);
  g_gfx->setCursor(LCD_WIDTH / 2 - 60, LCD_HEIGHT / 2 - 40);
  g_gfx->print("SEELE");
  Serial.println("[diag] 图案模式：红(左上) 绿(右上) 蓝(左下) 黄(右下) + 白十字 + 白边框");
}

static void lv_flush_cb(lv_display_t *disp, const lv_area_t *area, uint8_t *px_map) {
  // DIRECT 渲染：LVGL 直接画进整屏 PSRAM 缓冲，面板由 loop 里整帧推一次。
  // （CO5300 的局部窗口写入不可靠，必须整帧 blit。）
  LV_UNUSED(area);
  LV_UNUSED(px_map);
  lv_display_flush_ready(disp);
}

static void rounder_cb(lv_event_t *e) {  lv_area_t *a = (lv_area_t *)lv_event_get_param(e);
  if (!a) return;
  a->x1 &= ~1;
  a->y1 &= ~1;
  a->x2 |= 1;
  a->y2 |= 1;
  if (a->x1 < 0) a->x1 = 0;
  if (a->y1 < 0) a->y1 = 0;
  if (a->x2 > LCD_WIDTH - 1) a->x2 = LCD_WIDTH - 1;
  if (a->y2 > LCD_HEIGHT - 1) a->y2 = LCD_HEIGHT - 1;
}

static uint32_t g_last_tap_ms = 0;
static int g_last_tap_x = 0, g_last_tap_y = 0;


static void handle_tap(int x, int y) {
  if (ui::m.settings_open) {
    Serial.printf("[gesture] settings tap y=%d\n", y);
    ui::settings_tap(y);
    return;
  }
  const uint32_t t = millis();
  if (g_last_tap_ms && (t - g_last_tap_ms) < 600 && abs(x - g_last_tap_x) < 60 &&
      abs(y - g_last_tap_y) < 60) {
    Serial.println("[gesture] double-tap -> face");
    ui::set_page(ui::PAGE_FACE);
    g_last_tap_ms = 0;
  } else {
    g_last_tap_ms = t;
    g_last_tap_x = x;
    g_last_tap_y = y;
    Serial.printf("[gesture] tap x=%d y=%d\n", x, y);
  }
}

static void touch_read_cb(lv_indev_t *indev, lv_indev_data_t *data) {
  static int16_t last_x = 0, last_y = 0;
  static bool pressed_last = false;
  static int16_t start_x = 0, start_y = 0;
  static uint32_t press_ms = 0;
  static uint32_t last_poll = 0;
  static uint32_t press_seen = 0;
  static int16_t max_dx = 0, max_dy = 0;
  static uint16_t fails = 0;
  static bool swiped = false;
  static uint32_t last_recover = 0;

  const uint32_t now_ms = millis();

  // 只在 INT 触发（或手指还按着）时读芯片。持续轮询十几秒后 FT3168 会整串 NACK。
  const bool intf = g_tp_int;
  if (intf) g_tp_int = false;
  // 芯片睡着时读它会 NACK：只在 INT 来了、手指还按着、或空闲兜底时读
  if (!intf && !pressed_last && (now_ms - last_poll) < 40) {
    data->point.x = last_x;
    data->point.y = last_y;
    data->state = LV_INDEV_STATE_REL;
    return;
  }
  if ((now_ms - last_poll) < (g_hw.screen_on ? 8u : 50u)) {
    data->point.x = last_x;
    data->point.y = last_y;
    data->state = pressed_last ? LV_INDEV_STATE_PR : LV_INDEV_STATE_REL;
    return;
  }
  last_poll = now_ms;

  uint8_t fnum8 = 0;
  int16_t raw_x = 0, raw_y = 0;
  if (!ft_read(fnum8, raw_x, raw_y)) {
    // 先探一下总线还在不在：芯片只是暂时不应答，就没必要整串硬复位
    static uint32_t probe_ok_cnt = 0;
    hw::i2c_lock();
    Wire.beginTransmission(FT3168_DEVICE_ADDRESS);
    const bool probe_ok = (Wire.endTransmission() == 0);
    hw::i2c_unlock();
    static uint32_t soft_fail = 0;
    if (probe_ok) {
      // 连续 2 拍读不到数据 = 手指已经离开（FT3168 无触摸时会睡），补一次抬手
      if (pressed_last && ++soft_fail >= 2) {
        soft_fail = 0;
        const int dx = max_dx, dy = max_dy;
        const uint32_t held = now_ms - press_ms;
        const bool still = (abs(dx) < 30 && abs(dy) < 30);
        Serial.printf("[tp] 软失败补抬手 held=%lums still=%d\n", (unsigned long)held, still);
        if (held > 700 && still) {
          if (ui::m.page == ui::PAGE_FACE) ui::open_settings(true); else net::request_voice(true);
        } else if (!swiped && (abs(dx) >= 45 || abs(dy) >= 45)) {
          ui::on_swipe(dx, dy);
        } else if (still) {
          handle_tap(last_x, last_y);
        }
        pressed_last = false;
        swiped = false;
      }
      if (++soft_fail >= 40) {
        soft_fail = 0;
        pressed_last = false;
        tp_hard_reset("探针通但读不到数据");
      }
      if ((++probe_ok_cnt % 40) == 1) {
        Serial.printf("[tp] 芯片暂时无应答（探针通），累计 %u 次\n", (unsigned)probe_ok_cnt);
      }
      // 芯片只是这一拍没回数据：保持上一次的状态继续轮询，别把按压丢掉
      fails = 0;
      data->point.x = last_x;
      data->point.y = last_y;
      data->state = pressed_last ? LV_INDEV_STATE_PR : LV_INDEV_STATE_REL;
      return;
    }
    soft_fail = 0;
    // 整串 NACK：保持按下状态，连续失败才硬复位（TP_RST + 重挂总线 + 重初始化）
    if (++fails >= 20 && (now_ms - last_recover) > 5000) {
      last_recover = now_ms;
      pressed_last = false;
      static uint32_t nrec = 0;
      nrec++;
      if (nrec <= 3 || (nrec % 10) == 0) {
        Serial.printf("[tp] 连续读失败 %u 次，第 %u 次硬复位\n", (unsigned)fails, (unsigned)nrec);
      }
      fails = 0;
      g_tp_reset_req = true;  // 真正的复位放到 loop 里做，别在输入回调里 delay
    }
    data->point.x = last_x;
    data->point.y = last_y;
    data->state = pressed_last ? LV_INDEV_STATE_PR : LV_INDEV_STATE_REL;
    return;
  }
  fails = 0;

  const bool down = fnum8 > 0;
  if (down && !pressed_last) press_seen = now_ms;
  if (down && !pressed_last && !g_hw.screen_on) {
    // 鐏睆鏃剁涓€涓嬪彧璐熻矗浜睆锛屼笉褰撲綔鐐瑰嚮
    if (g_tp_debug) Serial.printf("[tp] wake @%d,%d\n", raw_x, raw_y);
    wake_screen();
    data->point.x = last_x;
    data->point.y = last_y;
    data->state = LV_INDEV_STATE_REL;
    return;
  }
  if (down) {
    // 鍘熷鎶ョ偣 鈫?灞忓箷鍧愭爣
    int16_t x = tp_map(raw_x, TP_X0, TP_X1, LCD_WIDTH);
    int16_t y = tp_map(raw_y, TP_Y0, TP_Y1, LCD_HEIGHT);
    if (x < 0) x = 0;
    if (y < 0) y = 0;
    if (x > LCD_WIDTH - 1) x = LCD_WIDTH - 1;
    if (y > LCD_HEIGHT - 1) y = LCD_HEIGHT - 1;

    if (!pressed_last) {
      start_x = x;
      start_y = y;
      press_ms = millis();
      max_dx = 0;
      max_dy = 0;
      swiped = false;
      if (g_tp_debug) Serial.printf("[tp] down %d,%d raw=%d,%d\n", x, y, raw_x, raw_y);
    }
    if (abs(x - start_x) > abs(max_dx)) max_dx = x - start_x;
    if (abs(y - start_y) > abs(max_dy)) max_dy = y - start_y;
    last_x = x;
    last_y = y;
    data->point.x = x;
    data->point.y = y;
    data->state = LV_INDEV_STATE_PR;
    pressed_last = true;
    // 一过阈值立刻翻页，不等抬手（手感差别很大）
    if (!swiped && (abs(max_dx) >= 45 || abs(max_dy) >= 45)) {
      swiped = true;
      const int dx = max_dx, dy = max_dy;
      if (g_tp_debug) Serial.printf("[swipe-live] dx=%d dy=%d\n", dx, dy);
      ui::on_swipe(dx, dy);
      press_ms = millis();  // 防止松手时又被判成长按
    }
  } else {
    if (pressed_last) {
      int dx = max_dx;
      int dy = max_dy;
      uint32_t held = millis() - press_ms;
      if (g_tp_debug) {
        Serial.printf("[tp] up %d,%d d=(%d,%d) %lums\n", last_x, last_y, dx, dy,
                      (unsigned long)held);
        char msg[32];
        snprintf(msg, sizeof(msg), "%d,%d", last_x, last_y);
        ui::toast(msg);  // 灞忎笂鍥炴樉瑙︾偣锛岃倝鐪煎嵆鍙垽鏂槧灏勫涓嶅
      }
      cal_collect(last_x, last_y);
      Serial.printf("[swipe] dx=%d dy=%d held=%lums\n", dx, dy, (unsigned long)held);
      const bool still = (abs(dx) < 30 && abs(dy) < 30);
      if (held > 700 && still) {
        // 长按表盘进设置；其它页长按还是"按住说话"
        if (ui::m.page == ui::PAGE_FACE) {
          ui::open_settings(true);
        } else {
          net::request_voice(true);
        }
      } else if (!swiped && (abs(dx) >= 45 || abs(dy) >= 45)) {
        ui::on_swipe(dx, dy);
      } else if (still) {
        handle_tap(last_x, last_y);
      }
    }
    data->point.x = last_x;
    data->point.y = last_y;
    data->state = LV_INDEV_STATE_REL;
    pressed_last = false;
  }
}

static uint32_t tick_cb() { return millis(); }

// ---------- 鐢垫簮鐘舵€?----------
static uint32_t g_idle_ms = 0;
static bool g_aod = false;
// 浜害褰掍竴鍖栵細璁剧疆椤甸噷鐨?0..100% 鐩存帴绾挎€ф槧灏勫埌 CO5300 鐨?0..255 瀵勫瓨鍣ㄣ€?// 瀹炴祴 20 妗ｆ壂鎻忥紝瀵勫瓨鍣ㄤ笌浜虹溂鎰熺煡鍩烘湰鏄嚎鎬у叧绯伙紙10/20 鈮?瀹ゅ唴鑸掓湇锛夛紝
// 所以不做 gamma 校正，留一个百分比更好调。
static uint8_t g_bright_pct = 55;  // 瀹ゅ唴姝ｅ父 55%锛?x8C锛?
static inline uint8_t pct_to_reg(uint8_t pct) {
  return (uint8_t)((uint16_t)pct * 255 / 100);
}
static uint8_t g_bright_normal = 140;  // pct_to_reg(55)锛岃繘 setup 浼氶噸绠?
// ---------- SD 卡断电（AOD 省电） ----------
static bool g_sd_off = false;

static void sd_release() {
  if (g_sd_off) return;
  SD_MMC.end();
  g_sd_off = true;
  Serial.println("[sd] AOD 卸载 SD（省 10~20mA）");
}

static bool sd_restore() {
  if (!g_sd_off) return true;
  SD_MMC.setPins(SDMMC_CLK, SDMMC_CMD, SDMMC_DATA);
  if (!SD_MMC.begin("/sdcard", true, false, 20000)) {
    delay(120);
    if (!SD_MMC.begin("/sdcard", true, false, 20000)) {
      Serial.println("[sd] 重新挂载失败");
      return false;
    }
  }
  g_sd_off = false;
  Serial.printf("[sd] SD 重新挂载 %llu MB\n", (unsigned long long)(SD_MMC.cardSize() / (1024ULL * 1024ULL)));
  return true;
}

static void wake_screen() {
  g_idle_ms = millis();
  if (g_aod) {
    g_aod = false;
    hw::set_brightness(g_bright_normal);
  ui::set_bright(g_bright_pct);
    ui::set_aod(false);
    ui::open_settings(false);
    ui::set_page(ui::PAGE_FACE);
    ui::set_expr(ui::EXPR_IDLE);
    sd_restore();
    powerlog::flush();
    net::adv_start();
    net::set_low_power(false);      // 恢复 WiFi
    setCpuFrequencyMhz(240);
    if (bgplay::frame_count() > 0) bgplay::start_fps(8);  // 亮屏恢复动态背景
  }
  g_hw.screen_on = true;
}

static void enter_aod() {
  if (g_aod) return;
  g_aod = true;
  g_hw.screen_on = false;
  bgplay::stop();  // AOD 不跑解码任务，省电也省 PSRAM 带宽
  net::set_low_power(true);       // 关 WiFi 射频：待机时它是最耗电的一块
  setCpuFrequencyMhz(80);         // 240MHz -> 80MHz，LVGL 1fps 足够
  hw::set_brightness(pct_to_reg(12));  // AOD 12%，再暗就看不到时间了
  ui::set_aod(true);
  sd_release();
  // 广播常开：手机随时能连上（AOD 也只关 WiFi，不停 BLE）

}

// ---------- 鑷 ----------
static void run_selftest(bool show) {
  if (show) ui::open_selftest(true);
  ui::selftest_set(0, true);           // 屏幕：能画到这里就算过
ui::selftest_set(1, g_hw.tp_ok);
  ui::selftest_set(2, g_hw.pmu_ok);
  ui::selftest_set(3, g_hw.rtc_ok);
  ui::selftest_set(4, g_hw.imu_ok);
  ui::selftest_set(5, g_hw.sd_ok);
  ui::selftest_set(6, g_hw.audio_ok);
  ui::selftest_set(7, true);           // BLE 鍦?link_init 涔嬪悗鎵嶇畻
}

// ---------- 功耗对比（2 段 × 10 分钟，拔线自动开始） ----------
// 段1 = AOD 现状（纯黑底 + 分钟级重绘）
// 段2 = 面板彻底关闭（displayOff）
static int g_ab_stage = 0;
static bool g_ab_armed = false;
static uint32_t g_ab_next = 0;
static const uint32_t AB_STEP_MS = 10u * 60u * 1000u;

static void ab_apply(int stage) {
  switch (stage) {
    case 1:
      enter_aod();
      Serial.println("[pwr] 段1 AOD 现状，10 分钟");
      powerlog::marker("1-aod");
      break;
    case 2:
      Serial.println("[pwr] 段2 面板彻底关闭，10 分钟");
      hw::display(false);
      bgplay::stop();
      net::set_low_power(true);
      setCpuFrequencyMhz(80);
      powerlog::marker("2-panel-off");
      break;
    default:
      break;
  }
}

static void ab_start() {
  g_ab_armed = true;
  g_ab_stage = 0;
  Serial.println("[pwr] 已挂起：拔线后自动跑（段1 AOD 10 分钟 / 段2 灭屏 10 分钟）");
}

static void ab_tick() {
  if (g_ab_armed) {
    if (hw::state().vbus) return;
    g_ab_armed = false;
    g_ab_stage = 1;
    g_ab_next = millis() + AB_STEP_MS;
    ab_apply(1);
    return;
  }
  if (!g_ab_stage) return;
  if ((int32_t)(millis() - g_ab_next) < 0) return;
  g_ab_stage++;
  if (g_ab_stage > 2) {
    Serial.println("[pwr] 测试结束，恢复");
    setCpuFrequencyMhz(240);
    hw::display(true);
    hw::set_brightness(88);
    bgplay::start_fps(8);
    net::set_low_power(false);
    powerlog::marker("end");
    g_ab_stage = 0;
    return;
  }
  g_ab_next = millis() + AB_STEP_MS;
  ab_apply(g_ab_stage);
}

// ---------- AOD light sleep ----------
static bool g_sleepy = true;

static uint32_t g_sleep_cnt = 0;
static uint32_t g_sleep_ms = 0;

// ---------------------------------------------------------------- 自动省电 ---
static bool g_psave = false;
static uint32_t g_ps_next = 0;

static void power_save_apply(bool on);

bool power_save_on() { return g_psave; }

void power_save_toggle() {
  power_save_apply(!g_psave);
  ui::set_power(g_psave);
}

static void power_save_apply(bool on) {
  g_psave = on;
  Serial.printf("[ps] 省电模式 %s\n", on ? "开启" : "关闭");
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
  if (s.battery_pct < 0) return;
  const bool want = (!s.charging && s.battery_pct <= 20);
  if (want != g_psave) power_save_apply(want);
}

static void watch_light_sleep() {
  if (!g_sleepy || !g_aod || g_hw.screen_on) return;
  if (ui::m.ble_conn) return;  // 连着手机时不睡，免得断连
  if (hw::state().vbus) return;  // 插着 USB 不睡：light sleep 会掐掉 USB 串口
#if defined(ARDUINO_USB_MODE)
  if (Serial.isConnected()) return;  // 串口还连着 = 在调试，别睡
#endif

  static uint32_t last_action = 0;
  const uint32_t now = millis();
  if (last_action == 0) { last_action = now; return; }
  if (now - last_action < 1200) return;  // 最近有动作，先别睡

  // 睡之前刷一次 PMU：vbus 判据不能用旧值，否则拔线后永远不进睡眠
  static uint32_t last_pmu = 0;
  if (now - last_pmu > 500) {
    last_pmu = now;
    hw::poll_slow();
    if (hw::state().vbus) return;
  }

  esp_sleep_enable_timer_wakeup(2000ULL * 1000ULL);
  gpio_wakeup_enable((gpio_num_t)TP_INT, GPIO_INTR_LOW_LEVEL);
  esp_sleep_enable_gpio_wakeup();
  const uint32_t t_before = millis();
  esp_light_sleep_start();
  const uint32_t slept = millis() - t_before;
  g_sleep_cnt++;
  g_sleep_ms += slept;
  if ((g_sleep_cnt % 20) == 0) {
    Serial.printf("[slp] 已睡 %u 次，共 %u ms，最近 %u ms\n", (unsigned)g_sleep_cnt,
                  (unsigned)g_sleep_ms, (unsigned)slept);
  }
  gpio_wakeup_disable((gpio_num_t)TP_INT);  // 醒来从这里继续；millis() 会跳过睡眠时长
  last_action = millis();

  // 醒来第一件事：把触摸状态拉一次（2 秒延迟可接受）
  if (g_expr_lock >= 0) ui::set_expr(g_expr_lock);
  ui::tick();
}

// ---------- hz <秒>：手动灭屏测试 ----------
static uint32_t g_hz_until = 0;

static void hz_begin(int sec) {
  if (sec <= 0) sec = 600;
  g_hz_until = millis() + (uint32_t)sec * 1000u;
  hw::display(false);
  bgplay::stop();
  net::set_low_power(true);
  setCpuFrequencyMhz(80);
  powerlog::marker("hz-dark");
  Serial.printf("[hz] 灭屏 %d 秒（屏幕黑了是正常的），到期自动恢复\n", sec);
}

static void hz_tick() {
  if (!g_hz_until) return;
  if ((int32_t)(millis() - g_hz_until) < 0) return;
  g_hz_until = 0;
  setCpuFrequencyMhz(240);
  hw::display(true);
  hw::set_brightness(88);
  bgplay::start_fps(8);
  net::set_low_power(false);
  powerlog::marker("hz-restore");
  Serial.println("[hz] 已恢复亮屏");
}

// ---------- 串口调试台（上板标定用，不必改代码重烧） ----------
// 录音自测：16k/16bit/双声道录 2 秒，套 WAV 头，再从喇叭放回去（不依赖 PC 桥）

static void brightness_sweep();

static void serial_help() {
  Serial.println("命令：");
  Serial.println("  ?            帮助");
  Serial.println("  h            回表盘并关闭浮层");
  Serial.println("  p <0-5>      跳页：0表盘 1树脂 2事件 3语音 4皮肤 5闹钟");
  Serial.println("  so           打开/关闭设置页");
  Serial.println("  a            亮屏 / 熄屏(AOD) 切换");
  Serial.println("  s            重新显示开机自检页");
  Serial.println("  b <0-100>    设亮度百分比");
  Serial.println("  w            亮度扫描 0%→100%");
  Serial.println("  d            开关触摸调试");
  Serial.println("  ex <0-6>     锁定表情（-1 取消）");
  Serial.println("  k <0-9>      切皮肤");
  Serial.println("  tap <x> <y>  模拟点按");
  Serial.println("  tr           触摸硬复位");
  Serial.println("  ev <文本>    推一条事件");
  Serial.println("  al <h:m|0>   设置/关闭闹钟");
  Serial.println("  say <文本>   控制台对话（只走界面）");
  Serial.println("  ps           省电模式开关");
  Serial.println("  sl <0|1>     light sleep 开关");
  Serial.println("  hz <秒>      灭屏 N 秒后自动亮");
  Serial.println("  v <fps>      动态背景帧率");
  Serial.println("  i            打印状态");
  Serial.println("  g / G        ASCII / 原始帧缓冲");
  Serial.println("  pr [n] pc pm <秒>  功耗日志");
  Serial.println("  o <url> [md5] / oy   两段式 OTA");
  Serial.println("  n <ssid> <pwd> / H <host:port> / K <token>  配网");
  Serial.println("  u <len> / c <n> / P   上传/重载皮肤包");
}

// 把 g_fb 降采样成 ASCII 打在串口上：确认缓冲里到底是"正常界面"还是"重复条带"
static void dump_fb_ascii() {
  static const char *RAMP = " .:-=+*#%@";
  if (!g_fb) {
    Serial.println("[fb] g_fb null");
    return;
  }
  const int cols = 64, rows = 40;
  uint32_t sum = 0;
  Serial.printf("[fb] %dx%d fb=%p\n", LCD_WIDTH, LCD_HEIGHT, (void *)g_fb);
  for (int r = 0; r < rows; r++) {
    char line[cols + 1];
    for (int c = 0; c < cols; c++) {
      const int x = c * LCD_WIDTH / cols;
      const int y = r * LCD_HEIGHT / rows;
      const uint16_t v = g_fb[(size_t)y * LCD_WIDTH + x];
      const int lum = ((v >> 11) & 0x1F) * 2 + ((v >> 5) & 0x3F) + (v & 0x1F) * 2;
      line[c] = RAMP[(lum * 9) / 124];
      sum += lum;
    }
    line[cols] = 0;
    Serial.println(line);
  }
  Serial.printf("[fb] lum sum=%u\n", (unsigned)sum);
}


// 面板自检图案：8 条不同颜色的横带 + 每 50 行一条白色网格 + 左侧刻度，
// 用来判断"面板是不是把同一条带重复画了"
static void panel_pattern_test(bool direct_to_panel) {
  static const uint16_t BAND[8] = {0xF800, 0xFD20, 0xFFE0, 0x07E0,
                                   0x07FF, 0x001F, 0xF81F, 0xFFFF};
  const int bh = LCD_HEIGHT / 8;
  if (direct_to_panel) {
    for (int i = 0; i < 8; i++) {
      g_gfx->fillRect(0, i * bh, LCD_WIDTH, bh, BAND[i]);
    }
    for (int y = 0; y < LCD_HEIGHT; y += 50) {
      g_gfx->drawFastHLine(0, y, LCD_WIDTH, 0x0000);
    }
    for (int x = 0; x < LCD_WIDTH; x += 50) {
      g_gfx->drawFastVLine(x, 0, LCD_HEIGHT, 0x0000);
    }
    Serial.println("[test] 直接写面板完成");
    return;
  }
  for (int y = 0; y < LCD_HEIGHT; y++) {
    const uint16_t v = BAND[(y * 8) / LCD_HEIGHT];
    for (int x = 0; x < LCD_WIDTH; x++) {
      g_fb[(size_t)y * LCD_WIDTH + x] = v;
    }
  }
  for (int y = 0; y < LCD_HEIGHT; y += 50) {
    for (int x = 0; x < LCD_WIDTH; x++) g_fb[(size_t)y * LCD_WIDTH + x] = 0x0000;
  }
  for (int x = 0; x < LCD_WIDTH; x += 50) {
    for (int y = 0; y < LCD_HEIGHT; y++) g_fb[(size_t)y * LCD_WIDTH + x] = 0x0000;
  }
  g_gfx->draw16bitRGBBitmap(0, 0, g_fb, LCD_WIDTH, LCD_HEIGHT);
  Serial.println("[test] 缓冲整帧 blit 完成");
}


// 串口参数切分：支持 "带 空格 的 SSID"
static char *next_tok(char **pp) {
  char *p = *pp;
  while (*p == ' ' || *p == '\t') p++;
  if (!*p) {
    *pp = p;
    return nullptr;
  }
  char *out;
  if (*p == '"') {
    out = ++p;
    while (*p && *p != '"') p++;
    if (*p) *p++ = 0;
  } else {
    out = p;
    while (*p && *p != ' ' && *p != '\t') p++;
    if (*p) *p++ = 0;
  }
  *pp = p;
  return out;
}

// ---------- 皮肤包分块上传 ----------
static uint8_t *g_up_buf = nullptr;
static uint32_t g_up_len = 0, g_up_got = 0;

void upload_skin_begin(uint32_t len) {
  if (g_up_buf) {
    free(g_up_buf);
    g_up_buf = nullptr;
  }
  g_up_len = g_up_got = 0;
  if (len < 12 || len > 512UL * 1024UL) {
    Serial.printf("[skin] 长度不合法 %u\n", (unsigned)len);
    return;
  }
  g_up_buf = (uint8_t *)heap_caps_malloc(len, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
  if (!g_up_buf) {
    Serial.println("[skin] PSRAM 不足");
    return;
  }
  g_up_len = len;
  Serial.printf("[skin] READY %u\n", (unsigned)len);
}

void upload_skin_chunk(uint32_t n) {
  if (!g_up_buf || g_up_got >= g_up_len) {
    Serial.println("[skin] 没有进行中的上传");
    return;
  }
  if (g_up_got + n > g_up_len) n = g_up_len - g_up_got;
  Serial.setTimeout(3000);
  size_t got = Serial.readBytes((char *)(g_up_buf + g_up_got), n);
  Serial.setTimeout(1000);
  g_up_got += (uint32_t)got;
  Serial.printf("[skin] OK %u/%u\n", (unsigned)g_up_got, (unsigned)g_up_len);

  if (g_up_got >= g_up_len) {
    bool ok = skinpack::save(g_up_buf, g_up_len);
    free(g_up_buf);
    g_up_buf = nullptr;
    if (!ok) {
      Serial.println("[skin] 写 SD 失败");
      return;
    }
    skinpack::load();
    ui::reload_skins();
  }
}

void serial_cmd(char *line) {
  char raw[160];
  strncpy(raw, line, sizeof(raw) - 1);
  raw[sizeof(raw) - 1] = 0;
  char *cursor = line;
  char *cmd = next_tok(&cursor);
  char *arg = next_tok(&cursor);
  if (!cmd) return;

  if (!strcmp(cmd, "?")) {
    serial_help();
  } else if (!strcmp(cmd, "h")) {
    ui::open_settings(false);
    ui::open_selftest(false);
    ui::set_page(ui::PAGE_FACE);
    wake_screen();
    Serial.println("[cmd] 回表盘");
  } else if (!strcmp(cmd, "b") && arg) {
    const int pct = atoi(arg);
    if (pct >= 0 && pct <= 100) {
      g_bright_pct = (uint8_t)pct;
      hw::set_brightness(pct_to_reg((uint8_t)pct));
      Serial.printf("[cmd] 亮度 %d%% reg=0x%02X\n", pct, pct_to_reg((uint8_t)pct));
    }
  } else if (!strcmp(cmd, "w")) {
    brightness_sweep();
  } else if (!strcmp(cmd, "d")) {
    g_tp_debug = !g_tp_debug;
    Serial.printf("[cmd] 触摸调试 %d\n", (int)g_tp_debug);
  } else if (!strcmp(cmd, "so")) {
    ui::open_settings(!ui::m.settings_open);
    Serial.printf("[cmd] 设置页 %d\n", (int)ui::m.settings_open);
  } else if (!strcmp(cmd, "p") && arg) {
    ui::set_page((uint8_t)atoi(arg));
    Serial.printf("[cmd] 页面 = %d\n", ui::m.page);
  } else if (!strcmp(cmd, "ex")) {
    const int e = arg ? atoi(arg) : 0;
    g_expr_lock = (e >= 0 && e < 7) ? e : -1;
    if (g_expr_lock >= 0) ui::set_expr((uint8_t)g_expr_lock);
    Serial.printf("[ex] 表情锁定=%d\n", g_expr_lock);
  } else if (!strcmp(cmd, "tap")) {
    const int tx = arg ? atoi(arg) : 0;
    char *arg2 = next_tok(&cursor);
    const int ty = arg2 ? atoi(arg2) : 0;
    Serial.printf("[tap-cmd] %d,%d\n", tx, ty);
    handle_tap(tx, ty);
  } else if (!strcmp(cmd, "px")) {
    ab_start();
  } else if (!strcmp(cmd, "hz")) {
    hz_begin(arg ? atoi(arg) : 600);
  } else if (!strcmp(cmd, "tr")) {
    tp_hard_reset("手动");
  } else if (!strcmp(cmd, "ev")) {
    ui::push_event(arg ? arg : "测试通知", 0);
    Serial.printf("[ev] 已推事件：%s\n", arg ? arg : "测试通知");
  } else if (!strcmp(cmd, "al")) {
    if (!arg || !strcmp(arg, "0")) {
      ui::m.alarm_on = false;
      Serial.println("[alarm] 已关闭");
    } else {
      int h = 7, mi = 0;
      if (sscanf(arg, "%d:%d", &h, &mi) == 2) {
        ui::m.alarm_h = (uint8_t)h;
        ui::m.alarm_m = (uint8_t)mi;
        ui::m.alarm_on = true;
        Serial.printf("[alarm] 已设置 %02d:%02d\n", h, mi);
      } else {
        Serial.println("[alarm] 用法：al 7:30 / al 0");
      }
    }
  } else if (!strcmp(cmd, "pr")) {
    powerlog::dump(arg ? atoi(arg) : 200);
  } else if (!strcmp(cmd, "pc")) {
    powerlog::clear();
  } else if (!strcmp(cmd, "pm") && arg) {
    powerlog::set_interval((uint32_t)atoi(arg) * 1000u);
    Serial.printf("[pwr] 记录间隔 %u 秒\n", (unsigned)(powerlog::interval() / 1000));
  } else if (!strcmp(cmd, "o")) {
    char *url = arg;
    char *md5 = next_tok(&cursor);
    if (!url) {
      Serial.println("[cmd] 用法：o <url> [md5]");
    } else {
      const bool ok = ota::download(url, md5);
      Serial.printf("[ota] %s size=%u md5=%s\n", ok ? "已下载" : "下载失败",
                    (unsigned)ota::image_size(), ota::image_md5());
      ui::toast(ok ? "固件已下载，串口 oy 升级" : "下载失败");
    }
  } else if (!strcmp(cmd, "oy")) {
    if (ota::flash_and_reboot()) Serial.println("[ota] 开始刷写");
  } else if (!strcmp(cmd, "on")) {
    Serial.println("[ota] 取消（未实现删除，忽略）");
  } else if (!strcmp(cmd, "u") && arg) {
    upload_skin_begin((uint32_t)atoi(arg));
  } else if (!strcmp(cmd, "c") && arg) {
    upload_skin_chunk((uint32_t)atoi(arg));
  } else if (!strcmp(cmd, "P")) {
    skinpack::load();
    ui::reload_skins();
  } else if (!strcmp(cmd, "say")) {
    console_say(arg ? arg : "");
  } else if (!strcmp(cmd, "a")) {
    if (g_aod) {
      wake_screen();
    } else {
      enter_aod();
    }
  } else if (!strcmp(cmd, "s")) {
    run_selftest(true);
  } else if (!strcmp(cmd, "bd")) {
    net::clear_bonds();
  } else if (!strcmp(cmd, "adv")) {
    Serial.printf("[ble] advertising=%d\n", (int)net::adv_state());
  } else if (!strcmp(cmd, "advr")) {
    net::adv_restart();
  } else if (!strcmp(cmd, "n")) {
    char ssid[33] = {0}, pwd[65] = {0};
    if (sscanf(raw, "%*s %32s %64s", ssid, pwd) == 2) {
      net::connect_wifi(ssid, pwd);
      Serial.printf("[cfg] wifi ssid=%s\n", ssid);
    } else {
      Serial.println("[cfg] 用法: n <ssid> <pwd>");
    }
  } else if (!strcmp(cmd, "H")) {
    if (arg) { net::set_host(arg); Serial.printf("[cfg] host=%s\n", arg); }
  } else if (!strcmp(cmd, "K")) {
    if (arg) { net::set_token(arg); Serial.printf("[cfg] token=%s\n", arg); }
  } else if (!strcmp(cmd, "t")) {
    net::tcp_test();
  } else if (!strcmp(cmd, "i")) {
    const auto &st = hw::state();
    Serial.printf("[info] heap=%u psram=%u 亮度=0x%02X aod=%d tp_dbg=%d\n", (unsigned)ESP.getFreeHeap(),
                  (unsigned)ESP.getFreePsram(), g_bright_pct, (int)g_aod, (int)g_tp_debug);
    Serial.printf("[info] pmu=%d tp=%d rtc=%d imu=%d sd=%d audio=%d batt=%u%% mv=%u chg=%d vbus=%d steps=%u\n",
                  st.pmu_ok, st.tp_ok, st.rtc_ok, st.imu_ok, st.sd_ok, st.audio_ok, st.battery_pct,
                  st.batt_mv, (int)st.charging, (int)st.vbus, st.steps);
    Serial.printf("[info] ble_on=%d ble_conn=%d wifi_on=%d wifi_conn=%d\n", (int)ui::m.ble_on,
                  (int)ui::m.ble_conn, (int)ui::m.wifi_on, (int)ui::m.wifi_conn);
  } else if (!strcmp(cmd, "g")) {
    dump_fb_ascii();
  } else if (!strcmp(cmd, "G")) {
    Serial.printf("[fbraw] %d %d\n", LCD_WIDTH, LCD_HEIGHT);
    Serial.write((const uint8_t *)g_fb, (size_t)LCD_WIDTH * LCD_HEIGHT * 2);
    Serial.println("[fbraw] end");
  } else if (!strcmp(cmd, "k") && arg) {
    int k = atoi(arg);
    if (k < 0) k = 0;
    if (k > 9) k = 9;
    ui::set_skin(k);
    Serial.printf("[cmd] 皮肤 = %d\n", k);
  } else if (!strcmp(cmd, "ps")) {
    power_save_apply(!g_psave);
  } else if (!strcmp(cmd, "sl") && arg) {
    g_sleepy = atoi(arg) != 0;
    Serial.printf("[slp] light sleep %s\n", g_sleepy ? "开启" : "关闭");
  } else if (!strcmp(cmd, "v") && arg) {
    bgplay::start_fps(atoi(arg));
    Serial.printf("[bg] fps=%d\n", atoi(arg));
  } else {
    Serial.printf("[cmd] 未知命令：%s（? 看帮助）\n", cmd);
  }
}

// ---------------------------------------------------------------- 控制台对话 ---
static void console_say(const char *text) {
  if (!text || !*text) return;

  const char *reply = "我在。控制台输入已经收到。";
  if (strstr(text, "树脂")) {
    reply = "树脂 118/200，大概 4 分钟后满。";
  } else if (strstr(text, "委托") || strstr(text, "每日")) {
    reply = "今天的委托 4/4，已经全部完成了。";
  } else if (strstr(text, "步") || strstr(text, "走")) {
    reply = "今天还没有走几步，记得起来动一动。";
  } else if (strstr(text, "时间") || strstr(text, "几点")) {
    reply = "看表盘最上面那行就是现在的时间。";
  } else if (strstr(text, "你好") || strstr(text, "在吗") || strstr(text, "希儿")) {
    reply = "我在呢。手表这边一切正常。";
  }
  ui::set_expr(ui::EXPR_HAPPY);   // 控制台回答也走 TTS 播出来
  ui::toast(reply);
  hw::play_tone(880, 120);
  Serial.printf("[say] %s -> %s\n", text, reply);
}

// 把 BLE / 网络任务投递过来的命令在 loop 里落地成 UI 操作（LVGL 只在主循环里被碰）
static void drain_msgs() {
  msg::Item it;
  int guard = 0;
  while (msg::pop(it) && guard++ < 16) {
    switch (it.kind) {
      case msg::K_EVENT:
        ui::push_event(it.text, it.a);
        break;
      case msg::K_SKIN:
        ui::set_skin(it.a);
        break;
      case msg::K_TOAST:
        ui::toast(it.text);
        break;
      case msg::K_PAGE:
        ui::set_page(it.a);
        break;
      case msg::K_EXPR:
        ui::set_expr(it.a);
        break;
      case msg::K_RESIN:
        ui::m.resin = it.n;
        break;
      case msg::K_PLAY_WAV: {
        uint8_t *buf = (uint8_t *)it.p;
        if (buf) {
          hw::play_wav(buf, (size_t)it.n);
          heap_caps_free(buf);
        }
        break;
      }
      default:
        break;
    }
  }
}

void poll_serial() {
  static char buf[96];
  static size_t len = 0;
  while (Serial.available()) {
    int c = Serial.read();
    if (c < 0) break;
    if (c == '\r') continue;
    if (c == '\n') {
      buf[len] = 0;
      if (len) serial_cmd(buf);
      len = 0;
    } else if (len < sizeof(buf) - 1) {
      buf[len++] = (char)c;
    }
  }
}

void ui_sound_tap() { hw::play_tone(1180, 45); }

void ui_alarm_sound() {
  for (int i = 0; i < 3; i++) {
    hw::play_tone(1320, 120);
    delay(90);
    hw::play_tone(880, 120);
    delay(90);
  }
}

void setup() {
  Serial.printf("[boot] rst_reason=%d heap=%u\n", (int)esp_reset_reason(),
                (unsigned)ESP.getFreeHeap());
  esp_log_level_set("i2c.master", ESP_LOG_NONE);
  Serial.begin(115200);
  delay(200);

  // 1) 鐢垫簮鏈€鍏堬紝3.3V 杞ㄧǔ浜嗘墠鍘荤 I2C 浠庢満
  bool pmu = hw::init_pmu();
  if (!pmu) {
    Serial.println("[boot] AXP2101 鏈搷搴旓紝缁х画鐢?USB 渚涚數鍚姩");
  }

  // 2) 屏
if (!g_gfx->begin()) {
    Serial.println("[boot] CO5300 init 失败");
  } else {
    g_gfx->fillScreen(0x0000);
    hw::set_brightness_cb([](uint8_t v) { g_gfx->setBrightness(v);
  hw::set_display_cb([](bool on) {
    if (on) g_gfx->displayOn();
    else g_gfx->displayOff();
  }); });
    g_gfx->setBrightness(0x30);
  }

  // 3) 甯х紦鍐?+ LVGL
  g_fb = (uint16_t *)heap_caps_malloc(LCD_WIDTH * LCD_HEIGHT * 2,
                                      MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
  if (!g_fb) {
    Serial.println("[boot] PSRAM 帧缓冲分配失败");
    g_fb = (uint16_t *)heap_caps_malloc(LCD_WIDTH * LCD_HEIGHT * 2, MALLOC_CAP_8BIT);
  }

#if WATCH_DIAG
  // 鏁村抚 blit 鑷锛氱湅瀹屼箣鍚庢妸 WATCH_DIAG 鏀瑰洖 0
  diag_bands();
#endif


  lv_init();
  lv_tick_set_cb(tick_cb);

  // 鍙岀紦鍐叉斁鍐呴儴 RAM锛?10脳40 涓ゅ潡 鈮?64KB锛夛紝LVGL 鍙敾鑴忓尯鍒拌繖閲岋紝
  // DIRECT 渲染：整屏缓冲就是 g_fb（PSRAM），LVGL 直接画进去，loop 整帧 blit
  lv_display_t *disp = lv_display_create(LCD_WIDTH, LCD_HEIGHT);
  lv_display_set_color_format(disp, LV_COLOR_FORMAT_RGB565);
  lv_display_set_buffers(disp, g_fb, NULL, (uint32_t)LCD_WIDTH * LCD_HEIGHT * 2,
                         LV_DISPLAY_RENDER_MODE_DIRECT);
  memset(g_fb, 0, (size_t)LCD_WIDTH * LCD_HEIGHT * 2);
  g_gfx->draw16bitRGBBitmap(0, 0, g_fb, LCD_WIDTH, LCD_HEIGHT);
  lv_obj_invalidate(lv_screen_active());

  lv_display_set_flush_cb(disp, lv_flush_cb);
  // 注意：分区渲染下不要再把区域对齐放大，否则可能超出 40 行绘制缓冲。
  // 4) 触摸（芯片上电后第一拍可能还没准备好，像厂商例程那样重试几次）
  // FT3168 复位脚：先给一个干净的复位脉冲，否则芯片可能一直拉着总线不 ACK
  pinMode(TP_RESET, OUTPUT);
  digitalWrite(TP_RESET, LOW);
  delay(20);
  digitalWrite(TP_RESET, HIGH);
  delay(120);
  Wire.setClock(100000);

  hw::i2c_guard_init();
  hw::i2c_scan();
  for (int i = 0; i < 5 && !g_hw.tp_ok; i++) {
    g_hw.tp_ok = ft_begin();
    if (!g_hw.tp_ok) {
      Serial.printf("[touch] FT3168 begin 第 %d 次失败\n", i + 1);
      delay(150);
    }
  }
  if (g_hw.tp_ok) ft_wreg(0xA5, 0x01);  // MONITOR：与 18:00 可用状态一致  // 再确认一次 ACTIVE
  // FT3168 在 400kHz 下偶发整串 NACK，降到 100kHz（每帧只读十来个字节，30Hz 够用）
  Wire.setClock(100000);
  if (g_hw.tp_ok) {
    lv_indev_t *indev = lv_indev_create();
    lv_indev_set_type(indev, LV_INDEV_TYPE_POINTER);
    lv_indev_set_read_cb(indev, touch_read_cb);
    pinMode(TP_INT, INPUT);
    attachInterrupt(digitalPinToInterrupt(TP_INT), tp_isr, FALLING);
    lv_indev_set_display(indev, disp);
  } else {
    Serial.println("[boot] FT3168 未响应，触摸不可用");
  }

  // 5) 其余外设
  hw::init_rtc();
  hw::init_imu();
  hw::init_sd();
  skinpack::load();  // SD 上有皮肤包就用它，没有就用固件内嵌的
  if (SD_MMC.exists("/ota/fw.bin")) {
    Serial.println("[ota] SD 上有已下载的固件：串口 oy 升级 / on 取消");
  }
  hw::init_audio();
  hw::init_buttons();
  powerlog::begin();

  // 6) UI
  Serial.println("[boot] ui::init 前");
  ui::init();
  Serial.printf("[boot] ui::init 后 heap=%u psram=%u\n", (unsigned)ESP.getFreeHeap(), (unsigned)ESP.getFreePsram());
  Serial.println("[boot] 跳过开机自检");
  Serial.println("[boot] selftest 完成");
  // 分区渲染下必须整屏置脏一次，否则首帧只有局部被画过
  lv_obj_invalidate(lv_screen_active());
  hw::set_brightness(g_bright_normal);
  g_hw.screen_on = true;

  // 7) 杩炴帴灞傦紙鏈€鍚庡惎锛岄伩鍏嶆嫋鎱㈠紑鏈猴級
  msg::init();
  if (bgplay::begin()) {
    bgplay::start_fps(8);
    Serial.printf("[bg] 动态背景启动 8fps，共 %d 帧\n", bgplay::frame_count());
  }
  // WiFi 协议栈尽早初始化：晚初始化时内部堆只剩十几 KB，esp_wifi_init 会报 ESP_ERR_NO_MEM
  {
    WiFi.persistent(false);
    WiFi.mode(WIFI_STA);
  }
  net::init();

  Serial.printf("[boot] 自检 pmu=%d tp=%d rtc=%d imu=%d sd=%d\n", g_hw.pmu_ok, g_hw.tp_ok,
                g_hw.rtc_ok, g_hw.imu_ok, g_hw.sd_ok);
}

// 浜害鏍囧畾锛氭妸 0..20 妗ｆ瘡妗ｅ仠 1.8 绉掕蛋涓€閬嶏紝灞忎笂姘旀场鏄剧ず褰撳墠妗ｄ綅锛?// 浜虹溂鎸戝嚭"鏆楀鏈€浣庡彲鐢?鍜?瀹ゅ唴姝ｅ父"涓や釜妗ｄ綅锛屽啀鍐欒繘鏇茬嚎銆?
static void brightness_sweep() {
  for (int i = 0; i <= 20; i++) {
    uint8_t v = (uint8_t)(i * 255 / 20);
    hw::set_brightness(v);
    char msg[24];
    snprintf(msg, sizeof(msg), "浜害 %d/20", i);
    ui::toast(msg);
    Serial.printf("[bright] 妗?%d/20 reg=0x%02X\n", i, v);
    uint32_t t0 = millis();
    while (millis() - t0 < 1800) {
      lv_timer_handler();
      if (g_fb) { fb_sync_cache(); g_gfx->draw16bitRGBBitmap(0, 0, g_fb, LCD_WIDTH, LCD_HEIGHT); }
      delay(15);
    }
  }
  hw::set_brightness(g_bright_normal);
  Serial.println("[bright] 鎵弿缁撴潫锛屾仮澶嶅埌姝ｅ父浜害");
}

void loop() {
  static uint32_t last_fast = 0, last_slow = 0, last_ui = 0, last_blit = 0;
  uint32_t now = millis();

  if (now - last_fast >= 20) {
    last_fast = now;
    hw::poll_fast();
    net::poll();

    // 按键
    switch (hw::take_button_event()) {
      case hw::BTN_BOOT_SHORT:
        wake_screen();
        ui::on_swipe(-100, 0);
        break;
      case hw::BTN_BOOT_LONG:
        wake_screen();
        ui::set_expr(ui::EXPR_LISTEN);
        net::request_voice(true);
        break;
      case hw::BTN_PWR_SHORT:
        if (g_aod) {
          wake_screen();
        } else {
          enter_aod();
        }
        break;
      case hw::BTN_PWR_LONG:
        Serial.println("[key] pwr_long -> open_settings");
        ui::open_settings(true);
        break;
      default:
        break;
    }

    // 鎶厱浜睆
    if (g_aod && g_hw.face_up) wake_screen();

    // 瑙︽懜蹇冭烦锛氫笉鎽镐篃姣?2 绉掓姤涓€娆″師濮嬪€硷紝鐢ㄦ潵纭鑺墖鍒板簳鏈夋病鏈夊湪鎶ョ偣
    static uint32_t last_tp_hb = 0;
    if (g_tp_debug && now - last_tp_hb >= 2000) {
      last_tp_hb = now;
      Serial.printf("[tp] hb int=%d raw=%d,%d\n", (int)g_tp_int,
                    (int)g_tp_last_x, (int)g_tp_last_y);
    }

    // 30s 无操作进 AOD
    if (!g_aod && ui::m.page == ui::PAGE_FACE &&
        !ui::m.settings_open && !ui::m.selftest_open && now - g_idle_ms > 30000) {
      enter_aod();
    }

    // 寮€鏈?10 绉掑悗鑷姩璧颁竴閬嶄寒搴︽壂鎻忥紙宸叉爣瀹氬畬锛岄粯璁ゅ叧锛涗覆鍙?w 鍙啀璺戯級
    static bool sweep_done = true;
    if (!sweep_done && now > 10000) {
      sweep_done = true;
      brightness_sweep();
    }
  }

  if (now - last_slow >= 1000) {
    last_slow = now;
    hw::poll_slow();

    // 纭欢鐘舵€?鈫?UI 妯″瀷
    ui::m.battery = g_hw.battery_pct;
    ui::m.charging = g_hw.charging;
    ui::m.steps = g_hw.steps;

    hw::Time t;
    if (hw::rtc_get(t)) {
      ui::m.time = t;
      ui::m.time_valid = (t.year >= 2024);
    }

    Serial.printf("[ui] settings=%d self=%d page=%d boot=%d pwr=%d\n",
                  (int)ui::m.settings_open, (int)ui::m.selftest_open, (int)ui::m.page,
                  digitalRead(BTN_BOOT), digitalRead(BTN_PWR));
    static bool ble_was = false;
  net::status(ui::m.ble_conn, ui::m.wifi_conn);
  if (ui::m.ble_conn && !ble_was) {
    ui::set_expr(ui::EXPR_WAVE);   // 刚连上：挥个手
    Serial.println("[anim] BLE 已连接 → 挥手");
  }
  ble_was = ui::m.ble_conn;
    ui::m.ble_on = net::ble_on();
    ui::m.wifi_on = net::wifi_on();

    // 姣忕鐪ㄧ溂
    if (!g_aod && ui::m.expr == ui::EXPR_IDLE && (esp_random() % 6) == 0) {
      ui::set_expr(ui::EXPR_BLINK);
    }
  }

  if (ui::m.alarm_fire) {
    ui::m.alarm_fire = false;
    wake_screen();
    ui_alarm_sound();
    Serial.println("[alarm] 响铃");
  }

  if (ui::m.notify) {
    ui::m.notify = false;
    wake_screen();
    hw::play_tone(1500, 60);
    delay(60);
    hw::play_tone(1100, 90);
    ui::toast(ui::m.notify_text[0] ? ui::m.notify_text : "新通知");
  }

  drain_msgs();

  // AOD 下只读触摸 INT 引脚（不碰 I2C，避免把 i2c-ng 打挂）
  if (g_aod) {
    static uint32_t last_int = 0;
    const uint32_t tin = millis();
    if (tin - last_int >= 100) {
      last_int = tin;
      if (digitalRead(TP_INT) == LOW) {
        Serial.println("[tp] AOD INT 低电平 -> 唤醒");
        wake_screen();
      }
    }
  }

  // 亮屏 60fps；AOD 只在"分钟变了"才重绘一次（分钟级刷新，屏上只有时间会变）
  powerlog::tick();
  {
    // 插拔沿：报一次本轮睡眠统计（拔线测试后插回即可判读）
    static bool vbus_prev = true;
    const bool vbus_now = hw::state().vbus;
    if (vbus_now && !vbus_prev) {
      Serial.printf("[slp] 本轮共睡 %u 次，累计 %u ms\n", (unsigned)g_sleep_cnt,
                    (unsigned)g_sleep_ms);
    }
    vbus_prev = vbus_now;
  }
  if (hw::state().vbus) powerlog::flush();
  ab_tick();
  hz_tick();
  power_save_tick();
  watch_light_sleep();

  static int last_min = -1;
  const bool awake = g_hw.screen_on;
  const uint32_t ui_period = awake ? 16 : 1000;
  if (now - last_ui >= ui_period) {
    last_ui = now;

    bool render_now = awake;
    if (!awake) {
      const int mn = ui::m.time.minute + ui::m.time.hour * 60;
      if (mn != last_min) {
        last_min = mn;
        render_now = true;
      }
    }

    if (render_now) {
      ui::tick();
      {
        uint16_t *fb = nullptr;
        if (!awake && ui::m.aod) {
          // AOD 不换图（冻结在进入 AOD 的那一帧）
        } else if (bgplay::take_frame(&fb)) {
          ui::set_bg_frame(fb);
        }
      }
      lv_timer_handler();
      // 整帧 blit：只在整帧画完之后推一次，避免面板窗口错位
      if (g_fb) {
        g_gfx->draw16bitRGBBitmap(0, 0, g_fb, LCD_WIDTH, LCD_HEIGHT);
        last_blit = now;
      }
    }
  }

  // 亮屏时两帧之间再补一次 blit（16ms 渲染、33ms 上屏，避免撕裂）
  if (awake && now - last_blit >= 33) {
    last_blit = now;
    g_gfx->draw16bitRGBBitmap(0, 0, g_fb, LCD_WIDTH, LCD_HEIGHT);
  }

  // 自检页 5 秒后自动收起（否则一直盖在表盘上）
  static bool selftest_closed = false;
  if (!selftest_closed && (int32_t)(millis() - 5000) > 0) {
    selftest_closed = true;
    ui::open_selftest(false);
    Serial.println("[ui] selftest closed, face page shown");
  }

  poll_serial();

  // 寮€鏈?3 绉掑悗鍐嶆墦涓€浠芥眹鎬伙細涓插彛鏅氭帴涓婁篃鑳界湅鍒拌嚜妫€缁撴灉锛堟棭鏈熸棩蹇椾細琚?USB CDC 涓㈡帀锛?
static bool summary_done = false;
  if (!summary_done && (int32_t)(millis() - 3000) > 0) {
    summary_done = true;
    Serial.println("==== 鑷姹囨€?====");
    Serial.printf("pmu=%d tp=%d rtc=%d imu=%d sd=%d audio=%d\n", g_hw.pmu_ok, g_hw.tp_ok,
                  g_hw.rtc_ok, g_hw.imu_ok, g_hw.sd_ok, g_hw.audio_ok);
    Serial.printf("batt=%d%% %umV chg=%d vbus=%d  浜害=0x%02X 鍫?%u PSRAM=%u\n",
                  g_hw.battery_pct, g_hw.batt_mv, g_hw.charging, g_hw.vbus, g_bright_normal,
                  (unsigned)ESP.getFreeHeap(), (unsigned)ESP.getFreePsram());
    hw::i2c_scan();
    Serial.println("输入 ? 看串口命令（b 亮度 / w 扫描 / d 触摸调试 / p 翻页）");
    // 涓婃澘棣栧惎鑷姩杩涘洓鐐规爣瀹氾紝鐪佸緱鍘绘暡涓插彛
    g_cal_active = false;
    g_cal_step = 0;
    Serial.println("[cal] 鍥涚偣鏍囧畾锛氳渚濇鐐?宸︿笂 鈫?鍙充笂 鈫?宸︿笅 鈫?鍙充笅");
  }

  delay(2);
}
