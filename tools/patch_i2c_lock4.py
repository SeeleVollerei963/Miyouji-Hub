# -*- coding: utf-8 -*-
"""ft_read 改 STOP 式读取 + 失败后发一个空 STOP 释放总线（repeated-start 失败会把
i2c-ng 卡在 INVALID_STATE，之后所有 transmit_receive 全部报 259）。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

start = s.find("static bool ft_read(uint8_t &fnum, int16_t &x, int16_t &y) {")
assert start > 0
end = s.find("\n}\n", start) + 3

NEW = """static void i2c_release_bus() {
  // 发一个什么都不带的 STOP，把可能挂住的总线放回空闲
  Wire.beginTransmission(FT3168_DEVICE_ADDRESS);
  Wire.endTransmission(true);
}

static bool ft_read(uint8_t &fnum, int16_t &x, int16_t &y) {
  // 读 0x02..0x06：手指数 + X/Y 高低位（FT3168 寄存器自增）
  hw::i2c_lock();
  Wire.beginTransmission(FT3168_DEVICE_ADDRESS);
  Wire.write((uint8_t)0x02);
  const bool wrote = (Wire.endTransmission(true) == 0);
  uint8_t got = 0;
  if (wrote) got = (uint8_t)Wire.requestFrom((int)FT3168_DEVICE_ADDRESS, 5);
  uint8_t b[5] = {0, 0, 0, 0, 0};
  for (uint8_t i = 0; i < got && i < 5; i++) b[i] = (uint8_t)Wire.read();
  if (!wrote || got != 5) i2c_release_bus();
  hw::i2c_unlock();

  if (!wrote || got != 5) return false;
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
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
