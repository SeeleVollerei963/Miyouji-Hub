from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 20", "versionCode = 21").replace('versionName = "0.4.13"', 'versionName = "0.4.14"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.13", "版本：0.4.14")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.14" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.14 — 2026-11-17\n\n- 新增离线桌宠 PET 模式：停桥轮询、停唤醒、停云 Agent\n- 只播缓存语音/系统 TTS，点角色切换本地台词与动作\n- 菜单新增“离线桌宠”开关，断网也能陪伴\n\n",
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
    s = p.read_text(encoding="utf-8").replace("v0.4.13", "v0.4.14")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 10.7 MB，`assembleDebug` 成功，2026-11-17 15:12", "约 10.7 MB，`assembleDebug` 成功，2026-11-17 15:55")
s = s.replace("版本：`0.4.13`（versionCode 20，便于覆盖安装）", "版本：`0.4.14`（versionCode 21）")
s = s.replace("versionCode = 20", "versionCode = 21")
s = s.replace('versionName = "0.4.13"', 'versionName = "0.4.14"')
if "## 离线桌宠 PET" not in s:
    s = s.replace(
        "## 左上角菜单",
        "## 离线桌宠 PET\n\n- 菜单 **离线桌宠 · 开** 进入\n- 停掉桥轮询、唤醒服务和 DeepSeek 请求\n- 只使用本地缓存语音和系统 TTS\n- 点角色切换台词和 Spine 动作\n- 再点一次菜单项恢复在线模式\n\n## 左上角菜单",
    )
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.14 PET")
