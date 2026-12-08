from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 16", "versionCode = 17").replace('versionName = "0.4.12"', 'versionName = "0.4.13"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.12", "版本：0.4.13")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.13" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.13 — 2026-11-17\n\n- Spine 全屏铺底，事件流改为左侧透明浮层\n- 取消事件区/角色区的独立底色与安全区 padding\n- 模型右移并缩到 0.68 屏高，避免压住事件文字\n\n",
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
    s = p.read_text(encoding="utf-8").replace("v0.4.12", "v0.4.13")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 10.7 MB，`assembleDebug` 成功，2026-11-17 13:06", "约 10.7 MB，`assembleDebug` 成功，2026-11-17 13:12")
s = s.replace("版本：`0.4.12`（versionCode 16）", "版本：`0.4.13`（versionCode 17）")
s = s.replace("versionCode = 16", "versionCode = 17")
s = s.replace('versionName = "0.4.12"', 'versionName = "0.4.13"')
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.13")
