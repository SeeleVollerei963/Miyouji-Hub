from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 18", "versionCode = 19").replace('versionName = "0.4.14"', 'versionName = "0.4.15"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.14", "版本：0.4.15")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.15" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.15 — 2026-11-17\n\n- 修复 Spine pma 贴图混合，去掉角色周围矩形色块\n- 事件区/模型区重新配比，模型靠近事件流并铺满右侧\n\n",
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
    s = p.read_text(encoding="utf-8").replace("v0.4.14", "v0.4.15")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 10.7 MB，`assembleDebug` 成功，2026-11-17 13:17", "约 10.7 MB，`assembleDebug` 成功，2026-11-17 14:30")
s = s.replace("版本：`0.4.14`（versionCode 18）", "版本：`0.4.15`（versionCode 19）")
s = s.replace("versionCode = 18", "versionCode = 19")
s = s.replace('versionName = "0.4.14"', 'versionName = "0.4.15"')
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.15")
