from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 27", "versionCode = 28").replace('versionName = "0.4.20"', 'versionName = "0.4.21"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.20", "版本：0.4.21")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.21" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.21 — 2026-11-17\n\n- 菜单“唤醒词”改为“唤醒”\n- 唤醒加 30 秒冷却，避免反复被拉起\n- 唤醒词必须出现在句首或极短句里，过滤长句误触\n- 增加 RMS 音量门槛，减少环境噪声触发\n\n",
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
    s = p.read_text(encoding="utf-8").replace("v0.4.20", "v0.4.21")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 12.5 MB，`assembleDebug` 成功，2026-11-17 19:00", "约 12.5 MB，`assembleDebug` 成功，2026-11-17 19:15")
s = s.replace("版本：`0.4.20`（versionCode 27）", "版本：`0.4.21`（versionCode 28）")
s = s.replace("versionCode = 27", "versionCode = 28")
s = s.replace('versionName = "0.4.20"', 'versionName = "0.4.21"')
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.21 wake optimization")
