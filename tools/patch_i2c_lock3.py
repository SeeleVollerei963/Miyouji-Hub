# -*- coding: utf-8 -*-
"""运行时触摸读改走裸 Wire（单次 repeated-start 读 0x02..0x06），绕开 Arduino_DriveBus
在 core 3.x 下偶发 ESP_ERR_INVALID_STATE 的问题；只保留 g_touch->begin() 做初始化。"""
import io
import re

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

start = s.find("static bool ft_read(uint8_t &fnum, int16_t &x, int16_t &y) {")
assert start > 0
end = s.find("\n}\n", start) + 3

NEW = """static bool ft_read(uint8_t &fnum, int16_t &x, int16_t &y) {
  // 一次事务读 0x02..0x06：手指数 + X/Y 高低位（FT3168 寄存器自增）
  hw::i2c_lock();
  Wire.beginTransmission(FT3168_DEVICE_ADDRESS);
  Wire.write((uint8_t)0x02);
  const bool started = (Wire.endTransmission(false) == 0);
  const uint8_t got = started ? Wire.requestFrom((int)FT3168_DEVICE_ADDRESS, 5) : 0;
  uint8_t b[5] = {0, 0, 0, 0, 0};
  for (uint8_t i = 0; i < got && i < 5; i++) b[i] = (uint8_t)Wire.read();
  hw::i2c_unlock();

  if (!started || got != 5) return false;
  fnum = b[0] & 0x0F;
  if (fnum == 0) {
    x = g_tp_last_x;
    y = g_tp_last_y;
    return true;
  }
  x = (int16_t)(((b[1] & 0x0F) << 8) | b[2]);
  y = (int16_t)(((b[3] & 0x0F) << 8) | b[4]);
  g_tp_last_x = x;
  g_tp_last_y = y;
  return true;
}
"""
s = s[:start] + NEW + s[end:]

# heartbeat 改成用 ft_read 的值（不再直接调 DriveBus）
s = re.sub(
    r"      hw::i2c_lock\(\);\n      int f = \(int\)g_touch->IIC_Read_Device_Value\(.*?\n      hw::i2c_unlock\(\);\n      Serial\.printf\(\"\[tp\] hb f=%d int=%d raw=%d,%d\\n\", f,",
    '      Serial.printf("[tp] hb f=%u int=%d raw=%d,%d\\n", (unsigned)last_f,',
    s,
    flags=re.S,
)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
