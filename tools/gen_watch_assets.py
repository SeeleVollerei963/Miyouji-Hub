"""生成手表端固件资产：
  1. src/zh_font_cn16.c  —— 16px 1bpp 点阵中文字体（LVGL fmt_txt 格式）
  2. src/skins_data.h    —— 四皮肤 × 六表情 Q 版小人（48x60, 4bpp 索引）+ 调色板

字模来源：C:\\Windows\\Fonts\\msyh.ttc（只在本机生成，产物是像素位图）。
用法：python tools/gen_watch_assets.py
"""
import os
import re
import sys
from collections import Counter

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WATCH = os.path.join(ROOT, "watch")
sys.path.insert(0, HERE)

FONT_CN = r"C:\Windows\Fonts\msyh.ttc"

# ---------------------------------------------------------------- 中文字体 --


def gb2312_hanzi():
    out = []
    for h in range(0xB0, 0xF8):
        for l in range(0xA1, 0xFF):
            try:
                ch = bytes([h, l]).decode('gb2312')
            except UnicodeDecodeError:
                continue
            if len(ch) == 1:
                out.append(ch)
    return out

def collect_charset():
    # 扫描 src 下全部源码：界面文案写在 ui_strings.h，但 ui.cpp 里还有不少内联字面量，
    # 只扫一个文件会漏字（日期"月/周/四"、倒计时"分/前"就是这么丢的）。
    text = ""
    src_dir = os.path.join(WATCH, "src")
    # 只取 C 字符串字面量里的文字：注释里的历史乱码字符不进来，字形数才不会被污染
    import re as _re
    for name in sorted(os.listdir(src_dir)):
        if name.endswith((".h", ".cpp", ".c")):
            with open(os.path.join(src_dir, name), encoding="utf-8", errors="replace") as f:
                body = f.read()
            for lit in _re.findall(r'"((?:[^"\\]|\\.)*)"', body):
                text += lit
    chars = set(ch for ch in text if "\u4e00" <= ch <= "\u9fff")
    # 常用符号也一并做进来（都是全角/中文标点）
    for ch in "·、。，！？：；「」（）—…％":
        chars.add(ch)
    return sorted(chars | set(gb2312_hanzi()))


def glyph_bitmap(ch):
    """16x16 1bpp：用 64px 渲染再缩小，二值化后更接近点阵风。"""
    big = Image.new("L", (64, 64), 0)
    d = ImageDraw.Draw(big)
    font = ImageFont.truetype(FONT_CN, 64)
    d.text((32, 30), ch, font=font, fill=255, anchor="mm")
    small = big.resize((16, 16), Image.LANCZOS)
    px = small.load()
    rows = []
    for y in range(16):
        row = 0
        for x in range(16):
            if px[x, y] >= 96:
                row |= 1 << (15 - x)
        rows.append(row)
    return rows


