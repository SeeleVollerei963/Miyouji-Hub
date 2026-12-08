import pathlib

p = pathlib.Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\hw.cpp")
src = p.read_text(encoding="utf-8", errors="replace")

old = """  pinMode(BTN_BOOT, INPUT_PULLUP);
  pinMode(BTN_PWR, INPUT);  // PWR 由 AXP2101 上拉"""
new = """  pinMode(BTN_BOOT, INPUT_PULLUP);
  pinMode(BTN_PWR, INPUT);  // PWR 由 AXP2101 上拉
  // 极性自校准：以"开机瞬间的电平"当作松开态，避免 PWR 浮空高电平被当成一直按住
  delay(20);
  {
    const int lv_boot = digitalRead(BTN_BOOT);
    const int lv_pwr = digitalRead(BTN_PWR);
    btn_boot.active_high = (lv_boot == HIGH);
    btn_pwr.active_high = (lv_pwr == HIGH);
    Serial.printf("[key] idle boot=%d pwr=%d -> 按下=%s/%s\\n", lv_boot, lv_pwr,
                  btn_boot.active_high ? "低" : "高", btn_pwr.active_high ? "低" : "高");
  }"""
assert old in src, "anchor not found"
src = src.replace(old, new, 1)
p.write_text(src, encoding="utf-8")
print("patched hw.cpp key polarity")
