from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 5", "versionCode = 6").replace('versionName = "0.4.1"', 'versionName = "0.4.2"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.1", "版本：0.4.2")
    f.write_text(s, encoding="utf-8")

legal = base / "android/app/src/main/assets/docs/LEGAL.md"
s = legal.read_text(encoding="utf-8")
s = s.replace(
    "- 主题配色仅参考 B 站公开的《彼岸双生》《死生之律者》手机主题展示，不复用其主题包素材；App 图标使用本机 Spine「死之律者」头像裁切，仅作本机图标。",
    "- 主题配色仅参考 B 站公开的《彼岸双生》《死生之律者》手机主题展示，不复用其主题包素材；App 图标使用你提供的希儿万圣节头像，仅作本机图标，不随公开版本分发。",
)
legal.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.2" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.2 — 2026-11-17\n\n- App 图标换成用户提供的希儿万圣节头像\n- 图标包重做：自适应 + 圆形 + 48–192 px 传统图标\n\n",
        1,
    )
changelog.write_text(s, encoding="utf-8")

for name in ["LEGAL.md", "PRIVACY.md", "HELP.md", "CHANGELOG.md"]:
    (base / name).write_text((base / "android/app/src/main/assets/docs" / name).read_text(encoding="utf-8"), encoding="utf-8")

theme = base / "theme/README.md"
s = theme.read_text(encoding="utf-8")
s = s.replace(
    "- 主体：`SeeleSpine03`（死之律者）头像\n- 背景：黑红渐变 + 冰蓝/淡紫双环\n",
    "- 主体：你提供的希儿万圣节 Q 版头像\n- 背景：黑蓝渐变 + 冰蓝/橙色柔光\n",
)
s = s.replace(
    "- 预览：`theme/icons/icon_master.png`\n",
    "- 预览：`theme/icons/icon_halloween_master.png`\n",
)
theme.write_text(s, encoding="utf-8")

print("bumped to 0.4.2")
