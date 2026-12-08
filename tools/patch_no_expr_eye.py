# -*- coding: utf-8 -*-
"""1) 去掉表情帧（所有表情共用底图）；2) 源码级眼睛提亮一档。"""
import io

# --- 1) gen：不再读 spine128_expr ---
g = r"tools/gen_watch_assets.py"
s = io.open(g, encoding="utf-8").read()
s = s.replace("""        expr_dir = os.path.join(os.path.dirname(SPINE_DIR), "spine128_expr")
        imgs = []
        for expr in EXPRS:
            p = os.path.join(expr_dir, "%s_%s.png" % (SPINE_MAP[skin], expr))
            imgs.append(Image.open(p).convert("RGBA") if os.path.exists(p) else base.copy())""",
"""        imgs = []
        for expr in EXPRS:
            imgs.append(base.copy())   # 表情已取消：全部使用模型底图""")
io.open(g, "w", encoding="utf-8", newline="\n").write(s)

# --- 2) spine_sprite5：眼白提亮 + 虹膜加饱和 ---
p = r"tools/spine_sprite5.py"
t = io.open(p, encoding="utf-8").read()
old = """    rgb = np.clip(rgb, 0, 255).astype(np.uint8)
    art = Image.fromarray(np.dstack([rgb, a[..., 3].astype(np.uint8)]))"""
new = """    # 眼睛提亮：脸部区域里把接近白色的眼白再提一档，彩色虹膜加一点饱和
    hh, ww = rgb.shape[:2]
    fy0, fy1 = int(hh * 0.20), int(hh * 0.55)
    fx0, fx1 = int(ww * 0.22), int(ww * 0.78)
    face = rgb[fy0:fy1, fx0:fx1]
    if face.size:
        mx = face.max(2).astype(np.float32)
        mn = face.min(2).astype(np.float32)
        sat = np.where(mx > 1, (mx - mn) / np.maximum(mx, 1), 0)
        white = (mx > 200) & (sat < 0.16)
        iris = (sat > 0.30) & (mx < 190)
        face[white] = np.clip(face[white] * 1.08 + 6, 0, 255)
        if iris.any():
            grey = face[iris].mean(1, keepdims=True)
            face[iris] = np.clip(grey + (face[iris] - grey) * 1.30, 0, 255)
        rgb[fy0:fy1, fx0:fx1] = face
    rgb = np.clip(rgb, 0, 255).astype(np.uint8)
    art = Image.fromarray(np.dstack([rgb, a[..., 3].astype(np.uint8)]))"""
assert old in t
t = t.replace(old, new)
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("expression removed + eye lift")
