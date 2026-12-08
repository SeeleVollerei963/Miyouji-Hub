// 硬件层：把板子上每个"有名字的元件"逐个点开并维持状态。
// 原则：任何器件失败都不能拖垮整机 —— 只记 ok 标志，UI 里显示"未接"。
#include "hw.h"

#include <SensorPCF85063.hpp>
#include <SensorQMI8658.hpp>
#include <Wire.h>
#include <ESP_I2S.h>
#include <SD_MMC.h>
#include <XPowersLib.h>

#include <math.h>
#include <freertos/FreeRTOS.h>
#include <freertos/semphr.h>

#include "board_pins.h"
#include "es8311.h"

HwStatus g_hw;

namespace {
SemaphoreHandle_t g_i2c_mtx = nullptr;
}

namespace hw {
void i2c_guard_init() {
  if (!g_i2c_mtx) g_i2c_mtx = xSemaphoreCreateRecursiveMutex();
}
int i2c_lock() {
  if (!g_i2c_mtx) return 0;
  return xSemaphoreTakeRecursive(g_i2c_mtx, pdMS_TO_TICKS(500)) == pdTRUE ? 0 : -1;
}
int i2c_unlock() {
  if (!g_i2c_mtx) return 0;
  return xSemaphoreGiveRecursive(g_i2c_mtx) == pdTRUE ? 0 : -1;
}
}  // namespace hw

namespace {

XPowersPMU pmu;
SensorPCF85063 rtc;
SensorQMI8658 qmi;
es8311_handle_t es = nullptr;
bool g_disable_es7210 = true;  // 诊断：先不初始化 ES7210，验证是否是它搅乱 I2S 时钟
I2SClass i2s;

bool pmu_inited = false;
bool rtc_inited = false;
bool imu_inited = false;
bool audio_inited = false;

// 屏幕亮度回调：屏幕对象在 main.cpp，硬件层不直接依赖 GFX 类型
hw::BrightnessFn g_bright_fn = nullptr;
hw::DisplayFn g_display_fn = nullptr;

// --- 按键去抖 / 长按 ---
struct BtnState {
  uint8_t pin;
  bool active_high;
  bool pressed = false;
  uint32_t down_ms = 0;
  bool long_fired = false;
};

BtnState btn_boot{BTN_BOOT, false};  // BOOT 低有效
BtnState btn_pwr{BTN_PWR, true};     // PWR 高有效
hw::BtnEvent pending_event = hw::BTN_NONE;

// --- 计步（SensorLib 没有计步器，自己做峰值检测）---
uint32_t step_last_ms = 0;
bool step_armed = false;
float step_prev_mag = 1.0f;

bool button_down(BtnState &b) {
  int v = digitalRead(b.pin);
  return b.active_high ? (v == HIGH) : (v == LOW);
}

void button_poll(BtnState &b, hw::BtnEvent short_ev, hw::BtnEvent long_ev) {
  bool now = button_down(b);
  uint32_t ms = millis();
  if (now && !b.pressed) {
    b.pressed = true;
    b.down_ms = ms;
    b.long_fired = false;
  } else if (now && b.pressed) {
    if (!b.long_fired && ms - b.down_ms > 1200) {
      b.long_fired = true;
      pending_event = long_ev;
    }
  } else if (!now && b.pressed) {
    b.pressed = false;
    if (!b.long_fired) pending_event = short_ev;
  }
}

void pa_ctrl(bool on) { digitalWrite(AUDIO_PA_CTRL, on ? HIGH : LOW); }

// 1 kHz 正弦表（128 点，-32767..32767）
const int16_t SINE[128] = {
    0,     1608,  3212,  4808,  6393,  7962,  9512,  11039, 12540, 14010, 15446, 16846,
    18204, 19519, 20787, 22005, 23170, 24279, 25330, 26319, 27245, 28106, 28898, 29621,
    30273, 30852, 31356, 31785, 32137, 32412, 32609, 32728, 32767, 32728, 32609, 32412,
    32137, 31785, 31356, 30852, 30273, 29621, 28898, 28106, 27245, 26319, 25330, 24279,
    23170, 22005, 20787, 19519, 18204, 16846, 15446, 14010, 12540, 11039, 9512,  7962,
    6393,  4808,  3212,  1608,  0,     -1608, -3212, -4808, -6393, -7962, -9512, -11039,
    -12540, -14010, -15446, -16846, -18204, -19519, -20787, -22005, -23170, -24279, -25330,
    -26319, -27245, -28106, -28898, -29621, -30273, -30852, -31356, -31785, -32137, -32412,
    -32609, -32728, -32767, -32728, -32609, -32412, -32137, -31785, -31356, -30852, -30273,
    -29621, -28898, -28106, -27245, -26319, -25330, -24279, -23170, -22005, -20787, -19519,
    -18204, -16846, -15446, -14010, -12540, -11039, -9512, -7962, -6393, -4808, -3212, -1608};

}  // namespace

