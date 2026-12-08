from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 15", "versionCode = 16").replace('versionName = "0.4.11"', 'versionName = "0.4.12"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.11", "版本：0.4.12")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.12" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.12 — 2026-11-17\n\n- Spine 改为整屏背景，事件流作为左侧浮层\n- 去掉角色区独立色块与中间分界，模型和卡片同底\n- 去掉刘海安全区 padding，背景延伸到物理边缘\n\n",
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
    s = p.read_text(encoding="utf-8").replace("v0.4.11", "v0.4.12")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 10.7 MB，`assembleDebug` 成功，2026-11-17 13:01", "约 10.7 MB，`assembleDebug` 成功，2026-11-17 13:06")
s = s.replace("版本：`0.4.11`（versionCode 15）", "版本：`0.4.12`（versionCode 16）")
s = s.replace("versionCode = 15", "versionCode = 16")
s = s.replace('versionName = "0.4.11"', 'versionName = "0.4.12"')
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.12")
