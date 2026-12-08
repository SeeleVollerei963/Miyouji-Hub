from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 23", "versionCode = 24").replace('versionName = "0.4.16"', 'versionName = "0.4.17"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.16", "版本：0.4.17")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.17" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.17 — 2026-11-17\n\n- 每套皮肤独立语速/音高：愈生佑翎、白希、死之律者、死生之律者\n- 新增 14 条缓存语音，PET 与在线事件共用\n- 在线事件增加 start/screenshot/notify 动作与台词\n- PET 台词扩到 19 条，覆盖 SPEAK/HAPPY/THINK/WAVE\n\n",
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
    s = p.read_text(encoding="utf-8").replace("v0.4.16", "v0.4.17")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 10.7 MB，`assembleDebug` 成功，2026-11-17 17:27", "约 12.0 MB，`assembleDebug` 成功，2026-11-17 17:35")
s = s.replace("版本：`0.4.16`（versionCode 23）", "版本：`0.4.17`（versionCode 24）")
s = s.replace("versionCode = 23", "versionCode = 24")
s = s.replace('versionName = "0.4.16"', 'versionName = "0.4.17"')
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.17 voice/actions")