namespace hw {
namespace {
// 小 RAII：进作用域加锁，出作用域解锁，递归锁所以可嵌套
struct I2cGuard {
  I2cGuard() { i2c_lock(); }
  ~I2cGuard() { i2c_unlock(); }
};
}  // namespace

// ------------------------------------------------------------------ 电源 ---
bool init_pmu() {
  I2cGuard g;
  if (!pmu.begin(Wire, AXP2101_SLAVE_ADDRESS, IIC_SDA, IIC_SCL)) {
    g_hw.pmu_ok = false;
    return false;
  }
  pmu_inited = true;
  g_hw.pmu_ok = true;

  pmu.setChargeTargetVoltage(XPOWERS_AXP2101_CHG_VOL_4V2);
  pmu.setChargerConstantCurr(XPOWERS_AXP2101_CHG_CUR_500MA);
  pmu.enableBattVoltageMeasure();
  pmu.enableVbusVoltageMeasure();
  pmu.enableSystemVoltageMeasure();

  g_hw.battery_pct = pmu.getBatteryPercent();
  g_hw.batt_mv = pmu.getBattVoltage();
  g_hw.charging = pmu.isCharging();
  g_hw.vbus = pmu.isVbusIn();
  Serial.printf("[pmu] %d%% %umV chg=%d vbus=%d\n", g_hw.battery_pct, g_hw.batt_mv,
                g_hw.charging, g_hw.vbus);
  return true;
}

void power_off() {
  I2cGuard g;
  if (!pmu_inited) return;
  pmu.shutdown();
}

// 共享 I2C 上到底有哪些器件在应答：排障第一步永远是先扫总线

// ------------------------------------------------------- PMU 供电（麦克风） ---
void pmu_dump(void) {
  I2cGuard g;
  Serial.printf("[pmu] aldo1=%d aldo2=%d aldo3=%d aldo4=%d bldo1=%d bldo2=%d\n",
                pmu.isEnableALDO1(), pmu.isEnableALDO2(), pmu.isEnableALDO3(),
                pmu.isEnableALDO4(), pmu.isEnableBLDO1(), pmu.isEnableBLDO2());
  Serial.printf("[pmu] aldo1=%dmV aldo2=%dmV aldo3=%dmV aldo4=%dmV\n", pmu.getALDO1Voltage(),
                pmu.getALDO2Voltage(), pmu.getALDO3Voltage(), pmu.getALDO4Voltage());
}

bool pmu_mic_power(void) {
  I2cGuard g;
  bool a = pmu.setALDO1Voltage(3300) && pmu.enableALDO1();
  bool b = pmu.setALDO2Voltage(3300) && pmu.enableALDO2();
  delay(30);
  Serial.printf("[pmu] 打开 ALDO1/2 3.3V: %d %d\n", a, b);
  pmu_dump();
  return a || b;
}

void i2c_scan() {
  I2cGuard g;
  int found = 0;
  Serial.print("[i2c] 应答地址:");
  for (uint8_t a = 0x08; a < 0x78; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      Serial.printf(" 0x%02X", a);
      found++;
    }
  }
  Serial.printf("  共 %d 个\n", found);
}

