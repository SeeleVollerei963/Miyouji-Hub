# -*- coding: utf-8 -*-
"""把「动作」接到真实事件上：
   · 新事件进表盘 → 开心（EXPR_HAPPY，2.5s）
   · BLE 刚连上 → 挥手（EXPR_WAVE，2.5s）
   · 开始录音 → 倾听（已有）
"""
import io

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
UC = ROOT + r"\watch\src\ui.cpp"
MC = ROOT + r"\watch\src\main.cpp"

# ---- ui.cpp: push_event 里开心一下 ----
c = io.open(UC, encoding="utf-8").read()
old = """  if (m.event_count < N) m.event_count++;
  refresh_face();
  refresh_events();
  refresh_resin();
}"""
new = """  if (m.event_count < N) m.event_count++;
  refresh_face();
  refresh_events();
  refresh_resin();
  set_expr(EXPR_HAPPY);  // 有新事件：笑一下（2.5s 后自己回 idle）
}"""
assert old in c, "push_event tail not found"
c = c.replace(old, new, 1)
io.open(UC, "w", encoding="utf-8", newline="\n").write(c)

# ---- main.cpp: BLE 连上的那一刻挥手 ----
m = io.open(MC, encoding="utf-8").read()
old2 = """  net::status(ui::m.ble_conn, ui::m.wifi_conn);"""
new2 = """  static bool ble_was = false;
  net::status(ui::m.ble_conn, ui::m.wifi_conn);
  if (ui::m.ble_conn && !ble_was) {
    ui::set_expr(ui::EXPR_WAVE);   // 刚连上：挥个手
    Serial.println("[anim] BLE 已连接 → 挥手");
  }
  ble_was = ui::m.ble_conn;"""
assert old2 in m, "net::status not found"
m = m.replace(old2, new2, 1)
io.open(MC, "w", encoding="utf-8", newline="\n").write(m)
print("ok")
