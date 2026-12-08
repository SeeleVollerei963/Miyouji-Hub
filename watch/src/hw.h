// 硬件层：把板子上"有名字的元件"逐个打开并维持状态。
// 设计原则：任何一个器件失败都不能让整机起不来——记录 ok 标志，UI 里显示"未接"。
#pragma once
#include <Arduino.h>

struct HwStatus {
  bool tp_ok = false;
  bool pmu_ok = false;
  bool rtc_ok = false;
  bool imu_ok = false;
  bool sd_ok = false;
  bool audio_ok = false;

  int battery_pct = -1;   // -1 = 未知
  uint16_t batt_mv = 0;
  bool charging = false;
  bool vbus = false;

  int steps = 0;
  float ax = 0, ay = 0, az = 0;

  bool face_up = true;    // 抬腕判定用
  bool screen_on = true;
  uint8_t bright = 0xD0;  // 55% 左右
};

extern HwStatus g_hw;

namespace hw {

inline HwStatus &state() { return g_hw; }

// 共享 I2C 互斥：所有摸总线的调用都要包起来（BLE 回调、loop、worker 三路并发）
void i2c_guard_init();
int i2c_lock();    // 0=ok
int i2c_unlock();  // 0=ok


struct Time {
  uint16_t year;
  uint8_t month, day, hour, minute, second, week;
};

bool init_pmu();
bool init_rtc();
bool init_imu();
bool init_sd();
bool init_audio();
void init_buttons();
void i2c_scan();
void pmu_dump(void);
bool pmu_mic_power(void);  // 打印共享 I2C 上应答的地址（排查"某器件不响应"用）

void steps_zero();
void poll_fast();  // 20ms：IMU / 按键 / 抬腕
void poll_slow();  // 1s：PMU / RTC

typedef void (*BrightnessFn)(uint8_t);
void set_brightness(uint8_t v);
void set_brightness_cb(BrightnessFn fn);
// 真正开关面板（displayOff 比亮度 0 更省电）
using DisplayFn = void (*)(bool on);
void set_display_cb(DisplayFn fn);
void display(bool on);
void screen_off(bool off);
void power_off();

bool rtc_get(Time &t);
bool rtc_set(const Time &t);

// 录音（ES7210 双麦 → I2S RX），供 link 层的"按住说话"用
bool rec_start();
size_t rec_read(uint8_t *out, size_t max_bytes);  // 阻塞读一段原始 PCM
void rec_stop();

void audio_pa(bool on);
bool es_reg_read(uint8_t reg, uint8_t *out);
void beep(uint16_t freq_ms);
bool play_wav(const uint8_t *data, size_t len);
bool play_tone(uint16_t hz, uint16_t ms);

// 按键事件
enum BtnEvent : uint8_t { BTN_NONE, BTN_BOOT_SHORT, BTN_BOOT_LONG, BTN_PWR_SHORT, BTN_PWR_LONG };
BtnEvent take_button_event();

}  // namespace hw
