import io
p = r"watch/README.md"
s = io.open(p, encoding="utf-8").read()
old = "- 清单：`SKIN_COUNT=10`"
new = """- 表情部件（`assets/spine/parts/seele/`）：`卖萌_眼睛`、`疑惑_眉毛/嘴巴`、`认真_眉毛`、`微笑_嘴巴`、`眼线`、`瞳孔`、`高光`…爱莉希雅只有 `L/R_闭眼`。
- 表情映射：`blink` 闭眼线、`happy` >< 眼 / ^^ 弧、`think` 疑问眉+小圆嘴、`listen` 认真眉+短横嘴、`sleepy` 闭眼+横嘴（`tools/face_parts3.py`）。
- 清单：`SKIN_COUNT=10`"""
assert old in s
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("README updated")
