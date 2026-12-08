# -*- coding: utf-8 -*-
"""麦克风供电排查：读 AXP2101 各路 ALDO/BLDO 状态，并给 ES7210 尝试打开 ALDO1/2 3.3V。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\hw.cpp"
s = io.open(P, encoding="utf-8").read()

snippet = r'''
// ------------------------------------------------------- PMU 供电（麦克风） ---
void pmu_dump(void) {
  Serial.printf("[pmu] aldo1=%d aldo2=%d aldo3=%d aldo4=%d bldo1=%d bldo2=%d\n",
                pmu.isEnableALDO1(), pmu.isEnableALDO2(), pmu.isEnableALDO3(),
                pmu.isEnableALDO4(), pmu.isEnableBLDO1(), pmu.isEnableBLDO2());
  Serial.printf("[pmu] aldo1=%dmV aldo2=%dmV aldo3=%dmV aldo4=%dmV\n", pmu.getALDO1Voltage(),
                pmu.getALDO2Voltage(), pmu.getALDO3Voltage(), pmu.getALDO4Voltage());
}

bool pmu_mic_power(void) {
  bool a = pmu.setALDO1Voltage(3300) && pmu.enableALDO1();
  bool b = pmu.setALDO2Voltage(3300) && pmu.enableALDO2();
  delay(30);
  Serial.printf("[pmu] 打开 ALDO1/2 3.3V: %d %d\n", a, b);
  pmu_dump();
  return a || b;
}

'''

anchor = "void i2c_scan()"
if "pmu_mic_power" not in s:
    s = s.replace(anchor, snippet + anchor, 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)

# hw.h 声明
H = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\hw.h"
h = io.open(H, encoding="utf-8").read()
if "pmu_mic_power" not in h:
    h = h.replace("void i2c_scan();", "void i2c_scan();\nvoid pmu_dump(void);\nbool pmu_mic_power(void);")
io.open(H, "w", encoding="utf-8", newline="\n").write(h)

# main.cpp: 串口命令 m 调用
M = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
m = io.open(M, encoding="utf-8").read()
if "case 'm':" not in m:
    anchor2 = "case 'r':"
    assert anchor2 in m
    m = m.replace(anchor2, "case 'm':\n      hw::pmu_mic_power();\n      break;\n    " + anchor2, 1)
io.open(M, "w", encoding="utf-8", newline="\n").write(m)
print("ok")
