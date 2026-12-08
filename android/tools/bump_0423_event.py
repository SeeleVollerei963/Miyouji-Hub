from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 29", "versionCode = 30").replace('versionName = "0.4.22"', 'versionName = "0.4.23"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.22", "版本：0.4.23")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.23" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.23 — 2026-11-17\n\n- 后端事件触发待机唤醒实测通过（resin.full）\n- 树脂满/委托完成/派遣完成/高优先级事件分别播报\n- 事件播报结束后自动进入聆听录音\n\n",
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
    s = p.read_text(encoding="utf-8").replace("v0.4.22", "v0.4.23")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 12.5 MB，`assembleDebug` 成功，2026-11-17 19:22", "约 12.5 MB，`assembleDebug` 成功，2026-11-17 19:28")
s = s.replace("版本：`0.4.22`（versionCode 29）", "版本：`0.4.23`（versionCode 30）")
s = s.replace("versionCode = 29", "versionCode = 30")
s = s.replace('versionName = "0.4.22"', 'versionName = "0.4.23"')
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.23 event wake")
