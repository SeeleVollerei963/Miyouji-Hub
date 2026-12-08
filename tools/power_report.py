# -*- coding: utf-8 -*-
"""从手表拉 /power.csv 并粗略换算平均电流。

AXP2101 没有电流 ADC，只能按"电量百分比下降速率"反推：
    mAh ≈ Δpct% × 电池容量(mAh) / 100
    mA  ≈ mAh / 小时
默认按 500mAh 电芯算；用 --cap 改。
"""
import argparse
import re
import time

import serial

CAP_MAH = 500.0


def pull(port, lines):
    sp = serial.Serial(port, 921600, timeout=0.15)
    time.sleep(0.4)
    sp.reset_input_buffer()
    sp.write(("pr %d\n" % lines).encode())
    t0 = time.time()
    rows = []
    while time.time() - t0 < 12:
        ln = sp.readline()
        if not ln:
            continue
        t = ln.decode("utf-8", "replace").rstrip()
        if re.match(r"^\d+,", t) or t.startswith("t_s,"):
            rows.append(t)
    sp.close()
    return rows


def parse(rows):
    out = []
    for r in rows:
        p = r.split(",")
        if len(p) < 10 or not p[0].isdigit():
            continue
        out.append(
            dict(
                t=int(p[0]),
                mv=int(p[1]),
                pct=int(p[2]),
                chg=int(p[3]),
                vbus=int(p[4]),
                screen=int(p[5]),
                aod=int(p[6]),
                bg=int(p[7]),
                wifi=int(p[8]),
                ble=int(p[9]),
            )
        )
    return out


def mode_name(s):
    if s["vbus"]:
        return "USB 供电"
    tag = "AOD" if s["aod"] else ("亮屏" if s["screen"] else "灭屏")
    extra = []
    if s["bg"]:
        extra.append("背景%dms" % s["bg"])
    if s["wifi"]:
        extra.append("WiFi")
    if s["ble"]:
        extra.append("BLE")
    return tag + ("+" + "+".join(extra) if extra else "")


def report(samples, cap):
    if len(samples) < 2:
        print("样本太少（%d 条）" % len(samples))
        return
    print("%-8s %-8s %-12s %-6s %-6s %s" % ("t(s)", "mV", "状态", "pct", "chg", "备注"))
    for s in samples:
        print("%-8d %-8d %-12s %-6d %-6d %s" % (s["t"], s["mv"], mode_name(s), s["pct"], s["chg"], ""))

    # 按"连续且状态相同"切段
    segs, cur = [], [samples[0]]
    for prev, s in zip(samples, samples[1:]):
        if mode_name(prev) == mode_name(s):
            cur.append(s)
        else:
            segs.append(cur)
            cur = [s]
    segs.append(cur)

    print("\n分段统计（电池容量按 %.0fmAh）" % cap)
    print("%-14s %-9s %-8s %-9s %s" % ("状态", "时长", "Δpct", "ΔmV", "推算电流"))
    for seg in segs:
        if len(seg) < 2:
            continue
        dt = seg[-1]["t"] - seg[0]["t"]
        if dt <= 0:
            continue
        dpct = seg[0]["pct"] - seg[-1]["pct"]
        dmv = seg[0]["mv"] - seg[-1]["mv"]
        hours = dt / 3600.0
        ma = (dpct * cap / 100.0) / hours if dpct > 0 else None
        # 1% 粒度下，电流的量化误差约 ±0.5%/小时
        err = (0.5 * cap / 100.0) / hours
        est = ("%.1f ±%.1f mA" % (ma, err)) if ma else "<%.1f mA（不足 1%%）" % err
        print("%-14s %-9s %-8d %-9d %s" % (mode_name(seg[0]), "%dm%02ds" % (dt // 60, dt % 60), dpct, dmv, est))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("port", nargs="?", default="COM3")
    ap.add_argument("--lines", type=int, default=400)
    ap.add_argument("--cap", type=float, default=CAP_MAH)
    a = ap.parse_args()
    rows = pull(a.port, a.lines)
    samples = parse(rows)
    report(samples, a.cap)


if __name__ == "__main__":
    main()