// ------------------------------------------------------------------ RTC ---
bool init_rtc() {
  I2cGuard g;
  if (!rtc.begin(Wire, IIC_SDA, IIC_SCL)) {
    g_hw.rtc_ok = false;
    Serial.println("[rtc] PCF85063 未响应");
    return false;
  }
  rtc_inited = true;
  g_hw.rtc_ok = true;
  RTC_DateTime d = rtc.getDateTime();
  Serial.printf("[rtc] %04d-%02d-%02d %02d:%02d:%02d\n", d.getYear(), d.getMonth(), d.getDay(),
                d.getHour(), d.getMinute(), d.getSecond());
  return true;
}

bool rtc_get(Time &t) {
  I2cGuard g;
  if (!rtc_inited) return false;
  RTC_DateTime d = rtc.getDateTime();
  t.year = d.getYear();
  t.month = d.getMonth();
  t.day = d.getDay();
  t.hour = d.getHour();
  t.minute = d.getMinute();
  t.second = d.getSecond();
  t.week = d.getWeek();
  return true;
}

bool rtc_set(const Time &t) {
  I2cGuard g;
  if (!rtc_inited) return false;
  rtc.setDateTime((uint16_t)t.year, (uint8_t)t.month, (uint8_t)t.day, (uint8_t)t.hour,
                  (uint8_t)t.minute, (uint8_t)t.second);
  return true;
}

// ------------------------------------------------------------------ IMU ---
bool init_imu() {
  I2cGuard g;
  if (!qmi.begin(Wire, QMI8658_L_SLAVE_ADDRESS, IIC_SDA, IIC_SCL)) {
    // 有的板子 SA0 接地，退到 0x6A 再试一次
    if (!qmi.begin(Wire, QMI8658_L_SLAVE_ADDRESS - 1, IIC_SDA, IIC_SCL)) {
      g_hw.imu_ok = false;
      Serial.println("[imu] QMI8658 未响应");
      return false;
    }
  }
  qmi.configAccelerometer(SensorQMI8658::ACC_RANGE_4G, SensorQMI8658::ACC_ODR_250Hz,
                          SensorQMI8658::LPF_MODE_0);
  qmi.enableAccelerometer();
  qmi.configGyroscope(SensorQMI8658::GYR_RANGE_512DPS, SensorQMI8658::GYR_ODR_224_2Hz,
                      SensorQMI8658::LPF_MODE_0);
  qmi.enableGyroscope();
  imu_inited = true;
  g_hw.imu_ok = true;
  Serial.println("[imu] ok");
  return true;
}

void init_buttons() {
  pinMode(BTN_BOOT, INPUT_PULLUP);
  pinMode(BTN_PWR, INPUT);  // PWR 由 AXP2101 上拉
  // 极性自校准：以"开机瞬间的电平"当作松开态，避免 PWR 浮空高电平被当成一直按住
  delay(20);
  {
    const int lv_boot = digitalRead(BTN_BOOT);
    const int lv_pwr = digitalRead(BTN_PWR);
    btn_boot.active_high = (lv_boot == LOW);
    btn_pwr.active_high = (lv_pwr == LOW);
    Serial.printf("[key] idle boot=%d pwr=%d -> 按下=%s/%s\n", lv_boot, lv_pwr,
                  btn_boot.active_high ? "低" : "高", btn_pwr.active_high ? "低" : "高");
  }
}

// ------------------------------------------------------------------ SD ---
bool init_sd() {
  SD_MMC.setPins(SDMMC_CLK, SDMMC_CMD, SDMMC_DATA);
  bool ok = SD_MMC.begin("/sdcard", true /* 1-bit 模式 */, false, 20000);
  g_hw.sd_ok = ok;
  Serial.printf("[sd] %s %lluMB\n", ok ? "ok" : "fail",
                ok ? SD_MMC.cardSize() / (1024ULL * 1024ULL) : 0ULL);
  return ok;
}

// ------------------------------------------------------------------ 音频 ---

// ------------------------------------------------------------------ ES7210 ---
// 双麦 ADC（0x40）。它是 I2S 从机，MCLK/SCLK/LRCK 由 ES8311 侧给出。
static bool es7210_wr(uint8_t reg, uint8_t val) {
  Wire.beginTransmission(0x40);
  Wire.write(reg);
  Wire.write(val);
  return Wire.endTransmission() == 0;
}

