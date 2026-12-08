from pathlib import Path

p = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\res\layout-land\activity_main.xml")
s = p.read_text(encoding="utf-8")
s = s.replace('android:paddingTop="12dp"', 'android:paddingTop="4dp"', 1)
s = s.replace('android:layout_height="48dp"', 'android:layout_height="24dp"', 1)
s = s.replace(
    'android:layout_width="44dp"\n                android:layout_height="44dp"',
    'android:layout_width="24dp"\n                android:layout_height="24dp"',
    1,
)
s = s.replace(
    'android:background="@drawable/bg_menu_button"\n                android:contentDescription="打开菜单"\n                android:elevation="6dp"\n                android:padding="11dp"',
    'android:background="@drawable/bg_nav_item"\n                android:contentDescription="打开菜单"\n                android:elevation="0dp"\n                android:padding="3dp"',
    1,
)
s = s.replace('android:layout_marginStart="58dp"', 'android:layout_marginStart="30dp"', 1)
s = s.replace('android:textSize="24sp"', 'android:textSize="16sp"', 1)
p.write_text(s, encoding="utf-8")
print("nav compact")
