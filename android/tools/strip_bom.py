from pathlib import Path

root = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\res")
count = 0
for p in root.rglob("*.xml"):
    data = p.read_bytes()
    if data.startswith(b"\xef\xbb\xbf"):
        p.write_bytes(data[3:])
        count += 1
        print("stripped", p)
print("total", count)
