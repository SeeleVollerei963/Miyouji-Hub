from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")

# UI / code
for rel in [
    "android/app/src/main/java/com/seele/agest/SpineSkins.kt",
    "android/app/src/main/java/com/seele/agest/MainActivity.kt",
    "android/app/src/main/res/layout/dialog_skin.xml",
]:
    p = base / rel
    s = p.read_text(encoding="utf-8-sig")
    s = s.replace('SpineSkin(2, "死之律者"', 'SpineSkin(2, "彼岸双生·黑希"')
    s = s.replace('"死之律者"', '"彼岸双生·黑希"')
    s = s.replace('android:text="死之律者"', 'android:text="彼岸双生·黑希"')
    p.write_text(s, encoding="utf-8")

# docs / readmes
for rel in [
    "android/README.md",
    "android/app/src/main/assets/docs/LEGAL.md",
    "android/app/src/main/assets/docs/CHANGELOG.md",
    "LEGAL.md",
    "CHANGELOG.md",
    "assets/spine/README.md",
    "docs/一页纸速览.md",
    "docs/希儿Agest_实体原神助手方案.md",
    "theme/README.md",
]:
    p = base / rel
    if not p.exists():
        continue
    s = p.read_text(encoding="utf-8-sig")
    s = s.replace("死之律者", "彼岸双生·黑希")
    p.write_text(s, encoding="utf-8")

print("renamed skin 03 to 彼岸双生·黑希")
