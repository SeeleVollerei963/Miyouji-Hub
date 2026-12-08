# -*- coding: utf-8 -*-
"""触摸自愈：软失败也拉复位脚；新增串口 tr 手动复位触摸。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

# 1) 统一的触摸硬复位函数（供多处调用）
anchor = "static bool ft_read(uint8_t &fnum, int16_t &x, int16_t &y) {"
assert anchor in s
helper = """static void tp_hard_reset(const char *why) {
  Serial.printf("[tp] 硬复位（%s）\\n", why ? why : "");
  hw::i2c_lock();
  pinMode(TP_RESET, OUTPUT);
  digitalWrite(TP_RESET, LOW);
  delay(20);
  digitalWrite(TP_RESET, HIGH);
  delay(80);
  hw::i2c_unlock();
  Wire.end();
  delay(5);
  Wire.begin(IIC_SDA, IIC_SCL);
  Wire.setClock(100000);
  ft_begin();
}

"""
s = s.replace(anchor, helper + anchor, 1)

# 2) 软失败累计到 40 时，直接硬复位（不再只 ft_begin）
old = """      if (++soft_fail >= 40) {
        soft_fail = 0;
        pressed_last = false;
        Serial.println("[tp] 探针通但一直读不到数据 -> 重新初始化触摸");
        ft_begin();
      }"""
assert old in s
s = s.replace(
    old,
    """      if (++soft_fail >= 40) {
        soft_fail = 0;
        pressed_last = false;
        tp_hard_reset("探针通但读不到数据");
      }""",
    1,
)

# 3) 串口命令 tr
old2 = '    case \'i\':'
assert old2 in s
s = s.replace(
    old2,
    """    case 't': {
      if (arg && arg[0] == 'r') { tp_hard_reset("手动"); break; }
      [[fallthrough]];
    }
    case 'i':""",
    1,
)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