static bool es7210_init() {
  bool ok = true;
  ok &= es7210_wr(0x00, 0xFF);  // 软复位
  delay(10);
  ok &= es7210_wr(0x00, 0x41);
  ok &= es7210_wr(0x01, 0x3F);  // 先关时钟
  ok &= es7210_wr(0x08, 0x00);  // 从机模式
  ok &= es7210_wr(0x09, 0x30);  // 状态机周期
  ok &= es7210_wr(0x0A, 0x30);
  ok &= es7210_wr(0x23, 0x2A);  // HPF
  ok &= es7210_wr(0x22, 0x0A);
  ok &= es7210_wr(0x20, 0x0A);
  ok &= es7210_wr(0x21, 0x2A);
  ok &= es7210_wr(0x11, 0x60);  // I2S 标准格式 + 16bit
  ok &= es7210_wr(0x01, 0x00);  // 开时钟
  ok &= es7210_wr(0x06, 0x00);
  ok &= es7210_wr(0x40, 0x43);
  ok &= es7210_wr(0x47, 0x08);  // MIC1 上电
  ok &= es7210_wr(0x48, 0x08);  // MIC2
  ok &= es7210_wr(0x43, 0x1F);  // 增益 0dB
  ok &= es7210_wr(0x44, 0x1F);
  ok &= es7210_wr(0x40, 0x43);
  ok &= es7210_wr(0x00, 0x71);
  ok &= es7210_wr(0x00, 0x41);
  Serial.printf("[audio] ES7210 init %s\n", ok ? "ok" : "部分寄存器 NACK");
  return ok;
}

bool init_audio() {
  pinMode(AUDIO_PA_CTRL, OUTPUT);
  pa_ctrl(true);   // 与厂商例程一致：上电即开功放并保持
  delay(10);

  i2s.setPins(AUDIO_BCLK, AUDIO_LRCK, AUDIO_DOUT, AUDIO_DIN, AUDIO_MCLK);
  const bool i2s_ok = i2s.begin(I2S_MODE_STD, 16000, I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_STEREO,
                 I2S_STD_SLOT_BOTH);
  Serial.printf("[audio] i2s.begin 返回 %d, mclk=%d\n", (int)i2s_ok, AUDIO_MCLK);
  if (!i2s_ok) {
    Serial.println("[audio] i2s begin 失败");
    return false;
  }

  es = es8311_create(0, ES8311_ADDRRES_0);
  if (!es) {
    Serial.println("[audio] es8311 create 失败");
    return false;
  }
  const es8311_clock_config_t clk = {
      .mclk_inverted = false,
      .sclk_inverted = false,
      .mclk_from_mclk_pin = true,
      .mclk_frequency = 16000 * 256,
      .sample_frequency = 16000,
  };
  if (es8311_init(es, &clk, ES8311_RESOLUTION_16, ES8311_RESOLUTION_16) != ESP_OK) {
    Serial.println("[audio] es8311 init 失败");
    return false;
  }
  es8311_sample_frequency_config(es, clk.mclk_frequency, clk.sample_frequency);
  es8311_microphone_config(es, false);
  es8311_voice_volume_set(es, 85, nullptr);

  if (!g_disable_es7210) es7210_init();  // 双麦 ADC；诊断用开关，避免它抢 I2S 时钟

  audio_inited = true;
  g_hw.audio_ok = true;
  Serial.println("[audio] ok");
  return true;
}




void audio_pa(bool on) { (void)on; pa_ctrl(audio_inited); }  // 常开，避免每次播放切换

bool play_tone(uint16_t hz, uint16_t ms) {
  if (!audio_inited) return false;
  audio_pa(true);
  const int frames = ms * 16;  // 16kHz，每毫秒 16 个采样
  int phase = 0;
  const int step = max(1, (int)((hz * 128.0f) / 16000.0f + 0.5f));
  const int total = frames * 4;
  int16_t *big = (int16_t *)heap_caps_malloc(total, MALLOC_CAP_SPIRAM);
  if (!big) return false;
  for (int i = 0; i < frames; i++) {
    big[i * 2] = SINE[phase];
    big[i * 2 + 1] = big[i * 2];
    phase = (phase + step) & 127;
  }
  size_t wrote = 0;
  wrote = i2s.write((uint8_t *)big, total);
  Serial.printf("[audio] tone %d Hz 写 %u/%d 字节\n", hz, (unsigned)wrote, total);
  heap_caps_free(big);
  audio_pa(false);
  return true;
}


