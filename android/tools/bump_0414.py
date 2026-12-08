from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 17", "versionCode = 18").replace('versionName = "0.4.13"', 'versionName = "0.4.14"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.13", "版本：0.4.14")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.14" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.14 — 2026-11-17\n\n- 三组设置卡改为 Activity 内 overlay，不再开 PopupWindow\n- 修复打开卡片时华为物理刘海区域变黑\n- 遮罩点击关闭、返回键关闭\n\n",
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
    s = p.read_text(encoding="utf-8").replace("v0.4.13", "v0.4.14")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 10.7 MB，`assembleDebug` 成功，2026-11-17 13:12", "约 10.7 MB，`assembleDebug` 成功，2026-11-17 13:17")
s = s.replace("版本：`0.4.13`（versionCode 17）", "版本：`0.4.14`（versionCode 18）")
s = s.replace("versionCode = 17", "versionCode = 18")
s = s.replace('versionName = "0.4.13"', 'versionName = "0.4.14"')
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.14")
