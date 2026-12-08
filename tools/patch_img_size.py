# -*- coding: utf-8 -*-
"""修：lv_image_set_src 会把对象尺寸重置成图片尺寸，导致大缓冲只显示左上角。

每次设完 src 都显式 set_size(w,h)，小人按左上角对齐到人像框。
"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

s = s.replace(
    "  lv_image_set_src(g_face_chibi.img, &g_face_chibi.dsc);\n  lv_obj_center(g_face_chibi.img);",
    "  lv_image_set_src(g_face_chibi.img, &g_face_chibi.dsc);\n"
    "  lv_obj_set_size(g_face_chibi.img, g_face_chibi.w, g_face_chibi.h);\n"
    "  lv_obj_center(g_face_chibi.img);",
)

s = s.replace(
    "    lv_image_set_src(g_skin_chibi[i].img, &g_skin_chibi[i].dsc);\n",
    "    lv_image_set_src(g_skin_chibi[i].img, &g_skin_chibi[i].dsc);\n"
    "    lv_obj_set_size(g_skin_chibi[i].img, g_skin_chibi[i].w, g_skin_chibi[i].h);\n"
    "    lv_obj_set_pos(g_skin_chibi[i].img, 10, 8);\n",
)

# decode 后也补一次尺寸（换皮肤时 src 不变但保险）
s = s.replace(
    "  if (v.img) {\n    lv_obj_invalidate(v.img);\n  }",
    "  if (v.img) {\n    lv_obj_set_size(v.img, v.w, v.h);\n    lv_obj_invalidate(v.img);\n  }",
)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("image size pinned")
