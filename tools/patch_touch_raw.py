# -*- coding: utf-8 -*-
"""彻底绕开 Arduino_HWIIC：FT3168 用裸 Wire 初始化。

根因证据（boot log）：
  i2cWrite(): i2c_master_transmit failed: [259] ESP_ERR_INVALID_STATE
  Arduino_DriveBus.cpp:127 IIC_WriteC8D8(): ->EndTransmission() fail
  Wire.cpp:131 setPins(): bus already initialized. change pins only when not.
XPowersLib/ SensorLib 已经先 Wire.begin(15,14)，随后 Arduino_FT3x68::begin() 又调一次
_wire->begin(sda,scl,speed)，core 3.x 的 i2c-ng 就会把总线打成 INVALID_STATE。
所以：只保留 Wire 一份，FT3168 的初始化/读取全部自己发寄存器。
"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

# 1) 插入 ft_begin()
anchor = "static bool ft_read(uint8_t &fnum, int16_t &x, int16_t &y) {"
FT_BEGIN = """static bool ft_wreg(uint8_t reg, uint8_t val) {
  hw::i2c_lock();
  Wire.beginTransmission(FT3168_DEVICE_ADDRESS);
  Wire.write(reg);
  Wire.write(val);
  const bool ok = (Wire.endTransmission(true) == 0);
  hw::i2c_unlock();
  return ok;
}

static bool ft_rreg(uint8_t reg, uint8_t &val) {
  hw::i2c_lock();
  Wire.beginTransmission(FT3168_DEVICE_ADDRESS);
  Wire.write(reg);
  bool ok = (Wire.endTransmission(true) == 0);
  if (ok) {
    if (Wire.requestFrom((int)FT3168_DEVICE_ADDRESS, 1) == 1) {
      val = (uint8_t)Wire.read();
    } else {
      ok = false;
    }
  }
  hw::i2c_unlock();
  return ok;
}

// 手动初始化：芯片 ID 0xA0 应为 0xCD，电源模式 0xA5 写 0x01 = ACTIVE（持续报点）
static bool ft_begin() {
  uint8_t id = 0;
  if (!ft_rreg(0xA0, id)) return false;
  if (!ft_wreg(0xA5, 0x01)) return false;
  uint8_t mode = 0;
  ft_rreg(0xA5, mode);
  Serial.printf("[touch] FT3168 id=0x%02X mode=0x%02X\\n", id, mode);
  return (id == 0xCD) || (id != 0x00 && id != 0xFF);
}

"""
assert anchor in s
s = s.replace(anchor, FT_BEGIN + anchor, 1)

# 2) setup 里的 begin 换成 ft_begin，并删掉 ACTIVE/MONITOR 的 DriveBus 写
s = s.replace("""    hw::i2c_lock();
    g_hw.tp_ok = g_touch->begin();
    hw::i2c_unlock();""",
              """    g_hw.tp_ok = ft_begin();""", 1)
s = s.replace("""  if (g_hw.tp_ok) {
    // ACTIVE 才是常规连续上报；MONITOR 是低功耗触发模式，不碰不报
    g_touch->IIC_Write_Device_State(
        g_touch->Arduino_IIC_Touch::Device::TOUCH_POWER_MODE,
        g_touch->Arduino_IIC_Touch::Device_Mode::TOUCH_POWER_MONITOR);
  }""",
              """  if (g_hw.tp_ok) ft_wreg(0xA5, 0x01);  // 再确认一次 ACTIVE""", 1)

# 3) 硬复位路径同步替换
s = s.replace("""      hw::i2c_lock();
      g_touch->begin();
      g_touch->IIC_Write_Device_State(g_touch->Arduino_IIC_Touch::Device::TOUCH_POWER_MODE,
                                      g_touch->Arduino_IIC_Touch::Device_Mode::TOUCH_POWER_ACTIVE);
      hw::i2c_unlock();""",
              """      ft_begin();""", 1)

# 4) heartbeat 不再碰 DriveBus
s = s.replace("""      Serial.printf("[tp] hb int=%d raw=%d,%d\\n",
                    (int)g_touch->IIC_Interrupt_Flag, (int)g_tp_last_x, (int)g_tp_last_y);""",
              """      Serial.printf("[tp] hb int=%d raw=%d,%d\\n", (int)g_tp_int,
                    (int)g_tp_last_x, (int)g_tp_last_y);""", 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
