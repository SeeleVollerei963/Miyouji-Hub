from pathlib import Path

p = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\res\layout\dialog_skin.xml")
s = p.read_text(encoding="utf-8-sig").replace('android:layout_height="120dp"', 'android:layout_height="108dp"')
p.write_text(s, encoding="utf-8")
print("resized")
