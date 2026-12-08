# -*- coding: utf-8 -*-
"""ft_read 回退到驱动库读取（0x02 finger / 0x03..0x06 坐标），但初始化仍用裸 Wire，
避免 Arduino_HWIIC::begin() 二次 Wire.begin() 把 i2c-ng 打成 INVALID_STATE。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

start = s.find("static bool ft_read(uint8_t &fnum, int16_t &x, int16_t &y) {")
assert start > 0
end = s.find("\n}\n", start) + 3

NEW = """static bool ft_read(uint8_t &fnum, int16_t &x, int16_t &y) {
  hw::i2c_lock();
  int f = (int)g_touch->IIC_Read_Device_Value(
      g_touch->Arduino_IIC_Touch::Value_Information::TOUCH_FINGER_NUMBER);
  if (f < 0) {
    hw::i2c_unlock();
    return false;
  }
  if (f == 0) {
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
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
