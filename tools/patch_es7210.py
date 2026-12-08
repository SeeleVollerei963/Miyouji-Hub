# -*- coding: utf-8 -*-
"""加 ES7210 双麦 ADC 的最小初始化（从设备作 I2S 从机，16bit/16kHz），让录音有声音。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\hw.cpp"
s = io.open(P, encoding="utf-8").read()

helper = r'''
// ------------------------------------------------------------------ ES7210 ---
// 双麦 ADC（0x40）。它是 I2S 从机，MCLK/SCLK/LRCK 由 ES8311 侧给出。
static bool es7210_wr(uint8_t reg, uint8_t val) {
  Wire.beginTransmission(0x40);
  Wire.write(reg);
  Wire.write(val);
  return Wire.endTransmission() == 0;
}

static bool es7210_init() {
  bool ok = true;
  ok &= es7210_wr(0x00, 0xFF);  // 软复位
  delay(10);
  ok &= es7210_wr(0x00, 0x41);
  ok &= es7210_wr(0x01, 0x3F);  // 先关时钟
  ok &= es7210_wr(0x08, 0x00);  // 从机模式
  ok &= es7210_wr(0x09, 0x30);  // 状态机周期
  ok &= es7210_wr(0x0A, 0x30);
  ok &= es7210_wr(0x23, 0x2A);  // HPF
  ok &= es7210_wr(0x22, 0x0A);
  ok &= es7210_wr(0x20, 0x0A);
  ok &= es7210_wr(0x21, 0x2A);
  ok &= es7210_wr(0x11, 0x60);  // I2S 标准格式 + 16bit
  ok &= es7210_wr(0x01, 0x00);  // 开时钟
  ok &= es7210_wr(0x06, 0x00);
  ok &= es7210_wr(0x40, 0x43);
  ok &= es7210_wr(0x47, 0x08);  // MIC1 上电
  ok &= es7210_wr(0x48, 0x08);  // MIC2
  ok &= es7210_wr(0x43, 0x1F);  // 增益 0dB
  ok &= es7210_wr(0x44, 0x1F);
  ok &= es7210_wr(0x40, 0x43);
  ok &= es7210_wr(0x00, 0x71);
  ok &= es7210_wr(0x00, 0x41);
  Serial.printf("[audio] ES7210 init %s\n", ok ? "ok" : "部分寄存器 NACK");
  return ok;
}

'''

anchor = "bool init_audio() {"
assert anchor in s
if "es7210_init()" not in s:
    s = s.replace(anchor, helper + anchor, 1)
    # 在 init_audio 末尾调用
    i = s.find("bool init_audio() {")
    j = s.find("\n}\n", i)
    body = s[i:j]
    body += "\n  es7210_init();"
    s = s[:i] + body + s[j:]

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