def gen_font(charset, out_path):
    glyphs = [(ch, glyph_bitmap(ch)) for ch in charset]
    lines = []
    a = lines.append
    a("// 自动生成：python tools/gen_watch_assets.py —— 勿手改")
    a("// 16px 1bpp 中文点阵，LVGL fmt_txt 格式，box 固定 16x16（字节对齐，无行内填充歧义）")
    a("#include \"lvgl.h\"")
    a("")
    a("static LV_ATTRIBUTE_LARGE_CONST const uint8_t cn16_bitmap[] = {")
    for ch, rows in glyphs:
        a(f"    /* U+{ord(ch):04X} {ch} */")
        for r in rows:
            a(f"    0x{(r >> 8) & 0xFF:02x}, 0x{r & 0xFF:02x},")
    a("};")
    a("")
    a("static const lv_font_fmt_txt_glyph_dsc_t cn16_glyph_dsc[] = {")
    a("    {.bitmap_index = 0, .adv_w = 0, .box_w = 0, .box_h = 0, .ofs_x = 0, .ofs_y = 0},")
    for i, (ch, rows) in enumerate(glyphs):
        a(f"    {{.bitmap_index = {i * 32}, .adv_w = {16 * 16}, .box_w = 16, .box_h = 16, .ofs_x = 0, .ofs_y = 0}}, /* {ch} */")
    a("};")
    a("")
    a("static const uint16_t cn16_unicode_list[] = {")
    row = []
    base = ord(glyphs[0][0])
    for ch, _ in glyphs:
        row.append(f"0x{ord(ch) - base:04x},")
        if len(row) == 10:
            a("    " + " ".join(row))
            row = []
    if row:
        a("    " + " ".join(row))
    a("};")
    a("")
    a("static const lv_font_fmt_txt_cmap_t cn16_cmaps[] = {")
    # 关键：LVGL 的 get_glyph_dsc_id 对 SPARSE 也先做 "rcp >= range_length -> continue"，
    # 所以 range_length 必须是 "码点跨度"（max-base+1），不能是字形个数。
    span = ord(glyphs[-1][0]) - ord(glyphs[0][0]) + 1
    a("    {.range_start = 0x%04x, .range_length = %d, .glyph_id_start = 1,"
      % (ord(glyphs[0][0]), span))
    a("     .unicode_list = cn16_unicode_list, .glyph_id_ofs_list = NULL,")
    a("     .list_length = %d, .type = LV_FONT_FMT_TXT_CMAP_SPARSE_TINY}," % len(glyphs))
    a("};")
    a("")
    a("static const lv_font_fmt_txt_dsc_t cn16_dsc = {")
    a("    .glyph_bitmap = cn16_bitmap,")
    a("    .glyph_dsc = cn16_glyph_dsc,")
    a("    .cmaps = cn16_cmaps,")
    a("    .kern_dsc = NULL,")
    a("    .kern_scale = 0,")
    a("    .cmap_num = 1,")
    a("    .bpp = 1,")
    a("    .kern_classes = 0,")
    a("    .bitmap_format = 0,")
    a("};")
    a("")
    a("const lv_font_t lv_font_cn16 = {")
    a("    .get_glyph_dsc = lv_font_get_glyph_dsc_fmt_txt,")
    a("    .get_glyph_bitmap = lv_font_get_bitmap_fmt_txt,")
    a("    .line_height = 19,")
    a("    .base_line = 2,")
    a("    .subpx = LV_FONT_SUBPX_NONE,")
    a("    .underline_position = -2,")
    a("    .underline_thickness = 1,")
    a("    .dsc = &cn16_dsc,")
    a("    .fallback = &lv_font_montserrat_16,  /* 数字/英文回退到 Montserrat */")
    a("};")
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    return len(glyphs)


# ---------------------------------------------------------------- 像素小人 --
SKINS = ["yusheng", "bishi", "sizhi", "sisheng",
         "ely1", "ely2", "ely3", "ely4", "ely5", "ely6"]
EXPRS = ["idle", "blink", "happy", "think", "sleepy", "listen", "wave"]
CW, CH = 128, 160


def rgb565(c):
    r, g, b = c[:3]
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)


# Spine 模型封面 → 像素小人：每套皮肤对应一张 96x120 PNG
SPINE_MAP = {
    "yusheng": "seele_01",
    "bishi": "seele_02",
    "sizhi": "seele_03",
    "sisheng": "seele_04",
    "ely1": "elysia_01",
    "ely2": "elysia_02",
    "ely3": "elysia_03",
    "ely4": "elysia_04",
    "ely5": "elysia_05",
    "ely6": "elysia_06",
}
SPINE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "pixel", "spine128")


