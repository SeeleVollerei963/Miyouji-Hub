from pathlib import Path

p = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\res\layout-land\activity_main.xml")
s = p.read_text(encoding="utf-8")
s = s.replace('android:background="@color/line"', 'android:background="@color/line_accent"', 1)
p.write_text(s, encoding="utf-8")
print("ok")
