from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 24", "versionCode = 25").replace('versionName = "0.4.17"', 'versionName = "0.4.18"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.17", "版本：0.4.18")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.18" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.18 — 2026-11-17\n\n- 皮肤 03 由“死之律者”更名为“彼岸双生·黑希”\n- 属性统一为量子·物理，和官方彼岸双生一致\n- 黑希音色保持更低音高/更慢语速\n\n",
        1,
    )
changelog.write_text(s, encoding="utf-8")

for name in ["LEGAL.md", "PRIVACY.md", "HELP.md", "CHANGELOG.md"]:
    (base / name).write_text((base / "android/app/src/main/assets/docs" / name).read_text(encoding="utf-8"), encoding="utf-8")

for p in [
    base / "android/app/src/main/res/layout-land/activity_main.xml",
    base / "android/app/src/main/res/layout/activity_main.xml",
    base / "android/app/src/main/res/layout/popup_menu.xml",
    base / "android/app/src/main/res/layout/dialog_skin.xml",
]:
    s = p.read_text(encoding="utf-8").replace("v0.4.17", "v0.4.18")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 12.0 MB，`assembleDebug` 成功，2026-11-17 17:35", "约 12.5 MB，`assembleDebug` 成功，2026-11-17 18:45")
s = s.replace("版本：`0.4.17`（versionCode 24）", "版本：`0.4.18`（versionCode 25）")
s = s.replace("versionCode = 24", "versionCode = 25")
s = s.replace('versionName = "0.4.17"', 'versionName = "0.4.18"')
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.18 black Seele rename")
