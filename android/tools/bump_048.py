from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 11", "versionCode = 12").replace('versionName = "0.4.7"', 'versionName = "0.4.8"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.7", "版本：0.4.8")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.8" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.8 — 2026-11-17\n\n- 顶部导航高度减半，三横点去掉悬浮底、贴左上角\n- 面板改为三组卡片，宽度/高度各收约 1/3\n- 点击直接展开，不再做淡入下移\n\n",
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
    s = p.read_text(encoding="utf-8").replace("v0.4.7", "v0.4.8")
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 10.6 MB，`assembleDebug` 成功，2026-11-17 12:41", "约 10.6 MB，`assembleDebug` 成功，2026-11-17 12:44")
s = s.replace("版本：`0.4.7`（versionCode 11）", "版本：`0.4.8`（versionCode 12）")
s = s.replace("versionCode = 11", "versionCode = 12")
s = s.replace('versionName = "0.4.7"', 'versionName = "0.4.8"')
s = s.replace(
    "左上角固定一个三横点按钮，点击弹出锚定左上角的下拉面板；左侧竖排导航已移除：",
    "左上角固定一个贴边三横点（无悬浮底），点击直接展开紧凑面板；左侧竖排导航已移除：",
)
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.8")
