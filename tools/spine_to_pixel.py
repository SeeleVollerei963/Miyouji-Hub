# -*- coding: utf-8 -*-
"""把封面里的 Q 版角色做成"干净"的像素小人：
   1) 原生分辨率裁切 → 面积平均降到 44x56（保留轮廓与配色）
   2) 只保留实心像素（去半透明描边）→ 用角色自己的主色做 8 色调色板
   3) 检测脸部肤色区域，重绘眼睛/嘴/腮红（降采样必然糊掉五官）
"""
import os

import numpy as np
from PIL import Image, ImageFilter

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
OUT = os.path.join(ROOT, "assets", "pixel")
W, H = 48, 60
BG = 105
TOL = 14


def mask_box(img):
    a = np.asarray(img.convert("RGB")).astype(np.int16)
    d = np.abs(a - BG).max(-1)
    m = (d > TOL).astype(np.uint8) * 255
    m = np.asarray(Image.fromarray(m, "L").filter(ImageFilter.MinFilter(5))) > 128
    return m


def components(mask, min_area=1500):
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    out = []
    for y in range(h):
        for x in range(w):
            if not mask[y, x] or seen[y, x]:
                continue
            st = [(y, x)]
            seen[y, x] = True
            x0 = x1 = x
            y0 = y1 = y
            n = 0
            while st:
                cy, cx = st.pop()
                n += 1
                x0, x1, y0, y1 = min(x0, cx), max(x1, cx), min(y0, cy), max(y1, cy)
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            st.append((ny, nx))
            if n >= min_area:
                out.append((x0, y0, x1, y1, n))
    return out


def merge(boxes, gap=10):
    """只在 x 方向明显重叠、且纵向间隙很小时合并（同一个人被拆成头/身/腿时）。"""
    out = []
    for b in sorted(boxes, key=lambda t: (t[1], t[0])):
        hit = -1
        for i, m in enumerate(out):
            ox = min(b[2], m[2]) - max(b[0], m[0])
            narrow = min(b[2] - b[0], m[2] - m[0]) + 1
            if ox < narrow * 0.5:
                continue
            if b[3] < m[1] - gap or b[1] > m[3] + gap:
                continue
            hit = i
            break
        if hit >= 0:
            m = out[hit]
            out[hit] = (min(b[0], m[0]), min(b[1], m[1]), max(b[2], m[2]), max(b[3], m[3]), m[4] + b[4])
        else:
            out.append(b)
    return out


def palette_of(crop, n=8):
    """从角色实体像素里取主色（按出现频次，去掉过暗/过灰的杂色）。"""
    a = np.asarray(crop.convert("RGB")).reshape(-1, 3)
    keep = np.asarray(crop.getchannel("A")).reshape(-1) > 200
    a = a[keep]
    if len(a) == 0:
        return [(40, 36, 60)]
    q = Image.fromarray(a.reshape(-1, 1, 3).astype(np.uint8)).quantize(colors=n, method=Image.MEDIANCUT)
    pal = q.getpalette()[: n * 3]
    counts = np.bincount(np.asarray(q).reshape(-1), minlength=n)
    order = np.argsort(-counts)
    return [(pal[i * 3], pal[i * 3 + 1], pal[i * 3 + 2]) for i in order if counts[i] > 0][:n]


def snap(img, pal):
    """把每个像素贴到最近的调色板色（硬边、无抖动）。"""
    a = np.asarray(img.convert("RGB")).astype(np.int16)
    al = np.asarray(img.getchannel("A"))
    h, w, _ = a.shape
    flat = a.reshape(-1, 3)
    palA = np.array(pal, dtype=np.int16)
    d = ((flat[:, None, :] - palA[None, :, :]) ** 2).sum(-1)
    idx = d.argmin(1)
    out = palA[idx].reshape(h, w, 3).astype(np.uint8)
    res = np.dstack([out, np.where(al > 140, 255, 0).astype(np.uint8)])
    return Image.fromarray(res, "RGBA")


