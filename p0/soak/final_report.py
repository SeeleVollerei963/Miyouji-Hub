from __future__ import annotations

import csv
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "soak" / "soak_phone.csv"
OUT = ROOT / "soak" / "final_report_1.00.md"
VERSION = "1.00"
START = datetime(2026, 11, 30, 22, 27, 33)
SAMPLE_MIN = 5.0
MAX_GAP_MIN = 15.0


def load() -> list[dict]:
    rows: list[dict] = []
    with CSV.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            try:
                t = datetime.strptime(r["time"], "%Y-%m-%d %H:%M:%S")
            except (KeyError, ValueError):
                continue
            if r.get("version") not in (VERSION, "") or t < START:
                continue
            rows.append(
                {
                    "t": t,
                    "battery": int(r.get("battery") or 0),
                    "temp": int(r.get("temp") or 0),
                    "charging": int(r.get("charging") or 0),
                    "used_kb": int(r.get("mem_used_kb") or 0),
                    "pid": r.get("pid", ""),
                    "crash": int(r.get("crash") or 0),
                }
            )
    return rows


def main() -> int:
    rows = load()
    if not rows:
        print("no rows for", VERSION)
        return 1

    first, last = rows[0]["t"], rows[-1]["t"]
    span_h = (last - first).total_seconds() / 3600
    gaps = [
        (a["t"], b["t"], (b["t"] - a["t"]).total_seconds() / 60)
        for a, b in zip(rows, rows[1:])
        if (b["t"] - a["t"]).total_seconds() / 60 > MAX_GAP_MIN
    ]
    max_gap = max([g[2] for g in gaps], default=0.0)

    # 采样覆盖率：每两个样本之间最多只记 5 分钟，避免把设备关机的大空洞算成在跑。
    coverage_min = 0.0
    for a, b in zip(rows, rows[1:]):
        coverage_min += min((b["t"] - a["t"]).total_seconds() / 60, SAMPLE_MIN)
    coverage_h = coverage_min / 60

    pids = {r["pid"] for r in rows if r["pid"]}
    crashes = sum(r["crash"] for r in rows)
    low_batt = min(r["battery"] for r in rows)
    hot = max(r["temp"] for r in rows)
    mem = max(r["used_kb"] for r in rows)

    complete = coverage_h >= 23.5
    stable = max_gap <= MAX_GAP_MIN and crashes == 0 and len(pids) == 1
    if span_h < 23.5:
        verdict = "IN PROGRESS"
    elif complete and stable:
        verdict = "PASS"
    else:
        verdict = "FAIL"

    lines = [
        f"# {VERSION} 24h 常驻回归报告",
        "",
        f"- 版本：`{VERSION}`",
        f"- 窗口：`{first:%Y-%m-%d %H:%M:%S}` → `{last:%Y-%m-%d %H:%M:%S}`",
        f"- 时间跨度：{span_h:.2f} h",
        f"- 有效覆盖：**{coverage_h:.2f} h** / 24 h",
        f"- 样本：{len(rows)} 条",
        f"- 最大采样间隔：**{max_gap:.1f} min**",
        f"- PID 集合：{', '.join(sorted(pids))}",
        f"- crash 计数：{crashes}",
        f"- 最低电量：{low_batt}%",
        f"- 最高温度：{hot / 10:.1f} °C",
        f"- 峰值内存：{mem / 1024:.0f} MB",
        f"- 结论：**{verdict}**",
        "",
        "## 判定",
        "",
        "| 项 | 门槛 | 实测 | 结果 |",
        "| --- | --- | --- | --- |",
        f"| 有效覆盖 | ≥23.5h | {coverage_h:.2f}h | {'通过' if complete else '失败'} |",
        f"| 最大间隔 | ≤15min | {max_gap:.1f}min | {'通过' if max_gap <= MAX_GAP_MIN else '失败'} |",
        f"| crash | 0 | {crashes} | {'通过' if crashes == 0 else '失败'} |",
        f"| PID 稳定性 | 1 个 | {len(pids)} 个 | {'通过' if len(pids) == 1 else '失败'} |",
        "",
        "## 断档",
        "",
    ]
    if gaps:
        lines += ["| 开始 | 结束 | 时长 |", "| --- | --- | --- |"]
        for a, b, m in gaps:
            lines.append(f"| {a:%Y-%m-%d %H:%M:%S} | {b:%Y-%m-%d %H:%M:%S} | {m:.1f} min |")
    else:
        lines.append("无 >15min 断档。")

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(OUT)
    print(verdict)
    return 0


if __name__ == "__main__":
    sys.exit(main())
