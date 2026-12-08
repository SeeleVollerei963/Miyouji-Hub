from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 31", "versionCode = 32").replace('versionName = "0.4.24"', 'versionName = "0.4.25"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.24", "版本：0.4.25")
    f.write_text(s, encoding="utf-8")

privacy = base / "android/app/src/main/assets/docs/PRIVACY.md"
s = privacy.read_text(encoding="utf-8")
if "米游社 Cookie" not in s:
    s += "\n- 米游社 Cookie：仅保存在本机 SharedPreferences，用于读取每日便笺；不上传到本项目作者的服务器。\n"
    privacy.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.25" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.25 — 2026-11-17\n\n- 米游社便笺每 5 分钟后台轮询\n- 树脂满时生成本地事件，走待机主动唤醒\n- Cookie 仅本机保存，不写日志\n\n",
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
    s = p.read_text(encoding="utf-8").replace("v0.4.24", "v0.4.25")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 12.6 MB，`assembleDebug` 成功，2026-11-17 19:40", "约 12.6 MB，`assembleDebug` 成功，2026-11-17 19:48")
s = s.replace("版本：`0.4.24`（versionCode 31）", "版本：`0.4.25`（versionCode 32）")
s = s.replace("versionCode = 31", "versionCode = 32")
s = s.replace('versionName = "0.4.24"', 'versionName = "0.4.25"')
s = s.replace("- 读取每日便笺：树脂、委托、派遣", "- 读取每日便笺：树脂、委托、派遣\n- 后台每 5 分钟轮询，树脂满生成本地事件")
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.25 mihoyo poll")
