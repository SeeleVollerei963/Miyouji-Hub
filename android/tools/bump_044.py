from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 7", "versionCode = 8").replace('versionName = "0.4.3"', 'versionName = "0.4.4"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.3", "版本：0.4.4")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.4" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.4 — 2026-11-17\n\n- 右上角三横点菜单：头像 + 昵称 + 主页入口\n- 锚定右上角下拉面板，淡入 + 轻微下移\n- 当前皮肤高亮、点击外部关闭、底栏版本号\n\n",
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
    s = p.read_text(encoding="utf-8").replace("v0.4.3", "v0.4.4")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 10.1 MB，`assembleDebug` 成功，2026-11-17 12:03", "约 10.1 MB，`assembleDebug` 成功，2026-11-17 12:14")
s = s.replace("版本：`0.4.3`（versionCode 7）", "版本：`0.4.4`（versionCode 8）")
s = s.replace("versionCode = 7", "versionCode = 8")
s = s.replace('versionName = "0.4.3"', 'versionName = "0.4.4"')
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.4")
