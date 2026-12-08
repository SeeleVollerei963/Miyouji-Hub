import pathlib

p = pathlib.Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp")
s = p.read_text(encoding="utf-8", errors="replace")

# 1) 空闲时只读手指数；只有 f>0 才读 X/Y —— 把空闲 I2C 流量降到 1/3
old = """static bool ft_read(uint8_t &fnum, int16_t &x, int16_t &y) {
  int f = (int)g_touch->IIC_Read_Device_Value(
      g_touch->Arduino_IIC_Touch::Value_Information::TOUCH_FINGER_NUMBER);
  if (f < 0) return false;"""
new = """static int16_t g_tp_last_x = 0, g_tp_last_y = 0;

static bool ft_read(uint8_t &fnum, int16_t &x, int16_t &y) {
  int f = (int)g_touch->IIC_Read_Device_Value(
      g_touch->Arduino_IIC_Touch::Value_Information::TOUCH_FINGER_NUMBER);
  if (f < 0) return false;
  if (f == 0) {  // 没手指：不再读坐标，省下两次 I2C 事务
    fnum = 0;
    x = g_tp_last_x;
    y = g_tp_last_y;
    return true;
  }"""
assert old in s, "anchor ft_read"
s = s.replace(old, new, 1)

old2 = """  fnum = (uint8_t)f;
  x = (int16_t)rx;
  y = (int16_t)ry;
  return true;"""
new2 = """  fnum = (uint8_t)f;
  x = (int16_t)rx;
  y = (int16_t)ry;
  g_tp_last_x = x;
  g_tp_last_y = y;
  return true;"""
assert old2 in s, "anchor assign"
s = s.replace(old2, new2, 1)

# 2) 失败恢复更积极：3 次失败 + 500ms 冷却，并打标记
old3 = """    if (++fails > 12 && (now_ms - last_recover) > 3000) {"""
new3 = """    if (++fails >= 3 && (now_ms - last_recover) > 500) {"""
assert old3 in s, "anchor fails"
s = s.replace(old3, new3, 1)

old4 = """      Serial.println("[tp] 连续读失败，硬复位触摸芯片");"""
new4 = """      static uint32_t nrec = 0;
      Serial.printf("[tp] 连续读失败 %u 次，第 %u 次硬复位\\n", (unsigned)fails, (unsigned)++nrec);"""
assert old4 in s, "anchor log"
s = s.replace(old4, new4, 1)

# 复位后恢复到 ACTIVE（持续报点，不依赖 INT 再武装）
old5 = """      g_touch->IIC_Write_Device_State(g_touch->Arduino_IIC_Touch::Device::TOUCH_POWER_MODE,
                                      g_touch->Arduino_IIC_Touch::Device_Mode::TOUCH_POWER_MONITOR);"""
new5 = """      g_touch->IIC_Write_Device_State(g_touch->Arduino_IIC_Touch::Device::TOUCH_POWER_MODE,
                                      g_touch->Arduino_IIC_Touch::Device_Mode::TOUCH_POWER_ACTIVE);"""
assert old5 in s, "anchor mode"
s = s.replace(old5, new5, 1)

p.write_text(s, encoding="utf-8")
print("patched main.cpp touch i/o")
