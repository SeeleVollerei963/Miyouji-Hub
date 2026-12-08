from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 26", "versionCode = 27").replace('versionName = "0.4.19"', 'versionName = "0.4.20"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.19", "版本：0.4.20")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.20" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.20 — 2026-11-17\n\n- 角色名字卡片宽度再减半，四张并排一行\n- 卡片保留编号、名字、属性、当前状态\n- 面板高度进一步收紧\n\n",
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
    s = p.read_text(encoding="utf-8").replace("v0.4.19", "v0.4.20")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 12.5 MB，`assembleDebug` 成功，2026-11-17 18:55", "约 12.5 MB，`assembleDebug` 成功，2026-11-17 19:00")
s = s.replace("版本：`0.4.19`（versionCode 26）", "版本：`0.4.20`（versionCode 27）")
s = s.replace("versionCode = 26", "versionCode = 27")
s = s.replace('versionName = "0.4.19"', 'versionName = "0.4.20"')
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.20 narrow cards")
