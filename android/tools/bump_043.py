from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
gradle = base / "android/app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8").replace("versionCode = 6", "versionCode = 7").replace('versionName = "0.4.2"', 'versionName = "0.4.3"')
gradle.write_text(s, encoding="utf-8")

for f in [
    base / "android/app/src/main/assets/docs/LEGAL.md",
    base / "android/app/src/main/assets/docs/PRIVACY.md",
    base / "android/app/src/main/assets/docs/HELP.md",
]:
    s = f.read_text(encoding="utf-8").replace("版本：0.4.2", "版本：0.4.3")
    f.write_text(s, encoding="utf-8")

changelog = base / "android/app/src/main/assets/docs/CHANGELOG.md"
s = changelog.read_text(encoding="utf-8")
if "## 0.4.3" not in s:
    s = s.replace(
        "# 更新日志\n\n",
        "# 更新日志\n\n## 0.4.3 — 2026-11-17\n\n- 修复四套 Spine 模型显示大小不一致：按空闲姿态的头骨—脚骨自动缩放\n- 为四皮肤加轻量视觉校准，保持同一屏内身高一致\n\n",
        1,
    )
changelog.write_text(s, encoding="utf-8")

for name in ["LEGAL.md", "PRIVACY.md", "HELP.md", "CHANGELOG.md"]:
    (base / name).write_text((base / "android/app/src/main/assets/docs" / name).read_text(encoding="utf-8"), encoding="utf-8")

for p in [
    base / "android/app/src/main/res/layout-land/activity_main.xml",
    base / "android/app/src/main/res/layout/activity_main.xml",
]:
    s = p.read_text(encoding="utf-8").replace('android:text="v0.4.2"', 'android:text="v0.4.3"')
    p.write_text(s, encoding="utf-8")

readme = base / "android/README.md"
s = readme.read_text(encoding="utf-8")
s = s.replace("约 10.1 MB，`assembleDebug` 成功，2026-11-17 11:51", "约 10.1 MB，`assembleDebug` 成功，2026-11-17 12:03")
s = s.replace("版本：`0.4.2`（versionCode 6）", "版本：`0.4.3`（versionCode 7）")
s = s.replace("versionCode = 6", "versionCode = 7")
s = s.replace('versionName = "0.4.2"', 'versionName = "0.4.3"')
readme.write_text(s, encoding="utf-8")

print("bumped to 0.4.3")
