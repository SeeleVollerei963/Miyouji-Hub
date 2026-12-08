from pathlib import Path
import re

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")

# 1) 版本号回 0.4.13 / code 17
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8")
s = s.replace("versionCode = 19", "versionCode = 17").replace('versionName = "0.4.15"', 'versionName = "0.4.13"')
gradle.write_text(s, encoding="utf-8")

# 2) 文档版本号
for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.15", "版本：0.4.13")
    f.write_text(s, encoding="utf-8")

# 3) 更新日志：移除 0.4.14/0.4.15，重写 0.4.13 说明
changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
s = re.sub(r"## 0\.4\.15.*?(?=## 0\.4\.13)", "", s, flags=re.S)
s = re.sub(r"## 0\.4\.14.*?(?=## 0\.4\.13)", "", s, flags=re.S)
s = re.sub(
    r"## 0\.4\.13.*?(?=## 0\.4\.12)",
    "## 0.4.13 — 2026-11-17\n\n- 视觉布局回滚到 0.4.13：事件区 6 / 模型区 5，模型横向 86%、纵向 68%\n- 保留 Activity overlay 菜单与 Spine PMA 混合修复\n\n",
    s,
    flags=re.S,
)
changelog.write_text(s, encoding="utf-8")

for name in ["LEGAL.md", "PRIVACY.md", "HELP.md", "CHANGELOG.md"]:
    (base / name).write_text((base / "android/app/src/main/assets/docs" / name).read_text(encoding="utf-8"), encoding="utf-8")

# 4) 布局：内容 6 / 空白 5
p = base / "android/app/src/main/res/layout-land/activity_main.xml"
x = p.read_text(encoding="utf-8")
x = x.replace('android:layout_weight="5"', 'android:layout_weight="6"', 1)
x = x.replace('android:layout_weight="6" />', 'android:layout_weight="5" />', 1)
x = x.replace("v0.4.15", "v0.4.13")
p.write_text(x, encoding="utf-8")

for f in [
    base / "android/app/src/main/res/layout/activity_main.xml",
    base / "android/app/src/main/res/layout/popup_menu.xml",
]:
    s = f.read_text(encoding="utf-8").replace("v0.4.15", "v0.4.13")
    f.write_text(s, encoding="utf-8")

# 5) 模型位置回 0.4.13
p = base / "android/app/src/main/java/com/seele/agest/MainActivity.kt"
s = p.read_text(encoding="utf-8")
s = s.replace(
    "bundle.fitToBody(VIEW_W * 0.72f, 36f, VIEW_H * 0.76f * skin.fitFactor, VIEW_W * 1.10f)",
    "bundle.fitToBody(VIEW_W * 0.86f, 36f, VIEW_H * 0.68f * skin.fitFactor, VIEW_W * 1.10f)",
)
p.write_text(s, encoding="utf-8")

# 6) README
readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 10.7 MB，`assembleDebug` 成功，2026-11-17 14:30", "约 10.7 MB，`assembleDebug` 成功，2026-11-17 15:12")
s = s.replace("版本：`0.4.15`（versionCode 19）", "版本：`0.4.13`（versionCode 17）")
s = s.replace("versionCode = 19", "versionCode = 17")
s = s.replace('versionName = "0.4.15"', 'versionName = "0.4.13"')
readme.write_text(s, encoding="utf-8")

print("rolled visual layout back to 0.4.13")
