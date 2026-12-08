import re
from pathlib import Path

files = [
    r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\res\layout-land\activity_main.xml",
    r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\res\layout\activity_main.xml",
]
for f in files:
    p = Path(f)
    s = p.read_text(encoding="utf-8")
    s = re.sub(
        r'(android:id="@\+id/tvBrand"[\s\S]*?android:textColor=")@color/rose(")',
        r"\1@color/gold\2",
        s,
        count=1,
    )
    s = re.sub(
        r'(android:id="@\+id/btnSkin"[\s\S]*?android:textColor=")@color/rose(")',
        r"\1@color/gold\2",
        s,
        count=1,
    )
    p.write_text(s, encoding="utf-8")
print("fixed")
