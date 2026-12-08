from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
for rel in [
    "android/README.md",
    "android/app/src/main/assets/docs/PRIVACY.md",
    "android/app/src/main/assets/docs/HELP.md",
    "android/app/src/main/assets/docs/CHANGELOG.md",
    "PRIVACY.md",
    "HELP.md",
    "CHANGELOG.md",
]:
    p = base / rel
    if not p.exists():
        continue
    s = p.read_text(encoding="utf-8-sig").replace("唤醒词", "唤醒")
    p.write_text(s, encoding="utf-8")
print("renamed wake labels")
