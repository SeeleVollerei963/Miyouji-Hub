import re
from pathlib import Path
p = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\res\layout-land\activity_main.xml")
s = p.read_text(encoding="utf-8")
s2 = re.sub(r'\s*<TextView\s+android:id="@\+id/tvVersion"[\s\S]*?/>\s*', '\n', s, count=1)
p.write_text(s2, encoding="utf-8")
print("removed", len(s)-len(s2))
