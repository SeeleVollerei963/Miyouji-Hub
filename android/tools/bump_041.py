from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8")
s = s.replace("versionCode = 4", "versionCode = 5")
s = s.replace('versionName = "0.4.0"', 'versionName = "0.4.1"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/res/layout-land/activity_main.xml",
    base / "android/app/src/main/res/layout/activity_main.xml",
]:
    s = f.read_text(encoding="utf-8")
    s = s.replace('android:text="v0.4.0"', 'android:text="v0.4.1"')
    f.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8")
    s = s.replace("版本：0.4.0", "版本：0.4.1")
    f.write_text(s, encoding="utf-8")

legal = base / "android/app/src/main/assets/docs/LEGAL.md"
s = legal.read_text(encoding="utf-8")
marker = "- Spine 模型"
addition = "- 主题配色仅参考 B 站公开的《彼岸双生》《死生之律者》手机主题展示，不复用其主题包素材；App 图标使用本机 Spine「死之律者」头像裁切，仅作本机图标。\n"
if addition not in s:
    s = s.replace(marker, addition + marker, 1)
legal.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
entry = """# 更新日志

## 0.4.1 — 2026-11-17

- 彼岸双生 × 死生之律者 主题配色
- App 图标换成死之律者头像（自适应 + 传统图标）
- 侧边栏血红分隔线、冰蓝/淡紫强调
- 版本随 BuildConfig 更新

"""
if "## 0.4.1" not in s:
    s = s.replace("# 更新日志\n\n", entry, 1)
changelog.write_text(s, encoding="utf-8")

# root copies
for name in ["LEGAL.md", "PRIVACY.md", "HELP.md", "CHANGELOG.md"]:
    (base / name).write_text((base / "android/app/src/main/assets/docs" / name).read_text(encoding="utf-8"), encoding="utf-8")

print("bumped to 0.4.1")
