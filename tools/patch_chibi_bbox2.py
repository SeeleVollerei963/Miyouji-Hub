import io
P = r"watch/src/ui.cpp"
c = io.open(P, encoding="utf-8").read()
import re
c = re.sub(r"#define CHIBI_CX0 \d+", "#define CHIBI_CX0 6", c)
c = re.sub(r"#define CHIBI_CX1 \d+", "#define CHIBI_CX1 121", c)
c = re.sub(r"#define CHIBI_CY0 \d+", "#define CHIBI_CY0 8", c)
c = re.sub(r"#define CHIBI_CY1 \d+", "#define CHIBI_CY1 159", c)
c = c.replace("g_face_frame = box(p, 186, 120, 212, 266, 0x000000, LV_OPA_TRANSP, 0, 0);",
              "g_face_frame = box(p, 182, 118, 216, 272, 0x000000, LV_OPA_TRANSP, 0, 0);")
c = c.replace("chibi_alloc(g_face_chibi, 212, 266);", "chibi_alloc(g_face_chibi, 216, 272);")
io.open(P, "w", encoding="utf-8", newline="\n").write(c)
print("crop margins, frame 182..398")
