from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 33", "versionCode = 34").replace('versionName = "0.4.26"', 'versionName = "0.4.27"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.26", "版本：0.4.27")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.27" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.27 — 2026-11-17\n\n- 修复“天空岛/世界树”区服名导致的 -1 param error\n- 每日便笺改用 DS2 签名（query 排序）\n- 扫码 Cookie 补齐 ltmid_v2/mid，旧扫码登录需重新扫码\n- 401/10001 会标记失效并提醒重新扫码\n\n",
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
    s = p.read_text(encoding="utf-8").replace("v0.4.26", "v0.4.27")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 12.8 MB，`assembleDebug` 成功，2026-11-17 19:55", "约 13.0 MB，`assembleDebug` 成功，2026-11-17 20:05")
s = s.replace("版本：`0.4.26`（versionCode 33）", "版本：`0.4.27`（versionCode 34）")
s = s.replace("versionCode = 33", "versionCode = 34")
s = s.replace('versionName = "0.4.26"', 'versionName = "0.4.27"')
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.27 mihoyo fix")
