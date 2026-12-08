# -*- coding: utf-8 -*-
"""触摸硬复位函数 + 串口 tr 命令（serial_cmd 是 if/else 链，不是 switch）。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

# 1) 在 ft_read 之前插入 tp_hard_reset()
anchor = "static bool ft_read(uint8_t &fnum, int16_t &x, int16_t &y) {"
if "static void tp_hard_reset" not in s:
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

# 2) 软失败达标 -> 硬复位
s = s.replace(
    """        pressed_last = false;
        Serial.println("[tp] 探针通但一直读不到数据 -> 重新初始化触摸");
        ft_begin();""",
    """        pressed_last = false;
        tp_hard_reset("探针通但读不到数据");""",
    1,
)

# 3) 串口 tr
if '!strcmp(cmd, "tr")' not in s:
    old = """  } else if (!strcmp(cmd, "pr")) {"""
    assert old in s
    s = s.replace(
        old,
        """  } else if (!strcmp(cmd, "tr")) {
    tp_hard_reset("手动");
  } else if (!strcmp(cmd, "pr")) {""",
        1,
    )

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
