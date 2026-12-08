from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 36", "versionCode = 37").replace('versionName = "0.4.29"', 'versionName = "0.4.30"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.29", "版本：0.4.30")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.30" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.30 — 2026-11-17\n\n- “打开米游社完成验证”移到二维码下方，避免被裁切\n- 5003 时引导到“我的角色”解除验证\n\n",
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
    s = p.read_text(encoding="utf-8").replace("v0.4.29", "v0.4.30")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 13.0 MB，`assembleDebug` 成功，2026-11-17 20:25", "约 13.0 MB，`assembleDebug` 成功，2026-11-17 20:35")
s = s.replace("版本：`0.4.29`（versionCode 36）", "版本：`0.4.30`（versionCode 37）")
s = s.replace("versionCode = 36", "versionCode = 37")
s = s.replace('versionName = "0.4.29"', 'versionName = "0.4.30"')
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.30 verify button")
