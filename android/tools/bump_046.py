from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 9", "versionCode = 10").replace('versionName = "0.4.5"', 'versionName = "0.4.6"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.5", "版本：0.4.6")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.6" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.6 — 2026-11-17\n\n- 三横点移到左上角，去掉左侧竖排导航\n- 听我说、测试、连接、皮肤、唤醒、锁定全部收进菜单\n- 面板锚定左上角，头部固定、列表滚动、版本固定\n\n",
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
    s = p.read_text(encoding="utf-8").replace("v0.4.5", "v0.4.6")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 10.6 MB，`assembleDebug` 成功，2026-11-17 12:20", "约 10.7 MB，`assembleDebug` 成功，2026-11-17 12:33")
s = s.replace("版本：`0.4.5`（versionCode 9）", "版本：`0.4.6`（versionCode 10）")
s = s.replace("versionCode = 9", "versionCode = 10")
s = s.replace('versionName = "0.4.5"', 'versionName = "0.4.6"')
s = s.replace("| 右上角三横点菜单 + 主页入口 | |", "| 左上角三横点菜单 + 主页入口（去掉左侧导航） | |")
s = s.replace("## 右上角菜单", "## 左上角菜单")
s = s.replace(
    "右上角固定一个三横点按钮，点击弹出锚定右上角的下拉面板：",
    "左上角固定一个三横点按钮，点击弹出锚定左上角的下拉面板；左侧竖排导航已移除：",
)
s = s.replace(
    "- 分割线下方：连接设置、当前皮肤、唤醒词、清空记忆、使用说明、法律与版权、隐私说明、更新日志、锁定终端",
    "- 分割线下方：听我说（录音 5 秒）、测试事件、连接设置、当前皮肤、唤醒词、清空记忆、使用说明、法律与版权、隐私说明、更新日志、锁定终端",
)
s = s.replace("screenshots/menu_main.png`、`screenshots/menu_v044.png", "screenshots/menu_left_main.png`、`screenshots/menu_left2.png")
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.6")