bool play_wav(const uint8_t *data, size_t len) {
  if (!audio_inited || !data || len < 44) return false;
  // 只认 16bit PCM 的 WAV：跳过头部，找 data 块
  size_t off = 12;
  size_t data_off = 0, data_len = 0;
  while (off + 8 <= len) {
    uint32_t sz = *(const uint32_t *)(data + off + 4);
    if (memcmp(data + off, "data", 4) == 0) {
      data_off = off + 8;
      data_len = sz;
      break;
    }
    off += 8 + sz + (sz & 1);
  }
  if (data_off == 0 || data_len == 0) {
    data_off = 44;
    data_len = len - 44;
  }
  if (data_off + data_len > len) data_len = len - data_off;

  audio_pa(true);
  const size_t chunk = 2048;
  for (size_t p = 0; p + 4 <= data_len; p += chunk) {
    size_t n = min(chunk, data_len - p);
    i2s.write((uint8_t *)(data + data_off + p), n);
  }
  audio_pa(false);
  return true;
}

bool rec_start() {
  if (!audio_inited) return false;
  pa_ctrl(false);  // 录音时关功放，防啸叫
  return true;
}

size_t rec_read(uint8_t *out, size_t max_bytes) {
  if (!audio_inited || !out) return 0;
  return i2s.readBytes((char *)out, max_bytes);
}

void rec_stop() { pa_ctrl(false); }

// ------------------------------------------------------------------ 采样 ---
void steps_zero() {
  g_hw.steps = 0;
  step_last_ms = millis();
}

void poll_fast() {
  static uint32_t last_imu = 0;
  uint32_t ms = millis();

  button_poll(btn_boot, BTN_BOOT_SHORT, BTN_BOOT_LONG);
  button_poll(btn_pwr, BTN_PWR_SHORT, BTN_PWR_LONG);

  if (imu_inited && ms - last_imu >= 20) {
    last_imu = ms;
    float ax, ay, az;
    i2c_lock();
    const bool imu_ok_now = qmi.getAccelerometer(ax, ay, az);
    i2c_unlock();
    if (imu_ok_now) {
      g_hw.ax = ax;
      g_hw.ay = ay;
      g_hw.az = az;
      // 表盘朝上：z 明显为正（单位 g）
      g_hw.face_up = az > 0.55f;

      const float mag = sqrtf(ax * ax + ay * ay + az * az);
      // 简易步态检测：过阈上升沿 + 300ms 死区
      if (mag > 1.25f && step_prev_mag <= 1.25f && ms - step_last_ms > 300) {
        g_hw.steps++;
        step_last_ms = ms;
      }
      step_prev_mag = mag;
    }
  }
}

void poll_slow() {
  I2cGuard g;
  if (pmu_inited) {
    g_hw.battery_pct = pmu.getBatteryPercent();
    g_hw.batt_mv = pmu.getBattVoltage();
    g_hw.charging = pmu.isCharging();
    g_hw.vbus = pmu.isVbusIn();
  }
}

void set_brightness(uint8_t v) {
  g_hw.bright = v;
  if (g_bright_fn) g_bright_fn(v);
}

void set_brightness_cb(BrightnessFn fn) { g_bright_fn = fn; }

void set_display_cb(DisplayFn fn) { g_display_fn = fn; }
void display(bool on) {
  if (g_display_fn) g_display_fn(on);
}

void screen_off(bool off) {
  g_hw.screen_on = !off;
  if (g_bright_fn) g_bright_fn(off ? 0 : g_hw.bright);
}

BtnEvent take_button_event() {
  BtnEvent e = pending_event;
  pending_event = BTN_NONE;
  return e;
}

}  // namespace hw
