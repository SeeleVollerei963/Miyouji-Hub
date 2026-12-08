from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 25", "versionCode = 26").replace('versionName = "0.4.18"', 'versionName = "0.4.19"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.18", "版本：0.4.19")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.19" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.19 — 2026-11-17\n\n- 切换角色名字卡片高度从 108dp 收到 58dp（约 1/2）\n- 卡片改为横向：编号 + 名字/属性 + 当前状态\n- 面板更紧凑，不再顶满屏幕\n\n",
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
    s = p.read_text(encoding="utf-8").replace("v0.4.18", "v0.4.19")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 12.5 MB，`assembleDebug` 成功，2026-11-17 18:45", "约 12.5 MB，`assembleDebug` 成功，2026-11-17 18:55")
s = s.replace("版本：`0.4.18`（versionCode 25）", "版本：`0.4.19`（versionCode 26）")
s = s.replace("versionCode = 25", "versionCode = 26")
s = s.replace('versionName = "0.4.18"', 'versionName = "0.4.19"')
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.19 compact cards")
