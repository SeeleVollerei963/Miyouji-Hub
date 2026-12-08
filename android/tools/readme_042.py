from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 10.1 MB，`assembleDebug` 成功，2026-11-17 11:47", "约 10.1 MB，`assembleDebug` 成功，2026-11-17 11:51")
s = s.replace("版本：`0.4.1`（versionCode 5）", "版本：`0.4.2`（versionCode 6）")
s = s.replace("versionCode = 5", "versionCode = 6")
s = s.replace('versionName = "0.4.1"', 'versionName = "0.4.2"')
s = s.replace("`screenshots/settings_theme_final.png`、`screenshots/legal3.png`", "`screenshots/settings_theme_final.png`、`screenshots/legal3.png`")
s = s.replace("- 图标：本机 Spine「死之律者」头像，黑红底 + 冰蓝/淡紫双环，含自适应与 48–192 px 传统图标",
              "- 图标：用户提供的希儿万圣节头像，黑蓝底 + 冰蓝/橙色柔光，含自适应、圆形与 48–192 px 传统图标")
readme.write_text(s, encoding="utf-8")

# XML preview version only; runtime still uses BuildConfig
for p in [
    base / "android/app/src/main/res/layout-land/activity_main.xml",
    base / "android/app/src/main/res/layout/activity_main.xml",
]:
    s = p.read_text(encoding="utf-8").replace('android:text="v0.4.1"', 'android:text="v0.4.2"')
    p.write_text(s, encoding="utf-8")

root = base / "README.md"
s = root.read_text(encoding="utf-8").replace("v0.4.1，已构建 APK", "v0.4.2，已构建 APK")
root.write_text(s, encoding="utf-8")

print("readme updated")
