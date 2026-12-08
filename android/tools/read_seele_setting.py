from pathlib import Path
from docx import Document

path = Path(r"C:\Users\y2463\WPS Cloud\WPSDrive\1347749713\WPS云盘\wps\希儿·芙乐艾.docx")
doc = Document(str(path))
lines = []
lines.append(f"exists={path.exists()} size={path.stat().st_size} paragraphs={len(doc.paragraphs)} tables={len(doc.tables)}")
for i, p in enumerate(doc.paragraphs):
    t = p.text.strip()
    if t:
        lines.append(f"P{i} [{p.style.name}] {t}")
for ti, table in enumerate(doc.tables):
    lines.append(f"TABLE {ti} rows={len(table.rows)}")
    for row in table.rows:
        lines.append(" | ".join(c.text.replace("\n", " / ").strip() for c in row.cells))
out = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\tools\seele_setting_extracted.txt")
out.write_text("\n".join(lines), encoding="utf-8")
print("written", out)
