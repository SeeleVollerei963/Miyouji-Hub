# -*- coding: utf-8 -*-
"""tp_hard_reset 里增加总线探针与 Wire.begin 复位尝试（不 end）。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

old = """  hw::i2c_unlock();
  delay(5);
  // 绝不能再 Wire.end()/Wire.begin()：core 3.x 的 i2c-ng 会永久 INVALID_STATE，整条总线（含 PMU/RTC）全挂
  ft_begin();"""

new = """  hw::i2c_unlock();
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
    Serial.printf("[tp] 重新 begin 后总线 %s\\n", again ? "恢复" : "仍无应答");
  }
  ft_begin();"""

assert old in s, "anchor not found"
s = s.replace(old, new, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("recovery probe added")
