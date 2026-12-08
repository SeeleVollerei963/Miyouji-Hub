# -*- coding: utf-8 -*-
"""从设备 /power.csv 算 AOD/亮屏的功耗估计（用 mV/min，不信百分比）。"""

import re
import sys
import time

import serial

CAP = 500.0  # 电芯 mAh


def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "COM3"
    sp = serial.Serial(port, 921600, timeout=0.2)
    time.sleep(0.5)
    sp.reset_input_buffer()
    sp.write(b"pr 900\n")
    t0 = time.time()
    rows = []
    while time.time() - t0 < 25:
        ln = sp.readline()
        if not ln:
            continue
        t = ln.decode("utf-8", "replace").strip()
        if re.match(r"^\d+,", t):
            rows.append([int(x) for x in t.split(",")])
    sp.close()

    if len(rows) < 3:
        print("样本不足：", len(rows))
        return

    print("%-6s %-6s %-6s %-6s %-6s %-6s" % ("t_s", "mV", "pct", "chg", "screen", "aod"))
    for r in rows[:3] + [["..."] * 1] + rows[-3:]:
        print(" ".join("%-6s" % (str(v)) for v in r))

    # 只取 vbus=0（拔线）的连续段
    unplugged = [r for r in rows if len(r) > 5 and r[4] == 0]
    if len(unplugged) < 3:
        print("没有拔线样本（vbus 一直为 1）")
        return

    # 按 screen 状态切段
    segs = {}
    for r in unplugged:
        key = "AOD" if r[6] == 1 else "亮屏"
        segs.setdefault(key, []).append(r)

    for name, seg in segs.items():
        if len(seg) < 2:
            continue
        dt_min = (seg[-1][0] - seg[0][0]) / 60.0
        if dt_min <= 0:
            continue
        dmv = seg[0][1] - seg[-1][1]
        slope = dmv / dt_min
        base = 12.9  # 基线：370mA 对应 12.9 mV/min
        est = slope / base * 370.0
        hours = (seg[0][1] - 3000) / slope / 60.0 if slope > 0 else float("inf")
        print(
            "%-4s 样本%3d  %5.1f 分钟  %4d→%4d mV (%.1f mV/min)  ≈%3.0f mA  到 3.0V 约 %.1f 小时"
            % (name, len(seg), dt_min, seg[0][1], seg[-1][1], slope, est, hours)
        )


if __name__ == "__main__":
    main()
