import io
# 1) link.h: 暴露 adv_state()/adv_restart()
h = r"watch/src/link.h"
s = io.open(h, encoding="utf-8").read()
if "adv_state" not in s:
    s = s.replace("void adv_start();", "void adv_start();\nbool adv_state();\nvoid adv_restart();", 1)
    io.open(h, "w", encoding="utf-8", newline="\n").write(s)

# 2) link.cpp: 实现
c = r"watch/src/link.cpp"
s = io.open(c, encoding="utf-8").read()
if "bool adv_state()" not in s:
    s = s.replace("void adv_start() {", """bool adv_state() {
  auto *a = NimBLEDevice::getAdvertising();
  return a && a->isAdvertising();
}

void adv_restart() {
  auto *a = NimBLEDevice::getAdvertising();
  if (!a) return;
  a->stop();
  delay(50);
  a->start();
  Serial.printf("[ble] adv restart -> %d\\n", (int)a->isAdvertising());
}

void adv_start() {""", 1)
    io.open(c, "w", encoding="utf-8", newline="\n").write(s)
print("adv_state/adv_restart added")
