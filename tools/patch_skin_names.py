# -*- coding: utf-8 -*-
"""皮肤页改 3 列 4 行（名字最长 6 字，4 列会被截断），并按用户要求重命名。"""
import io

S = r"watch/src/ui_strings.h"
s = io.open(S, encoding="utf-8").read()
rep = {
    '"彼岸双生"': '"死生之律者"',
    '"死之律者"': '"彼岸双生·黑"',
    '"死生之律者"': '"彼岸双生·白"',
    '"初见"': '"粉色妖精"',
    '"誓约"': '"爱愿妖精"',
    '"花冠"': '"爱莉校园风"',
    '"夜曲"': '"战斗装甲"',
    '"轻舞"': '"夏日休闲"',
    '"晨光"': '"爱莉女仆装"',
}
out = []
for line in s.splitlines(True):
    if "#define T_SKIN_" in line:
        for k, v in rep.items():
            if k in line:
                head, _, tail = line.partition(k)
                line = head + v + tail
                break
    out.append(line)
io.open(S, "w", encoding="utf-8", newline="\n").write("".join(out))

P = r"watch/src/ui.cpp"
c = io.open(P, encoding="utf-8").read()
old = """    int cx = MARGIN + (i % 4) * 94;
    int cy = 92 + (i / 4) * 114;
    lv_obj_t *card = box(p, cx, cy, 88, 106, C_CARD, LV_OPA_60, 14, C_CARD_EDGE);"""
new = """    int cx = MARGIN + (i % 3) * 120;
    int cy = 92 + (i / 3) * 104;
    lv_obj_t *card = box(p, cx, cy, 114, 96, C_CARD, LV_OPA_60, 14, C_CARD_EDGE);"""
assert old in c
c = c.replace(old, new)
c = c.replace("""    lv_obj_set_pos(g_skin_chibi[i].img, 16, 4);

    lv_image_set_src""", """    lv_obj_set_pos(g_skin_chibi[i].img, 29, 2);

    lv_image_set_src""")
c = c.replace("""    lv_obj_set_size(g_skin_chibi[i].img, g_skin_chibi[i].w, g_skin_chibi[i].h);
    lv_obj_set_pos(g_skin_chibi[i].img, 16, 4);""",
"""    lv_obj_set_size(g_skin_chibi[i].img, g_skin_chibi[i].w, g_skin_chibi[i].h);
    lv_obj_set_pos(g_skin_chibi[i].img, 29, 2);""")
c = c.replace("""    g_skin_lbl[i] = text(card, names[i], F_SM, C_SUB, 0, 84);
    lv_obj_set_width(g_skin_lbl[i], 88);""",
"""    g_skin_lbl[i] = text(card, names[i], F_SM, C_SUB, 0, 74);
    lv_obj_set_width(g_skin_lbl[i], 114);""")
io.open(P, "w", encoding="utf-8", newline="\n").write(c)
print("names + 3x4 grid")
