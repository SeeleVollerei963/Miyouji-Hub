from pathlib import Path

p = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\res\layout-land\activity_main.xml")
s = p.read_text(encoding="utf-8")
s = s.replace('android:paddingStart="12dp"', 'android:paddingStart="0dp"', 1)
s = s.replace('android:paddingEnd="12dp"', 'android:paddingEnd="0dp"', 1)
s = s.replace('''    <View
        android:layout_width="1dp"
        android:layout_height="match_parent"
        android:background="@color/line" />

''', "")
p.write_text(s, encoding="utf-8")
print("removed divider and side padding")
