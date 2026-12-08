from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 34", "versionCode = 35").replace('versionName = "0.4.27"', 'versionName = "0.4.28"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.27", "版本：0.4.28")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.28" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.28 — 2026-11-17\n\n- 5003/1034 区分为风控，不再误判成登录失效\n- 风控时提示开启米游社“实时便笺”\n- 便笺请求带稳定 x-rpc-device_id\n- 重新扫码的 Cookie 已包含 ltmid_v2\n\n",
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
    s = p.read_text(encoding="utf-8").replace("v0.4.27", "v0.4.28")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 13.0 MB，`assembleDebug` 成功，2026-11-17 20:05", "约 13.0 MB，`assembleDebug` 成功，2026-11-17 20:15")
s = s.replace("版本：`0.4.27`（versionCode 34）", "版本：`0.4.28`（versionCode 35）")
s = s.replace("versionCode = 34", "versionCode = 35")
s = s.replace('versionName = "0.4.27"', 'versionName = "0.4.28"')
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.28 risk")
