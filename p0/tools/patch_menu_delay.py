# -*- coding: utf-8 -*-
from pathlib import Path
p=Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\java\com\seele\agest\MainActivity.kt")
s=p.read_text(encoding="utf-8")
for name in ["showSceneDialog", "showFocusDialog", "showLocalMemoryDialog"]:
    old=f"dismissMenuThen {{ {name}() }}"
    new=f"dismissMenuThen {{ uiHandler.postDelayed({{ {name}() }}, 120L) }}"
    s=s.replace(old,new)
p.write_text(s,encoding="utf-8")
print("menu dialog click-through guard added")
