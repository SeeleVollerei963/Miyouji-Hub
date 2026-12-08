from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 30", "versionCode = 31").replace('versionName = "0.4.23"', 'versionName = "0.4.24"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.23", "版本：0.4.24")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.24" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.24 — 2026-11-17\n\n- 设置页新增米游社只读：Cookie、UID、区服\n- 支持网页登录米游社抓 Cookie\n- 读取每日便笺：树脂、委托、派遣\n- Cookie 仅保存在本机 SharedPreferences\n\n",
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
    s = p.read_text(encoding="utf-8").replace("v0.4.22", "v0.4.24").replace("v0.4.23", "v0.4.24")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 12.5 MB，`assembleDebug` 成功，2026-11-17 19:28", "约 12.6 MB，`assembleDebug` 成功，2026-11-17 19:40")
s = s.replace("版本：`0.4.23`（versionCode 30）", "版本：`0.4.24`（versionCode 31）")
s = s.replace("versionCode = 30", "versionCode = 31")
s = s.replace('versionName = "0.4.23"', 'versionName = "0.4.24"')
if "## 米游社只读" not in s:
    s = s.replace(
        "## 待机 / 唤醒",
        "## 米游社只读\n\n- 设置页填 Cookie / UID / 区服\n- 支持网页登录后抓 Cookie\n- 读取每日便笺：树脂、委托、派遣\n- Cookie 只存本机，不写日志\n\n## 待机 / 唤醒",
    )
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.24 mihoyo read-only")
