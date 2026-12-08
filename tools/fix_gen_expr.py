import io
p = r"tools/gen_watch_assets.py"
s = io.open(p, encoding="utf-8").read()
old = """        base = Image.open(os.path.join(SPINE_DIR, SPINE_MAP[skin] + ".png")).convert("RGBA")
        imgs = []
        for expr in EXPRS:
            # 表情暂用同一张底图（后续可在底图上叠加脸部件）
            imgs.append(base.copy())"""
new = """        base = Image.open(os.path.join(SPINE_DIR, SPINE_MAP[skin] + ".png")).convert("RGBA")
        expr_dir = os.path.join(os.path.dirname(SPINE_DIR), "spine128_expr")
        imgs = []
        for expr in EXPRS:
            p = os.path.join(expr_dir, "%s_%s.png" % (SPINE_MAP[skin], expr))
            imgs.append(Image.open(p).convert("RGBA") if os.path.exists(p) else base.copy())"""
assert old in s
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("gen reads expression frames")
