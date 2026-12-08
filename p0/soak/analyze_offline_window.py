import re
from datetime import datetime, timedelta
from pathlib import Path

p = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\p0\soak\soak_offline_final.log")
start = datetime(2026, 11, 29, 21, 36, 0)
end = start + timedelta(hours=24)
rows = []
creates = []
appcreates = []
for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
    m = re.match(r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\.\d+ (.*)$", line)
    if not m:
        continue
    t = datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S")
    if not (start <= t <= end):
        continue
    msg = m.group(2)
    if msg.startswith("snapshot "):
        b = re.search(r"battery=(\d+)", msg)
        c = re.search(r"charging=(\w+)", msg)
        h = re.search(r"heapUsedMb=(\d+)", msg)
        br = re.search(r"bridge=(\w+)", msg)
        rows.append((t, int(b.group(1)) if b else None, c.group(1) if c else None,
                     int(h.group(1)) if h else None, br.group(1) if br else None))
    if msg.startswith("service create"):
        creates.append((t, msg))
    if msg.startswith("app onCreate"):
        appcreates.append((t, msg))

coverage = sum(min((b[0]-a[0]).total_seconds()/60, 5) for a,b in zip(rows, rows[1:]))/60
gaps = [(a[0], b[0], round((b[0]-a[0]).total_seconds()/60,1)) for a,b in zip(rows, rows[1:]) if (b[0]-a[0]).total_seconds()/60 > 15]
print("window", start, "->", end)
print("first", rows[0][0], "last", rows[-1][0])
print("span_h", round((rows[-1][0]-rows[0][0]).total_seconds()/3600,2))
print("coverage_h", round(coverage,2), "samples", len(rows))
print("max_gap", max([g[2] for g in gaps], default=0), "gaps", gaps)
print("battery_min", min(r[1] for r in rows if r[1] is not None))
print("battery_max", max(r[1] for r in rows if r[1] is not None))
print("charging_false", sum(1 for r in rows if r[2]=="false"))
print("bridge_states", {s: sum(1 for r in rows if r[4]==s) for s in {r[4] for r in rows}})
print("app_creates", [(str(t),m) for t,m in appcreates])
print("service_creates", [(str(t),m) for t,m in creates])
print("offline_transitions")
prev=None
for r in rows:
    if r[4]!=prev:
        print(str(r[0]), r[4])
        prev=r[4]
