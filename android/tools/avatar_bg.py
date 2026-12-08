from pathlib import Path

for f in [
    r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\res\layout-land\activity_main.xml",
    r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\res\layout\activity_main.xml",
]:
    p = Path(f)
    s = p.read_text(encoding="utf-8")
    # only the avatarHost block has this exact background at its indent
    s = s.replace(
        'android:id="@+id/avatarHost"\n        android:layout_width="0dp"\n        android:layout_height="match_parent"\n        android:layout_weight="5"\n        android:background="@color/bg"',
        'android:id="@+id/avatarHost"\n        android:layout_width="0dp"\n        android:layout_height="match_parent"\n        android:layout_weight="5"\n        android:background="@drawable/bg_avatar_host"',
    )
    s = s.replace(
        'android:id="@+id/avatarHost"\n        android:layout_width="match_parent"\n        android:layout_height="0dp"\n        android:layout_weight="5"\n        android:background="@drawable/bg_app"',
        'android:id="@+id/avatarHost"\n        android:layout_width="match_parent"\n        android:layout_height="0dp"\n        android:layout_weight="5"\n        android:background="@drawable/bg_avatar_host"',
    )
    p.write_text(s, encoding="utf-8")
print("done")
