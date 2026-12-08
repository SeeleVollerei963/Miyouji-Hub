# -*- coding: utf-8 -*-
"""④ 值没变就不刷 LVGL：给 refresh_time / refresh_battery / refresh_face 加缓存比较。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

# refresh_time
old = """void refresh_time() {
  char buf[32];"""
new = """void refresh_time() {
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
  char buf[32];"""
assert old in s
s = s.replace(old, new, 1)

# refresh_battery
old = """void refresh_battery() {
  char buf[16];"""
new = """void refresh_battery() {
  static int lb = -999;
  static bool lchg = false, lble = false, lwifi = false, lbledot = false, lwifidot = false;
  if (m.battery == lb && m.charging == lchg && m.ble_conn == lble && m.wifi_conn == lwifi &&
      (m.ble_conn || m.ble_on) == lbledot && (m.wifi_conn || m.wifi_on) == lwifidot) {
    return;
  }
  lb = m.battery;
  lchg = m.charging;
  lble = m.ble_conn;
  lwifi = m.wifi_conn;
  lbledot = (m.ble_conn || m.ble_on);
  lwifidot = (m.wifi_conn || m.wifi_on);
  char buf[16];"""
assert old in s
s = s.replace(old, new, 1)

# refresh_face
old = """void refresh_face() {
  char buf[48];"""
new = """void refresh_face() {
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
  char buf[48];"""
assert old in s
s = s.replace(old, new, 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