def face_rect(img):
    """肤色（R 高、比 B 高）区域里最大的一块，就是脸。"""
    a = np.asarray(img.convert("RGB")).astype(np.int16)
    al = np.asarray(img.getchannel("A")) > 0
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    skin = al & (r > 200) & (r - b > 40) & (g > 150)
    if skin.sum() < 20:
        return None
    ys, xs = np.nonzero(skin)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def redraw_face(img, dark, blush):
    """在脸上重绘两只眼睛 + 嘴（像素级，2x2 起）。"""
    fr = face_rect(img)
    if not fr:
        return img
    img = img.copy()
    x0, y0, x1, y1 = fr
    cx = (x0 + x1) // 2
    ey = y0 + max(5, (y1 - y0) // 3)
    ex_l = x0 + max(3, (cx - x0) // 3)
    ex_r = x1 - max(3, (cx - x0) // 3)
    px = img.load()
    for ex in (ex_l, ex_r):
        for dx in range(2):
            for dy in range(2):
                if 0 <= ex + dx < W and 0 <= ey + dy < H:
                    px[ex + dx, ey + dy] = dark
        # 眼白高光
        if 0 <= ex + 1 < W and 0 <= ey < H:
            px[ex + 1, ey] = (250, 250, 255, 255)
    my = ey + 4
    for dx in range(-1, 2):
        if 0 <= cx + dx < W and 0 <= my < H:
            px[cx + dx, my] = dark
    if blush:
        for sx in (ex_l - 2, ex_r + 2):
            for dx in range(2):
                for dy in range(2):
                    if 0 <= sx + dx < W and 0 <= ey + 3 + dy < H:
                        px[sx + dx, ey + 3 + dy] = blush
    return img


def build(cover, names, out_dir):
    img = Image.open(cover)
    boxes = merge(components(mask_box(img)))
    boxes = [b for b in boxes if (b[3] - b[1]) > 70 and (b[2] - b[0]) > 40]
    boxes.sort(key=lambda b: (b[1] // 180, b[0]))
    os.makedirs(out_dir, exist_ok=True)
    print(len(boxes), "characters")
    for i, b in enumerate(boxes):
        nm = names[i] if i < len(names) else "x%d" % i
        crop = img.crop((b[0] - 2, b[1] - 2, b[2] + 3, b[3] + 3)).convert("RGBA")
        arr = np.asarray(crop).astype(np.int16)
        d = np.abs(arr[..., :3] - BG).max(-1)
        arr[..., 3] = np.where(d > TOL, 255, 0)
        crop = Image.fromarray(arr.astype(np.uint8), "RGBA")
        pal = palette_of(crop, 8)
        scale = 56 / crop.height
        small = crop.resize((max(1, round(crop.width * scale)), 56), Image.BOX)
        clean = snap(small, pal)
        dark = min(pal, key=lambda c: sum(c)) if pal else (30, 26, 44)
        blush = None
        for c in pal:
            if c[0] > 190 and 120 < c[1] < 190 and 120 < c[2] < 200:
                blush = (c[0], c[1], c[2], 255)
                break
        clean = redraw_face(clean, (dark[0], dark[1], dark[2], 255), blush)
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        canvas.alpha_composite(clean, (max(0, (W - clean.width) // 2), H - clean.height))
        canvas.resize((W * 6, H * 6), Image.NEAREST).save(os.path.join(out_dir, nm + ".png"))
        print("  ", nm, b[:4], "pal", pal[:4])


build(os.path.join(ROOT, "assets", "spine", "seele", "封面.png"),
      ["yusheng", "bishi", "sizhi", "sisheng"], os.path.join(OUT, "seele"))
build(os.path.join(ROOT, "assets", "spine", "elysia", "封面.png"),
      ["ely1", "ely2", "ely3", "ely4", "ely5", "ely6"], os.path.join(OUT, "elysia"))
print("ok")
