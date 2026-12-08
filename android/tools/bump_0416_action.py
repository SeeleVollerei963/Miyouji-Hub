from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 22", "versionCode = 23").replace('versionName = "0.4.15"', 'versionName = "0.4.16"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.15", "版本：0.4.16")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.16" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.16 — 2026-11-17\n\n- 动作状态机：新动作 clearTracks，打断旧动作和排队 idle\n- 非 SPEAK 动作先停旧语音，避免两句话叠加\n- PET 连续点角色时台词/动作立即切换\n\n",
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
    s = p.read_text(encoding="utf-8").replace("v0.4.15", "v0.4.16")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 10.7 MB，`assembleDebug` 成功，2026-11-17 16:02", "约 10.7 MB，`assembleDebug` 成功，2026-11-17 17:27")
s = s.replace("版本：`0.4.15`（versionCode 22）", "版本：`0.4.16`（versionCode 23）")
s = s.replace("versionCode = 22", "versionCode = 23")
s = s.replace('versionName = "0.4.15"', 'versionName = "0.4.16"')
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.16 action state")
