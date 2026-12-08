# -*- coding: utf-8 -*-
"""修正 ft_read 的加锁方式（原版有 early-return 会漏解锁）。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

start = s.find("static bool ft_read(uint8_t &fnum, int16_t &x, int16_t &y) {")
assert start > 0
end = s.find("\n}\n", start) + 3
body = s[start:end]

NEW = """static bool ft_read(uint8_t &fnum, int16_t &x, int16_t &y) {
  hw::i2c_lock();
  int f = (int)g_touch->IIC_Read_Device_Value(
      g_touch->Arduino_IIC_Touch::Value_Information::TOUCH_FINGER_NUMBER);
  if (f < 0) {
    hw::i2c_unlock();
    return false;
  }
  if (f == 0) {  // 没手指：不再读坐标，省两次 I2C 事务
    hw::i2c_unlock();
    fnum = 0;
    x = g_tp_last_x;
    y = g_tp_last_y;
    return true;
  }
  int rx = (int)g_touch->IIC_Read_Device_Value(
      g_touch->Arduino_IIC_Touch::Value_Information::TOUCH_COORDINATE_X);
  int ry = (int)g_touch->IIC_Read_Device_Value(
      g_touch->Arduino_IIC_Touch::Value_Information::TOUCH_COORDINATE_Y);
  hw::i2c_unlock();
  if (rx < 0 || ry < 0) return false;
  fnum = (uint8_t)f;
  x = (int16_t)rx;
  y = (int16_t)ry;
  g_tp_last_x = x;
  g_tp_last_y = y;
  return true;
}
"""

s = s[:start] + NEW + s[end:]

# 触摸 heartbeat / probe / begin 也要加锁
s = s.replace("""      int f = (int)g_touch->IIC_Read_Device_Value(
          g_touch->Arduino_IIC_Touch::Value_Information::TOUCH_FINGER_NUMBER);
      int x = (int)g_touch->IIC_Read_Device_Value(""",
              """      hw::i2c_lock();
      int f = (int)g_touch->IIC_Read_Device_Value(
          g_touch->Arduino_IIC_Touch::Value_Information::TOUCH_FINGER_NUMBER);
      int x = (int)g_touch->IIC_Read_Device_Value(""", 1)
s = s.replace("""      Serial.printf("[tp] hb f=%d int=%d raw=%d,%d\\n", f,""",
              """      hw::i2c_unlock();
      Serial.printf("[tp] hb f=%d int=%d raw=%d,%d\\n", f,""", 1)

s = s.replace("""    Wire.beginTransmission(FT3168_DEVICE_ADDRESS);
    if (Wire.endTransmission() == 0) {""",
              """    hw::i2c_lock();
    Wire.beginTransmission(FT3168_DEVICE_ADDRESS);
    const bool probe_ok = (Wire.endTransmission() == 0);
    hw::i2c_unlock();
    if (probe_ok) {""", 1)

s = s.replace("""      i2c_bus_recover();
      g_touch->begin();""",
              """      i2c_bus_recover();
      hw::i2c_lock();
      g_touch->begin();""", 1)
s = s.replace("""                                      g_touch->Arduino_IIC_Touch::Device_Mode::TOUCH_POWER_ACTIVE);
      attachInterrupt""",
              """                                      g_touch->Arduino_IIC_Touch::Device_Mode::TOUCH_POWER_ACTIVE);
      hw::i2c_unlock();
      attachInterrupt""", 1)

# setup：建锁 + 触摸 begin 加锁
s = s.replace("""  hw::i2c_scan();
  for (int i = 0; i < 5 && !g_hw.tp_ok; i++) {""",
              """  hw::i2c_guard_init();
  hw::i2c_scan();
  for (int i = 0; i < 5 && !g_hw.tp_ok; i++) {""", 1)
s = s.replace("""    g_hw.tp_ok = g_touch->begin();""",
              """    hw::i2c_lock();
    g_hw.tp_ok = g_touch->begin();
    hw::i2c_unlock();""", 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
