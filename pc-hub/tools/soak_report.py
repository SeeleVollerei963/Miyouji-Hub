"""24h soak 汇总：读 pc-hub/soak/*.csv + 中枢日志，输出 Markdown 报告。

用法：python tools/soak_report.py [--out docs/SOAK_REPORT.md]
"""
from __future__ import annotations

import argparse
import csv
import os
import re
import sys
from datetime import datetime, timedelta

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001
    pass

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read_csv(path: str) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    with open(path, "r", encoding="utf-8-sig", newline="") as fh:
        rd = csv.DictReader(fh)
        for r in rd:
            if r.get("ts"):
                rows.append({k: (v or "") for k, v in r.items()})
    return rows


def parse_ts(s: str) -> datetime | None:
    """CSV 时间是本地时间带偏移（+08:00）；直接取前面的墙钟时间做本地时间轴。"""
    s = s.strip()
    m = re.match(r"(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})", s)
    if not m:
        return None
    return datetime.strptime(m.group(1), "%Y-%m-%dT%H:%M:%S")


def log_connects(log_path: str) -> list[datetime]:
    out: list[datetime] = []
    if not os.path.exists(log_path):
        return out
    with open(log_path, "r", encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            m = re.match(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) \[info\] 手机已连接: (.+)", line.strip())
            if m:
                try:
                    out.append(datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S").replace(tzinfo=None))
                except ValueError:
                    pass
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "..", "docs", "SOAK_REPORT.md"))
    a = ap.parse_args()

    soak_dir = os.path.join(HERE, "soak")
    csvs = sorted(
        (os.path.join(soak_dir, n) for n in os.listdir(soak_dir) if n.endswith(".csv")),
        key=os.path.getmtime,
    ) if os.path.isdir(soak_dir) else []
    if not csvs:
        print("no soak csv")
        return 1

    rows: list[dict[str, str]] = []
    for c in csvs:
        rows.extend(read_csv(c))

    stamps = [parse_ts(r["ts"]) for r in rows]
    pairs = [(t, r) for t, r in zip(stamps, rows) if t]
    if not pairs:
        print("no parsable rows")
        return 1
    pairs.sort(key=lambda p: p[0])
    start, end = pairs[0][0], pairs[-1][0]
    span_h = (end - start).total_seconds() / 3600

    gaps, prev = [], None
    for t, _ in pairs:
        if prev and (t - prev).total_seconds() > 300:
            gaps.append((prev, t, (t - prev).total_seconds() / 3600))
        prev = t

    def num(r, key):
        try:
            return float(str(r.get(key, "")).strip())
        except ValueError:
            return None

    clients = [num(r, "clients") for _, r in pairs]
    clients_ok = [c for c in clients if c is not None]
    online_ratio = (sum(1 for c in clients_ok if c >= 1) / len(clients_ok) * 100) if clients_ok else 0

    # 只在“无中断的观测窗”里统计在线率：夜间关机/手机休眠导致的 0 不算故障
    windows: list[list[tuple[datetime, dict[str, str]]]] = []
    cur: list[tuple[datetime, dict[str, str]]] = []
    prev_t = None
    for t, r in pairs:
        if prev_t and (t - prev_t).total_seconds() > 300 and cur:
            windows.append(cur)
            cur = []
        cur.append((t, r))
        prev_t = t
    if cur:
        windows.append(cur)
    eff = [item for w in windows for item in w]
    eff_clients = [c for c in (num(r, "clients") for _, r in eff) if c is not None]
    eff_ratio = (sum(1 for c in eff_clients if c >= 1) / len(eff_clients) * 100) if eff_clients else 0

    buckets: dict[str, list[float]] = {}
    for t, r in pairs:
        v = num(r, "clients")
        if v is None:
            continue
        buckets.setdefault(t.strftime("%m-%d %H时"), []).append(v)

    rss = [v for v in (num(r, "rss_mb") for _, r in pairs) if v is not None]
    cpu = [v for v in (num(r, "cpu_pct") for _, r in pairs) if v is not None]
    threads = [v for v in (num(r, "threads") for _, r in pairs) if v is not None]

    log_path = os.path.join(os.environ.get("LOCALAPPDATA", ""), "MiYouJiHub", "logs",
                            f"hub-{end.strftime('%Y%m%d')}.log")
    connects = log_connects(log_path)
    conn_in_span = [c for c in connects if start <= c <= end]

    lines = [
        "# 24h 稳定性汇总（中枢）",
        "",
        f"- 数据源：`pc-hub/soak/bridge-rate-*.csv`（{len(csvs)} 个文件，{len(pairs)} 个采样点）",
        f"- 统计区间：{start:%Y-%m-%d %H:%M} → {end:%Y-%m-%d %H:%M}（{span_h:.1f} 小时）",
        f"- 手机在线率（全量）：**{online_ratio:.1f}%**",
        f"- 手机在线率（仅观测窗，剔除关机/休眠中断）：**{eff_ratio:.1f}%**（{len(windows)} 段观测窗，{len(eff)} 个采样）",
        f"- 内存 RSS：均值 **{sum(rss)/len(rss):.1f} MB**，峰值 **{max(rss):.1f} MB**" if rss else "- 内存：无数据",
        f"- CPU：均值 **{sum(cpu)/len(cpu):.2f}%**，峰值 **{max(cpu):.2f}%**" if cpu else "- CPU：无数据",
        f"- 线程数：均值 **{sum(threads)/len(threads):.1f}**，峰值 **{int(max(threads))}**" if threads else "- 线程：无数据",
        f"- 日志内「手机已连接」次数：**{len(conn_in_span)}**（全日志 {len(connects)}）",
        "",
    ]
    if gaps:
        lines.append("## 采样中断（> 5 分钟，通常是关机/睡眠）")
        lines.append("")
        for g0, g1, h in gaps[:12]:
            lines.append(f"- {g0:%m-%d %H:%M} → {g1:%m-%d %H:%M}（{h:.1f} h）")
        lines.append("")
    else:
        lines.append("## 采样中断\n\n无（采样连续）。\n")

    lines += ["## 分时在线率", "", "| 小时 | 采样 | 在线 | 在线率 |", "|------|-----:|-----:|-------:|"]
    for h in sorted(buckets):
        vals = buckets[h]
        if not vals:
            continue
        on = sum(1 for v in vals if v >= 1)
        lines.append(f"| {h} | {len(vals)} | {on} | {on*100//len(vals)}% |")
    lines.append("")

    # 修复口径：0.4.33/0.4.34 之后（23:20 起）单独统计
    fix = [(t, r) for t, r in pairs if t >= datetime(2026, 12, 10, 23, 20)]
    if fix:
        v = [num(r, "clients") for _, r in fix]
        v2 = [x for x in v if x is not None]
        on2 = sum(1 for x in v2 if x >= 1)
        ratio2 = on2 * 100 / len(v2) if v2 else 0
        lines += [f"## 修复后（23:20 起）在线率：**{ratio2:.0f}%**（{on2}/{len(v2)} 个采样）", ""]


    lines += [
        "## 结论",
        "",
        f"- {'✅' if eff_ratio >= 80 else '⚠️'} 观测窗在线率 {eff_ratio:.1f}%"
        + ("（≥80%，达标）" if eff_ratio >= 80 else "（<80%，需查断连原因）"),
        f"- {'✅' if rss and max(rss) < 400 else '⚠️'} 内存峰值 {max(rss):.0f} MB" if rss else "",
        "- 结论由 `pc-hub/tools/soak_report.py` 自动生成；采样点来自 `tools/sampler` 后台任务（60s 一次 /health）。",
    ]
    lines = [ln for ln in lines if ln != ""] or lines
    out = "\n".join(lines) + "\n"
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(out)
    print(out)
    print(f"\nwritten: {os.path.abspath(a.out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
