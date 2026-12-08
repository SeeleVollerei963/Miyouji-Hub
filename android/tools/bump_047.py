from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 10", "versionCode = 11").replace('versionName = "0.4.6"', 'versionName = "0.4.7"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.6", "版本：0.4.7")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.7" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.7 — 2026-11-17\n\n- Spine 背景改为与事件卡片一致的 panel2 → panel 渐变\n- 开启刘海短边布局，去掉左右黑边留白\n\n",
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
    s = p.read_text(encoding="utf-8").replace("v0.4.6", "v0.4.7")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 10.7 MB，`assembleDebug` 成功，2026-11-17 12:33", "约 10.6 MB，`assembleDebug` 成功，2026-11-17 12:41")
s = s.replace("版本：`0.4.6`（versionCode 10）", "版本：`0.4.7`（versionCode 11）")
s = s.replace("versionCode = 10", "versionCode = 11")
s = s.replace('versionName = "0.4.6"', 'versionName = "0.4.7"')
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.7")
