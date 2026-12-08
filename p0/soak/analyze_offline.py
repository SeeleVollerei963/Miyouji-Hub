import re
from datetime import datetime
from pathlib import Path

p = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\p0\soak\soak_offline_final.log")
start = datetime(2026, 11, 29, 21, 36, 0)
rows = []
creates = []
appcreates = []
crashes = []
for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
    m = re.match(r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\.\d+ (.*)$", line)
    if not m:
        continue
    t = datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S")
    if t < start:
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
    if "FATAL" in msg or "ANR" in msg or "crash" in msg.lower():
        crashes.append((t, msg))

print("first", rows[0][0] if rows else None, "last", rows[-1][0] if rows else None)
print("span_h", round((rows[-1][0] - rows[0][0]).total_seconds()/3600, 2) if rows else 0)
print("samples", len(rows))
print("coverage_h", round(sum(min((b[0]-a[0]).total_seconds()/60, 5) for a,b in zip(rows, rows[1:]))/60, 2))
gaps = [(a[0], b[0], round((b[0]-a[0]).total_seconds()/60,1)) for a,b in zip(rows, rows[1:]) if (b[0]-a[0]).total_seconds()/60 > 15]
print("gaps", len(gaps), gaps[:10])
print("battery_min", min(r[1] for r in rows if r[1] is not None))
print("battery_max", max(r[1] for r in rows if r[1] is not None))
print("charging_false", sum(1 for r in rows if r[2] == "false"))
print("bridge", sorted({r[4] for r in rows if r[4]}))
print("service_creates", len(creates), [str(t) for t,_ in creates])
print("app_creates", len(appcreates), [str(t) for t,_ in appcreates])
print("crashes", len(crashes), crashes[:5])
print("first_rows", rows[:3])
print("last_rows", rows[-3:])
