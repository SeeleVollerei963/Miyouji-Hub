from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 12", "versionCode = 13").replace('versionName = "0.4.8"', 'versionName = "0.4.9"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.8", "版本：0.4.9")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.9" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.9 — 2026-11-17\n\n- 事件流与角色区去掉 1dp 分隔线，左右 padding 归零\n- GL 渐变覆盖整个 Surface，去掉 FitViewport 左右 letterbox\n\n",
        1,
    )
changelog.write_text(s, encoding="utf-8")

for name in ["LEGAL.md", "PRIVACY.md", "HELP.md", "CHANGELOG.md"]:
    (base / name).write_text((base / "android/app/src/main/assets/docs" / name).read_text(encoding="utf-8"), encoding="utf-8")

for p in [
    base / "android/app/src/main/res/layout-land/activity_main.xml",
    base / "android/app/src/main/res/layout/activity_main.xml",
    base / "android/app/src/main/res/layout/popup_menu.xml",
]:
    s = p.read_text(encoding="utf-8").replace("v0.4.8", "v0.4.9")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 10.6 MB，`assembleDebug` 成功，2026-11-17 12:44", "约 10.6 MB，`assembleDebug` 成功，2026-11-17 12:50")
s = s.replace("版本：`0.4.8`（versionCode 12）", "版本：`0.4.9`（versionCode 13）")
s = s.replace("versionCode = 12", "versionCode = 13")
s = s.replace('versionName = "0.4.8"', 'versionName = "0.4.9"')
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.9")
