# -*- coding: utf-8 -*-
"""修掉 README 里被 PowerShell 转义弄坏的 tr 行，并补低功耗/自愈一节。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\README.md"
s = io.open(P, encoding="utf-8").read()

# 1) 删掉坏行
bad = [ln for ln in s.split("\n") if ln.startswith("| \\\tr\\") or "硬复位触摸（TP_RST" in ln]
for b in bad:
    s = s.replace(b + "\n", "").replace(b, "")

# 2) 在命令表里正确插入 tr 行（表头形如 | `i` | ...）
if "| `tr` |" not in s:
    lines = s.split("\n")
    for i, ln in enumerate(lines):
        if ln.startswith("| `i` |"):
            lines.insert(i + 1, "| `tr` | 硬复位触摸：TP_RST 脉冲 + 总线探针 + 必要时 `Wire.begin()` 重挂驱动 |")
            break
    s = "\n".join(lines)

# 3) 追加低功耗与自愈一节
if "## 12. 低功耗与自愈" not in s:
    s = s.rstrip("\n") + """

## 12. 低功耗与自愈（v2.6）

屏幕熄灭（AOD）之后做的事：

| 措施 | 说明 |
|---|---|
| 分钟级重绘 | AOD 只在"分钟变了"时才 `ui::tick() + lv_timer_handler() + draw16bitRGBBitmap`，不再 30fps 空转 |
| 纯黑底 | 隐藏背景图与色罩，只留时间/日期/在线状态（AMOLED 黑像素不发光） |
| 停动态背景 | `bgplay::stop()`；唤醒再 `bgplay::start_fps(8)` |
| 卸载 SD | `SD_MMC.end()`；采样转 PSRAM 环形缓冲（640 条≈5 小时），唤醒后 `powerlog::flush()` 补写 `/power.csv` |
| 降 CPU | `setCpuFrequencyMhz(80)`；唤醒回 240 |
| WiFi 关射频 | `net::set_low_power(true)`（`WiFi.mode(WIFI_OFF)`），30 秒重连一次 |
| BLE 广播变慢 | `adv->setMinInterval/MaxInterval(1600)` = 1 秒一次 |
| light sleep | 灭屏且无 BLE 连接、**且没插 USB** 时，每 2 秒 `esp_light_sleep_start()`，靠 TP_INT 低电平唤醒 |

串口相关命令：`sl 0/1` 开关 light sleep、`hz <秒>` 强制灭屏 N 秒、`tr` 手动硬复位触摸。

**功耗实测口径教训**：AXP2101 没有电池电流 ADC，只能用 500mAh 电芯按"电量百分比速率"反推；但电量计 1% 一格，在 10 分钟窗口上量化误差可达 ±50%，且拔线初期有电压弛豫。**看 mV/min 比看百分比可靠**（基线 12.9 mV/min ≈ 370mA）。实测：纯黑 AOD 约 130–165mA（≈3 小时），大头是面板 GRAM 以 60Hz 刷新 + 驱动 IC，与画面内容无关。

> ⚠️ I2C 自愈的坑（踩过两次）：core 3.x 的 i2c-ng 驱动一旦碰到 `Wire.end()`，或有人 `pinMode()` 抢 SDA/SCL，就会永久 `ESP_ERR_INVALID_STATE`，表现为每 250ms 刷 `i2cWrite(): i2c_master_transmit failed: [259]`，同时 PMU/RTC/触摸全挂。所以复位路径只允许：拉 `TP_RESET` 脉冲 → 用 `Wire.beginTransmission(0x34)` 探总线 → 必要时 `Wire.begin()` 重挂（**绝不 `Wire.end()`、绝不 `pinMode(IIC_SDA/IIC_SCL)`**）。
"""
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("README updated")
