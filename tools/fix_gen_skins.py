import io, re, pathlib

# 1) 修 gen_skins：chibi_v2 返回的是 96x120（内部 48x60 再 2x），原来按 48x60 直接取像素
#    → 只取到左上角 1/4，人物被"放大裁剪"。改成隔点采样。
p = pathlib.Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\tools\gen_watch_assets.py")
s = p.read_text(encoding="utf-8")
old = "                    r, g, b, a = px[x, y]"
new = "                    r, g, b, a = px[min(x * 2, im.width - 1), min(y * 2, im.height - 1)]"
if old in s:
    s = s.replace(old, new)
    p.write_text(s, encoding="utf-8")
    print("patched gen_skins sampling")
else:
    print("sampling line not found:", [l for l in s.splitlines() if "px[x, y]" in l][:3])
