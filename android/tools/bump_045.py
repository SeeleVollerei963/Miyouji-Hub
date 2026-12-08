from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 8", "versionCode = 9").replace('versionName = "0.4.4"', 'versionName = "0.4.5"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.4", "版本：0.4.5")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.5" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.5 — 2026-11-17\n\n- Spine 水平居中改为当前 idle 姿态整体包围盒中心\n- 背景、头像区与事件卡片统一为夜海军蓝渐变\n\n",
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
    s = p.read_text(encoding="utf-8").replace("v0.4.4", "v0.4.5")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 10.6 MB，`assembleDebug` 成功，2026-11-17 12:14", "约 10.6 MB，`assembleDebug` 成功，2026-11-17 12:20")
s = s.replace("版本：`0.4.4`（versionCode 8）", "版本：`0.4.5`（versionCode 9）")
s = s.replace("versionCode = 8", "versionCode = 9")
s = s.replace('versionName = "0.4.4"', 'versionName = "0.4.5"')
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.5")
