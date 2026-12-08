# -*- coding: utf-8 -*-
"""① 首次同步时把最新一条事件推上表盘 ② 触摸失败先用轻量探针，探针通了就不做整串硬复位。"""
import io

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
L = ROOT + r"\watch\src\link.cpp"
M = ROOT + r"\watch\src\main.cpp"

# ---------- 事件：首帧推最新 ----------
s = io.open(L, encoding="utf-8").read()
old = '''  int n = 0;
  int max_id = g_seq;
  for (JsonObject ev : doc["events"].as<JsonArray>()) {
    int id = ev["id"] | 0;
    if (id > max_id) max_id = id;
    if (id <= g_seq) continue;  // 已经推过的不要再弹'''
new = '''  static bool first_sync = true;
  int n = 0;
  int max_id = g_seq;
  for (JsonObject ev : doc["events"].as<JsonArray>()) {
    int id = ev["id"] | 0;
    if (id > max_id) max_id = id;
    if (first_sync) {
      // 首次连上桥：只把最新一条放到表盘上，历史不要刷屏
      const char *name0 = ev["event"] | "";
      if (id == (int)(doc["events"].as<JsonArray>().size()) && name0[0]) {
        const char *t0 = zh_event(name0);
        if (t0 && t0[0]) {
          ui::push_event(t0, kind_of(name0));
          n++;
        }
      }
      continue;
    }
    if (id <= g_seq) continue;  // 已经推过的不要再弹'''
assert old in s
s = s.replace(old, new)
s = s.replace('''  g_seq = max_id;
  Serial.printf("[events] seq=%d new=%d\\n", g_seq, n);''',
              '''  g_seq = max_id;
  first_sync = false;
  Serial.printf("[events] seq=%d new=%d\\n", g_seq, n);''')
io.open(L, "w", encoding="utf-8", newline="\n").write(s)
print("link.cpp ok")

# ---------- 触摸：轻量探针 ----------
m = io.open(M, encoding="utf-8").read()
old2 = '''  if (!ft_read(fnum8, raw_x, raw_y)) {'''
new2 = '''  if (!ft_read(fnum8, raw_x, raw_y)) {
    // 先探一下总线还在不在：芯片只是暂时不应答，就没必要整串硬复位
    static uint32_t probe_ok_cnt = 0;
    Wire.beginTransmission(FT3168_DEVICE_ADDRESS);
    if (Wire.endTransmission() == 0) {
      if ((++probe_ok_cnt % 40) == 1) {
        Serial.printf("[tp] 芯片暂时无应答（探针通），累计 %u 次\\n", (unsigned)probe_ok_cnt);
      }
      fails = 0;
      data->point.x = last_x;
      data->point.y = last_y;
      data->state = LV_INDEV_STATE_REL;
      pressed_last = false;
      return;
    }'''
assert old2 in m
m = m.replace(old2, new2, 1)
io.open(M, "w", encoding="utf-8", newline="\n").write(m)
print("main.cpp ok")
