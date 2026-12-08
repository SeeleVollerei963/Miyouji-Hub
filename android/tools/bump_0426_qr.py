from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 32", "versionCode = 33").replace('versionName = "0.4.25"', 'versionName = "0.4.26"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.25", "版本：0.4.26")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.26" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.26 — 2026-11-17\n\n- 米游社登录从 Cookie 输入改为扫码登录\n- 扫码确认后自动保存 Cookie，并自动读取 UID/区服\n- Cookie 失效时主动通知，并生成待机唤醒事件提醒重新扫码\n- 失效提醒只发一次，重新登录后自动恢复\n\n",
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
    s = p.read_text(encoding="utf-8").replace("v0.4.25", "v0.4.26")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 12.6 MB，`assembleDebug` 成功，2026-11-17 19:48", "约 12.8 MB，`assembleDebug` 成功，2026-11-17 19:55")
s = s.replace("版本：`0.4.25`（versionCode 32）", "版本：`0.4.26`（versionCode 33）")
s = s.replace("versionCode = 32", "versionCode = 33")
s = s.replace('versionName = "0.4.25"', 'versionName = "0.4.26"')
s = s.replace("- 设置页填 Cookie / UID / 区服", "- 米游社扫码登录，自动保存 Cookie 和 UID/区服")
s = s.replace("- 支持网页登录后抓 Cookie", "- Cookie 失效时主动通知并唤醒提醒")
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.26 mihoyo qr")
