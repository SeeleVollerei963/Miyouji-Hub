// 连接层实现：BLE NUS + WiFi STA 双待。
// 线程模型：
//   - BLE 回调（NimBLE host task）只做"解析 + 投递 msg"，绝不碰 LVGL、不做 HTTP；
//   - 一个 net_worker 任务（core 0）负责所有阻塞的 HTTP（/events、/voice、/tts）与配网；
//   - loop 只跑 wifi 重试、录音泵、心跳，全部非阻塞。
#include "link.h"
#include <nimble/nimble/host/include/host/ble_hs.h>

#include <Arduino.h>
#include <ArduinoJson.h>
#include <HTTPClient.h>
#include <NimBLEDevice.h>
#include <Preferences.h>
#include <WiFi.h>
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>

#include "hw.h"
#include "msg.h"
#include "ui.h"

namespace net {
namespace {

void wifi_suspend();
uint32_t g_wifi_force_until = 0;

constexpr const char *NUS_SVC = "6E400001-B5A3-F393-E0A9-E50E24DCCA9E";
constexpr const char *NUS_RX = "6E400002-B5A3-F393-E0A9-E50E24DCCA9E";  // 手机 → 表
constexpr const char *NUS_TX = "6E400003-B5A3-F393-E0A9-E50E24DCCA9E";  // 表 → 手机

constexpr size_t REC_MAX_BYTES = 96 * 1024;  // 3 秒 16k/16bit
constexpr size_t LINE_BUF = 512;

NimBLEServer *g_server = nullptr;
NimBLECharacteristic *g_tx = nullptr;
NimBLECharacteristic *g_rx = nullptr;
uint16_t g_conn = 0;
volatile bool g_ble_conn = false;
bool g_ble_started = false;

bool g_low_power = false;
bool g_wifi_started = false;
volatile bool g_wifi_conn = false;
uint32_t g_next_wifi_try = 0;
uint32_t g_poll_gap = 60000;
uint32_t g_next_heartbeat = 0;
uint32_t g_next_events_check = 0;
int g_seq = 0;

char g_line[LINE_BUF];
size_t g_line_len = 0;

// 录音（loop 侧泵）
uint8_t *g_rec = nullptr;
size_t g_rec_len = 0;
bool g_recording = false;
uint32_t g_rec_deadline = 0;

// 交给 worker 的一次性请求（单生产者：BLE 任务 / loop；单消费者：worker）
volatile bool g_upload_req = false;
volatile bool g_tts_req = false;
volatile bool g_wifi_req = false;
char g_tts_text[96];
char g_wifi_ssid[33];
char g_wifi_pwd[65];

Preferences g_prefs;

String host() { return g_prefs.getString("host", "192.168.1.13:8088"); }
String token() { return g_prefs.getString("token", "seele"); }

void notify_ui(const char *json) {
  if (!g_tx || !g_ble_conn) return;
  g_tx->setValue((uint8_t *)json, strlen(json));
  g_tx->notify();
}

// ---------------------------------------------------------------- 请求桥的 ---

// 桥的事件名翻成中文；未知事件直接显示原名
static const char *zh_event(const char *name) {
  if (!name) return "";
  if (!strcmp(name, "dragon.end")) return "委托完成";
  if (!strcmp(name, "resin.full")) return "树脂已满";
  if (!strcmp(name, "resin.half")) return "树脂过半";
  if (!strcmp(name, "stamina.full")) return "体力已满";
  if (!strcmp(name, "expedition.end")) return "派遣完成";
  if (!strcmp(name, "watch.wake")) return "手表唤醒";
  if (!strcmp(name, "watch.boot")) return "手表开机";
  if (!strcmp(name, "watch.sleep")) return "手表休眠";
  return name;
}

static int kind_of(const char *name) {
  if (!name) return 0;
  if (!strcmp(name, "resin.full") || !strcmp(name, "resin.half")) return 1;
  if (!strcmp(name, "stamina.full")) return 2;
  return 0;
}

void http_get_events() {
  if (!g_wifi_conn) return;
  const String h = host();
  const String tk = token();
  char url[256];
  snprintf(url, sizeof(url), "http://%s/events?since=%d&token=%s", h.c_str(), g_seq, tk.c_str());

  HTTPClient http;
  http.setTimeout(4000);
  http.setConnectTimeout(2000);
  if (!http.begin(url)) return;
  const int code = http.GET();
  if (code != 200) {
    Serial.printf("[events] GET 失败 code=%d，3 秒后重试\n", code);
    http.end();
    g_next_events_check = millis() + 3000;
    return;
  }
  // 只接受合理长度，避免 error page 把堆吃光
  const int want = http.getSize();
  if (want > 64 * 1024) {
    http.end();
    return;
  }
  String dateHdr = http.header("Date");
  String body = http.getString();
  http.end();

  // 用响应头 Date 同步 RTC（不依赖 NTP）
  if (dateHdr.length() > 0) Serial.printf("[rtc] Date=\"%s\"\n", dateHdr.c_str());
  if (dateHdr.length() > 20) {
    static bool rtc_synced = false;
    if (!rtc_synced) {
      struct tm tm;
      memset(&tm, 0, sizeof(tm));
      if (strptime(dateHdr.c_str(), "%a, %d %b %Y %H:%M:%S", &tm)) {
        tm.tm_isdst = 0;
        time_t t = mktime(&tm);            // GMT
        t += 8 * 3600;                     // 东八区
        struct tm lt;
        localtime_r(&t, &lt);
        hw::Time tt{};
        tt.year = lt.tm_year + 1900;
        tt.month = lt.tm_mon + 1;
        tt.day = lt.tm_mday;
        tt.hour = lt.tm_hour;
        tt.minute = lt.tm_min;
        tt.second = lt.tm_sec;
        if (tt.year >= 2024) {
          hw::rtc_set(tt);
          rtc_synced = true;
          Serial.printf("[rtc] 用 HTTP Date 同步 -> %04d-%02d-%02d %02d:%02d\n",
                        tt.year, tt.month, tt.day, tt.hour, tt.minute);
        }
      }
    }
  }

  JsonDocument doc;
  if (deserializeJson(doc, body)) return;

  // 桥带了服务器时间 → 直接写 RTC（不依赖 NTP / Date 头）
  long nowEpoch = doc["now"] | 0L;
  if (nowEpoch > 1700000000L) {
    time_t t = (time_t)nowEpoch + 8 * 3600;   // 东八区
    struct tm lt;
    localtime_r(&t, &lt);
    hw::Time tt{};
    tt.year = lt.tm_year + 1900;
    tt.month = lt.tm_mon + 1;
    tt.day = lt.tm_mday;
    tt.hour = lt.tm_hour;
    tt.minute = lt.tm_min;
    tt.second = lt.tm_sec;
    hw::Time cur{};
    if (!hw::rtc_get(cur) || cur.year < 2024) {
      hw::rtc_set(tt);
      Serial.printf("[rtc] 桥时间同步 -> %04d-%02d-%02d %02d:%02d\n",
                    tt.year, tt.month, tt.day, tt.hour, tt.minute);
    }
  }
  // 桥的 schema：{"ok":true,"events":[{"id":1,"event":"dragon.x","message":"..."}]}
  static bool first_sync = true;
  JsonArray arr = doc["events"].as<JsonArray>();
  int n = 0;
  int max_id = g_seq;
  int last_id = -1;
  for (JsonObject ev : arr) {
    const int id = ev["id"] | 0;
    if (id > max_id) max_id = id;
    if (id > last_id) last_id = id;
  }
  for (JsonObject ev : arr) {
    const int id = ev["id"] | 0;
    const char *name = ev["event"] | "";
    if (first_sync) {
      // 首次连上桥：只把最新一条放到表盘上，历史不要刷屏
      if (id == last_id && name[0]) {
        msg::event(zh_event(name), kind_of(name));
        n++;
      }
      continue;
    }
    if (id <= g_seq) continue;
    if (name[0]) {
      msg::event(zh_event(name), kind_of(name));
      n++;
    }
  }
  g_seq = max_id;
  first_sync = false;
  Serial.printf("[events] seq=%d new=%d\n", g_seq, n);
}

void upload_voice() {
  if (!g_rec || g_rec_len == 0) return;
  const String h = host();
  const String tk = token();
  char url[192];
  snprintf(url, sizeof(url), "http://%s/voice?token=%s", h.c_str(), tk.c_str());

  HTTPClient http;
  http.setTimeout(12000);
  http.setConnectTimeout(2000);
  if (!http.begin(url)) return;
  http.addHeader("Content-Type", "application/octet-stream");
  const int code = http.POST(g_rec, g_rec_len);
  if (code == 200) {
    String body = http.getString();
    JsonDocument doc;
    if (!deserializeJson(doc, body)) {
      const char *text = doc["text"] | "";
      const char *reply = doc["reply"] | "";
      msg::reply(text, reply);
    }
  } else {
    Serial.printf("[voice] upload failed %d\n", code);
  }
  http.end();
}

// 下载 TTS 并**在 worker 任务里**播放，loop 不被音频阻塞
void fetch_and_play_tts(const char *text) {
  if (!text || !*text) return;
  const String h = host();
  const String tk = token();

  // 中文必须百分号编码，否则 URL 非法 -> http.begin 直接失败（之前就卡在这）
  char enc[3 * 128];
  size_t o = 0;
  for (const uint8_t *p = (const uint8_t *)text; *p && o < sizeof(enc) - 4; p++) {
    const uint8_t c = *p;
    if ((c >= '0' && c <= '9') || (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || c == '-' ||
        c == '_' || c == '.' || c == '~') {
      enc[o++] = (char)c;
    } else {
      static const char *hex = "0123456789ABCDEF";
      enc[o++] = '%';
      enc[o++] = hex[c >> 4];
      enc[o++] = hex[c & 0x0F];
    }
  }
  enc[o] = 0;

  char url[512];
  snprintf(url, sizeof(url), "http://%s/tts?text=%s&token=%s", h.c_str(), enc, tk.c_str());
  Serial.printf("[tts] GET %s\n", url);

  HTTPClient http;
  http.setTimeout(15000);
  http.setConnectTimeout(2000);
  if (!http.begin(url)) {
    Serial.println("[tts] begin 失败");
    return;
  }
  const int code = http.GET();
  if (code != 200) {
    Serial.printf("[tts] HTTP %d\n", code);
    http.end();
    return;
  }
  const int len = http.getSize();
  if (len <= 44 || len > 2 * 1024 * 1024) {
    Serial.printf("[tts] bad size %d\n", len);
    http.end();
    return;
  }
  uint8_t *buf = (uint8_t *)heap_caps_malloc(len, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
  if (!buf) {
    Serial.println("[tts] 没内存");
    http.end();
    return;
  }
  WiFiClient *st = http.getStreamPtr();
  const size_t got = st->readBytes(buf, len);
  http.end();
  Serial.printf("[tts] 收到 %u/%d 字节\n", (unsigned)got, len);
  if (got == (size_t)len) {
    Serial.println("[tts] 开始播放");
    hw::play_wav(buf, len);
    Serial.println("[tts] 播放结束");
  }
  heap_caps_free(buf);
}

void worker_task(void *) {
  Serial.println("[net] worker on core 0");
  for (;;) {
    if (g_wifi_req) {
      g_wifi_req = false;
      connect_wifi(g_wifi_ssid, g_wifi_pwd);
    }
    if (g_wifi_conn && (int32_t)(millis() - g_next_events_check) >= 0) {
      g_next_events_check = millis() + 60000;
      http_get_events();
    }
    if (g_upload_req) {
      g_upload_req = false;
      upload_voice();
    }
    if (g_tts_req) {
      g_tts_req = false;
      fetch_and_play_tts(g_tts_text);
    }
    vTaskDelay(pdMS_TO_TICKS(80));
  }
}

void on_json(JsonDocument &doc);  // 前置声明：RxCB 里要用

// ---------------------------------------------------------------- BLE 回调 ---

class RxCB : public NimBLECharacteristicCallbacks {
  void onWrite(NimBLECharacteristic *c, NimBLEConnInfo &info) override {
    (void)info;
    std::string v = c->getValue();
    for (char ch : v) {
      if (ch == '\n' || ch == '\r') {
        if (g_line_len > 0) {
          g_line[g_line_len] = 0;
          JsonDocument doc;
          if (!deserializeJson(doc, g_line)) on_json(doc);
          g_line_len = 0;
        }
      } else if (g_line_len < LINE_BUF - 1) {
        g_line[g_line_len++] = ch;
      }
    }
  }
};

class ServerCB : public NimBLEServerCallbacks {
  void onConnect(NimBLEServer *s, NimBLEConnInfo &info) override {
    (void)s;
    g_conn = info.getConnHandle();
    g_ble_conn = true;
    // 注意：不要在 BLE 回调里做 WiFi.disconnect(true)——它会阻塞 NimBLE host task，
    // 导致手机端服务发现迟迟完不成、一直卡在"连接中"。交给 net::poll() 下一拍处理。
    g_wifi_force_until = 0;
    NimBLEDevice::startAdvertising();  // 允许多个 central 连入（NimBLE 默认 3 路）
    Serial.printf("[ble] 已连接 handle=%d mtu=%d interval=%.2fms timeout=%dms\n",
                  g_conn, info.getMTU(), info.getConnInterval() * 1.25f, info.getConnTimeout() * 10);
    notify_ui("{\"t\":\"hello\",\"fw\":\"1.0.0\"}");
  }
  void onDisconnect(NimBLEServer *s, NimBLEConnInfo &info, int reason) override {
    (void)s;
    (void)info;
    (void)reason;
    g_ble_conn = false;
    g_conn = 0;
    NimBLEDevice::startAdvertising();
    Serial.printf("[net] BLE 断开（reason=0x%02x）→ 启用 WiFi 桥\n", reason);
    g_next_wifi_try = millis();
  }
};

RxCB g_rx_cb;
ServerCB g_server_cb;

int g_bus_begin_tries = 0;

void start_ble() {
  // BLE 已移除：通知只走 WiFi 桥
  g_ble_started = true;
}

void start_wifi() {
  if (g_wifi_started) return;
  if (!g_prefs.isKey("ssid")) {
    static bool said = false;
    if (!said) {
      said = true;
      Serial.println("[wifi] 未配网，等 BLE 下发 SSID");
    }
    return;
  }
  String ssid = g_prefs.getString("ssid", "");
  String pwd = g_prefs.getString("pwd", "");
  if (ssid.isEmpty()) return;
  WiFi.mode(WIFI_STA);
  // 省电会挂起收包，导致能连上但 TCP 不通 → 关掉
  WiFi.setSleep(WIFI_PS_NONE);
  WiFi.setAutoReconnect(true);
  // 固定 IP：避开 DHCP 租约冲突（.15 出现过 ARP 有、TCP 不通）
  if (!WiFi.config(IPAddress(192, 168, 1, 66), IPAddress(192, 168, 1, 1),
                   IPAddress(255, 255, 255, 0), IPAddress(192, 168, 1, 1))) {
    Serial.println("[wifi] 静态 IP 配置失败，回退 DHCP");
  }
  WiFi.begin(ssid.c_str(), pwd.c_str());
  g_wifi_started = true;
  Serial.printf("[wifi] connecting %s\n", ssid.c_str());
}

void on_json(JsonDocument &doc) {
  const char *t = doc["t"] | "";
  if (strcmp(t, "time") == 0) {
    hw::Time tt;
    time_t ts = doc["ts"] | 0;
    const int tz = doc["tz"] | 8;
    if (ts > 0) {
      ts += tz * 3600;
      struct tm tmv {};
      gmtime_r(&ts, &tmv);
      tt.year = tmv.tm_year + 1900;
      tt.month = tmv.tm_mon + 1;
      tt.day = tmv.tm_mday;
      tt.hour = tmv.tm_hour;
      tt.minute = tmv.tm_min;
      tt.second = tmv.tm_sec;
      tt.week = tmv.tm_wday;
    } else {
      tt.year = doc["y"] | 2026;
      tt.month = doc["mo"] | 1;
      tt.day = doc["d"] | 1;
      tt.hour = doc["h"] | 0;
      tt.minute = doc["mi"] | 0;
      tt.second = 0;
      tt.week = doc["w"] | 0;
    }
    // RTC 走 I2C，不碰 LVGL，可以直接在回调里写
    hw::rtc_set(tt);
  } else if (strcmp(t, "status") == 0) {
    // 纯数值写到模型里，loop 每 200ms 读一次，对齐的 int 写不会撕裂
    ui::m.resin_max = doc["max"] | ui::m.resin_max;
    ui::m.daily_done = doc["daily"] | ui::m.daily_done;
    ui::m.daily_max = doc["daily_max"] | ui::m.daily_max;
    ui::m.resin_full_in = doc["full_in"] | ui::m.resin_full_in;
    msg::resin(doc["resin"] | ui::m.resin);
    if (doc["skin"].is<const char *>()) {
      const char *s = doc["skin"];
      const char *names[4] = {"yusheng", "bishi", "sizhi", "sisheng"};
      for (int i = 0; i < 4; i++) {
        if (strcmp(s, names[i]) == 0) {
          msg::simple(msg::K_SKIN, (uint8_t)i);
          break;
        }
      }
    }
  } else if (strcmp(t, "event") == 0) {
    msg::event(doc["text"] | "事件", doc["kind"] | 2);
    notify_ui("{\"t\":\"ack\",\"ok\":true}");
  } else if (strcmp(t, "skin") == 0) {
    msg::simple(msg::K_SKIN, (uint8_t)(doc["idx"] | 0));
  } else if (strcmp(t, "voice") == 0) {
    const char *st = doc["state"] | "";
    if (strcmp(st, "start") == 0) {
      msg::simple(msg::K_VOICE_START);
    } else if (strcmp(st, "stop") == 0) {
      msg::simple(msg::K_VOICE_STOP);
    }
  } else if (strcmp(t, "tts") == 0) {
    // 不在回调里下载：把文本交给 worker
    if (!g_tts_req) {
      const char *text = doc["text"] | "";
      strncpy(g_tts_text, text, sizeof(g_tts_text) - 1);
      g_tts_text[sizeof(g_tts_text) - 1] = 0;
      g_tts_req = true;
    }
  } else if (strcmp(t, "wifi") == 0) {
    g_wifi_force_until = millis() + 30000;  // 下发后 30 秒内允许 WiFi 起来，别被 BLE 优先立刻压掉
    if (!g_wifi_req) {
      strncpy(g_wifi_ssid, doc["ssid"] | "", sizeof(g_wifi_ssid) - 1);
      g_wifi_ssid[sizeof(g_wifi_ssid) - 1] = 0;
      strncpy(g_wifi_pwd, doc["pwd"] | "", sizeof(g_wifi_pwd) - 1);
      g_wifi_pwd[sizeof(g_wifi_pwd) - 1] = 0;
      g_wifi_req = true;
    }
  } else if (strcmp(t, "ping") == 0) {
    notify_ui("{\"t\":\"pong\"}");
  }
}

void wifi_suspend() {
  if (!g_wifi_started) return;
  Serial.println("[net] BLE 在线：关闭 WiFi");
  WiFi.disconnect(true, false);
  WiFi.mode(WIFI_OFF);
  g_wifi_started = false;
  g_wifi_conn = false;
}

}  // namespace

void init() {
  g_prefs.begin("seele", false);
  msg::init();
  start_ble();
  start_wifi();
  xTaskCreatePinnedToCore(worker_task, "net_worker", 8192, nullptr, 2, nullptr, 0);
  Serial.println("[link] init done");
}


void set_low_power(bool on) {
  if (on == g_low_power) return;
  g_low_power = on;
  if (on) {
    // 熄屏不再整条关掉 WiFi：BLE 断开时通知要靠 WiFi 桥送达，
    // 只把射频压到省电模式，并把轮询间隔放长。
    Serial.println("[pwr] AOD 低功耗：WiFi 进入省电模式");
    WiFi.setSleep(WIFI_PS_MAX_MODEM);
    g_poll_gap = 120000;
  } else {
    Serial.println("[pwr] 唤醒：恢复 WiFi 常规模式");
    WiFi.setSleep(WIFI_PS_MIN_MODEM);
    g_poll_gap = 60000;
    g_next_wifi_try = millis();  // 立刻尝试连一次
  }
}

bool low_power() { return g_low_power; }


void adv_stop() {
  if (NimBLEDevice::getAdvertising()) {
    NimBLEDevice::getAdvertising()->stop();
    Serial.println("[pwr] BLE 广播已停");
  }
}

bool adv_state() {
  auto *a = NimBLEDevice::getAdvertising();
  return a && a->isAdvertising();
}

void clear_bonds() {
  int n = NimBLEDevice::getNumBonds();
  NimBLEDevice::deleteAllBonds();
  Serial.printf("[ble] 已清除配对记录 %d 条\n", n);
  Serial.println("[ble] 手机端也请删除配对后重试");
}

void adv_restart() {
  auto *a = NimBLEDevice::getAdvertising();
  if (!a) return;
  a->stop();
  delay(50);
  a->start();
  Serial.printf("[ble] adv restart -> %d\n", (int)a->isAdvertising());
}

void adv_start() {
  if (NimBLEDevice::getAdvertising()) {
    NimBLEDevice::getAdvertising()->start();
    Serial.println("[pwr] BLE 广播已恢复");
  }
}

void poll() {
  const uint32_t now = millis();

  // 通道优先级：BLE 在线 → 只走 BLE；BLE 断开 → 才起 WiFi 桥
  if ((int32_t)(now - g_next_wifi_try) >= 0) {
    g_next_wifi_try = now + g_poll_gap;
    if (!g_wifi_started) {
      start_wifi();
    } else if (WiFi.status() != WL_CONNECTED) {
      WiFi.reconnect();
    }
  }

  const bool conn = (WiFi.status() == WL_CONNECTED);
  if (conn && !g_wifi_conn) {
    g_wifi_conn = true;
    g_next_events_check = 0;  // 刚连上就先拉一次，别等 60 秒
    configTime(8 * 3600, 0, "ntp.aliyun.com", "pool.ntp.org");
      Serial.printf("[wifi] up %s\n", WiFi.localIP().toString().c_str());
  } else if (!conn && g_wifi_conn) {
    g_wifi_conn = false;
    Serial.println("[wifi] down");
  }

  // 录音：每 100ms 拉一块（非阻塞读，读不到就下次再来）
  static uint32_t last_rec = 0;
  if (g_recording && now - last_rec >= 100) {
    last_rec = now;
    if (g_rec_len + 4096 <= REC_MAX_BYTES) {
      const size_t n = hw::rec_read(g_rec + g_rec_len, 4096);
      if (n > 0 && n <= 4096) g_rec_len += n;
    }
    if (now > g_rec_deadline || g_rec_len + 4096 > REC_MAX_BYTES) {
      request_voice(false);
    }
  }

  if (g_wifi_conn && (int32_t)(now - g_next_heartbeat) > 0) {
    g_next_heartbeat = now + 30000;
    char buf[160];
    snprintf(buf, sizeof(buf),
             "{\"t\":\"state\",\"batt\":%d,\"chg\":%s,\"resin\":%d,\"steps\":%d,\"wifi\":%s}",
             g_hw.battery_pct, g_hw.charging ? "true" : "false", ui::m.resin, g_hw.steps,
             g_wifi_conn ? "true" : "false");
    notify_ui(buf);
  }
}

bool ble_on() { return g_ble_started; }
bool wifi_on() { return g_wifi_started; }

void status(bool &ble_conn, bool &wifi_conn) {
  ble_conn = false;  // BLE 已移除
  wifi_conn = g_wifi_conn;
}

void connect_wifi(const char *ssid, const char *pwd) {
  if (!ssid || !ssid[0]) return;
  g_prefs.putString("ssid", ssid);
  g_prefs.putString("pwd", pwd ? pwd : "");
  Serial.printf("[wifi] 配网 %s\n", ssid);
  WiFi.disconnect(true);
  g_wifi_started = false;
  start_wifi();
}

static void request_tts_unused(const char *text) {
  if (!text || !*text) return;
  if (!g_tts_req) {
    strncpy(g_tts_text, text, sizeof(g_tts_text) - 1);
    g_tts_text[sizeof(g_tts_text) - 1] = 0;
    g_tts_req = true;
    Serial.printf("[tts] 已排队：%s\n", g_tts_text);
  }
}

void request_voice(bool start) {
  if (start) {
    if (g_recording) return;
    if (!g_rec) g_rec = (uint8_t *)heap_caps_malloc(REC_MAX_BYTES, MALLOC_CAP_SPIRAM);
    if (!g_rec) {
      msg::simple(msg::K_TOAST, 0, "内存不足");
      return;
    }
    g_rec_len = 0;
    g_recording = hw::rec_start();
    g_rec_deadline = millis() + 3000;
    msg::simple(msg::K_EXPR, ui::EXPR_LISTEN);
    notify_ui("{\"t\":\"voice\",\"state\":\"start\"}");
  } else {
    if (!g_recording) return;
    g_recording = false;
    hw::rec_stop();
    msg::simple(msg::K_EXPR, ui::EXPR_THINK);
    notify_ui("{\"t\":\"voice\",\"state\":\"stop\"}");
    if (g_wifi_conn) {
      g_upload_req = true;  // 交给 worker，别卡 loop
    } else {
      msg::simple(msg::K_TOAST, 0, "WiFi 未连接");
    }
  }
}

void send(const char *json) { notify_ui(json); }

void tcp_test() {
  const String h = host();
  int colon = h.indexOf(':');
  String ip = colon > 0 ? h.substring(0, colon) : h;
  int port = colon > 0 ? h.substring(colon + 1).toInt() : 8088;
  WiFiClient c;
  c.setTimeout(2);
  Serial.printf("[tcp] 本机=%s 网关=%s 目标=%s:%d\n",
                WiFi.localIP().toString().c_str(),
                WiFi.gatewayIP().toString().c_str(), ip.c_str(), port);
  uint32_t t0 = millis();
  bool ok = c.connect(ip.c_str(), port, 2000);
  Serial.printf("[tcp] connect %s 用时 %lums\n", ok ? "成功" : "失败",
                (unsigned long)(millis() - t0));
  if (ok) { c.print("GET /health HTTP/1.0\r\n\r\n"); c.stop(); }
}

void set_host(const char *h) {
  if (h && h[0]) g_prefs.putString("host", h);
}

void set_token(const char *t) {
  if (t && t[0]) g_prefs.putString("token", t);
}

}  // namespace net
