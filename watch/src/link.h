// 连接层：BLE(NUS) 常连 + WiFi STA 常关联，同一 2.4G 射频靠 coex 分时。
#pragma once

namespace net {

void init();

void poll();

// AOD 低功耗：关掉 WiFi 射频与重连计时；唤醒时再打开
void set_low_power(bool on);

// 功耗实验用：停/启 BLE 广播
void adv_stop();
void adv_start();
bool adv_state();
void adv_restart();
void clear_bonds();
bool low_power();  // 20ms 调一次：驱动 BLE 通知队列、录音、心跳

bool ble_on();
bool wifi_on();
void status(bool &ble_conn, bool &wifi_conn);

// 首次配网：BLE 下发 SSID/密码
void connect_wifi(const char *ssid, const char *pwd);

// 桥地址 / token（串口或 BLE 下发）
void tcp_test();
void set_host(const char *host);
void set_token(const char *token);

// 语音：true 开始录音，false 停止并上传
void request_voice(bool start);

// 手表 → 手机的一条 JSON（NUS 通知）
void send(const char *json);

}  // namespace net