def build_skin_frames():
    """生成 5 套皮肤 × 7 表情的 4bpp 索引帧与调色板（SD 皮肤包与内嵌头文件共用）。"""
    from PIL import Image

    frames = {}
    for skin in SKINS:
        base = Image.open(os.path.join(SPINE_DIR, SPINE_MAP[skin] + ".png")).convert("RGBA")
        imgs = []
        for expr in EXPRS:
            imgs.append(base.copy())   # 表情已取消：全部使用模型底图
        counts = Counter()
        for im in imgs:
            for c, n in Counter(im.getdata()).items():
                if c[3] > 0:
                    counts[c[:3]] += n
        top = [c for c, _ in counts.most_common(15)]
        palette = [(0, 0, 0)] + top  # 索引 0 = 透明
        while len(palette) < 16:
            palette.append((0, 0, 0))
        frames[skin] = []
        for im in imgs:
            idx = bytearray()
            px = im.load()
            half = 0
            for y in range(CH):
                for x in range(CW):
                    r, g, b, a = px[min(x, im.width - 1), min(y, im.height - 1)]
                    if a < 96:
                        v = 0
                    else:
                        v = min(
                            range(1, 16),
                            key=lambda i: (palette[i][0] - r) ** 2
                            + (palette[i][1] - g) ** 2
                            + (palette[i][2] - b) ** 2,
                        )
                    if (x + y * CW) % 2 == 0:
                        half = v << 4
                    else:
                        idx.append(half | v)
            frames[skin].append(bytes(idx))
        frames[skin + "_pal"] = palette

    return frames


def gen_skins(out_path):
    frames = build_skin_frames()
    lines = []
    a = lines.append
    a("// 自动生成：python tools/gen_watch_assets.py —— 勿手改")
    a("// Q 版小人：%dx%d 逻辑像素，4bpp 索引，显示时 2x 放大到 96x120" % (CW, CH))
    a("// 索引 0 = 透明；每个皮肤一份 15 色调色板（RGB565）")
    a("#pragma once")
    a("#include <stdint.h>")
    a("")
    a("#define CHIBI_W %d" % CW)
    a("#define CHIBI_H %d" % CH)
    a("#define SKIN_COUNT %d" % len(SKINS))
    a("#define EXPR_COUNT %d" % len(EXPRS))
    a("")
    a("enum ChibiExpr { EXPR_IDLE = 0, EXPR_BLINK, EXPR_HAPPY, EXPR_THINK, EXPR_SLEEPY, EXPR_LISTEN, EXPR_WAVE };")
    a("")
    for skin in SKINS:
        a(f"static const uint16_t pal_{skin}[16] = {{")
        chunks = ["0x%04X" % rgb565(c) for c in frames[skin + "_pal"]]
        for i in range(0, 16, 8):
            a("    " + ", ".join(chunks[i:i + 8]) + ",")
        a("};")
    a("")
    a("static const uint16_t *const SKIN_PAL[SKIN_COUNT] = {"
      + ", ".join(f"pal_{s}" for s in SKINS) + "};")
    a("")
    a("static const char *const SKIN_NAME[SKIN_COUNT] = {"
      + ", ".join(f"\"{s}\"" for s in SKINS) + "};")
    a("")
    for skin in SKINS:
        a(f"static const uint8_t px_{skin}[EXPR_COUNT][{CW * CH // 2}] = {{")
        for expr, data in zip(EXPRS, frames[skin]):
            a(f"  {{  /* {expr} */")
            for i in range(0, len(data), 24):
                a("    " + ", ".join("0x%02x" % b for b in data[i:i + 24]) + ",")
            a("  },")
        a("};")
        a("")
    a("static const uint8_t *const SKIN_FRAME[SKIN_COUNT][EXPR_COUNT] = {")
    for skin in SKINS:
        a("  { " + ", ".join(f"px_{skin}[{i}]" for i in range(len(EXPRS))) + " },")
    a("};")
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    return sum(len(v) for k, v in frames.items() if not k.endswith("_pal"))


def main():
    charset = collect_charset()
    n = gen_font(charset, os.path.join(WATCH, "src", "zh_font_cn16.c"))
    print(f"font: {n} glyphs -> src/zh_font_cn16.c")
    b = gen_skins(os.path.join(WATCH, "src", "skins_data.h"))
    print(f"skins: {SKIN_STR(b)} -> src/skins_data.h")


def SKIN_STR(b):
    return f"{b} bytes ({b / 1024:.1f} KB)"


if __name__ == "__main__":
    main()
