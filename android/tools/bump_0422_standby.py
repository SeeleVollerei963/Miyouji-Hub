from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 28", "versionCode = 29").replace('versionName = "0.4.21"', 'versionName = "0.4.22"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.21", "版本：0.4.22")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.22" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.22 — 2026-11-17\n\n- 待机：屏幕常亮 + 18% 亮度，角色循环 idle\n- 唤醒：触屏 / 唤醒词 / 后端事件 → 全亮 + 聆听姿态 + 录音\n- 聆听使用 6_Thinking 并隐藏问号，避免“思考”误读\n- 对话结束 3.5 秒自动回待机，30 秒兜底\n\n",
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
    s = p.read_text(encoding="utf-8").replace("v0.4.21", "v0.4.22")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 12.5 MB，`assembleDebug` 成功，2026-11-17 19:15", "约 12.5 MB，`assembleDebug` 成功，2026-11-17 19:22")
s = s.replace("版本：`0.4.21`（versionCode 28）", "版本：`0.4.22`（versionCode 29）")
s = s.replace("versionCode = 28", "versionCode = 29")
s = s.replace('versionName = "0.4.21"', 'versionName = "0.4.22"')
if "## 待机 / 唤醒" not in s:
    s = s.replace(
        "## 离线桌宠 PET",
        "## 待机 / 唤醒\n\n- 待机：屏幕常亮、18% 亮度、角色循环 idle\n- 只响应触屏、唤醒词、后端事件\n- 任一触发：全亮、聆听姿态、开启 5 秒录音\n- 对话结束 3.5 秒回待机，30 秒兜底\n\n## 离线桌宠 PET",
    )
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.22 standby/listen")
