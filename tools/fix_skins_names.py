import io
p = r"watch/src/ui.cpp"
s = io.open(p, encoding="utf-8").read()

# 1) 皮肤名表 + toast label 句柄
if "static const char *names_txt" not in s:
    s = s.replace("void build_skins() {",
"""static const char *names_txt[SKIN_COUNT] = {
    T_SKIN_YUSHENG, T_SKIN_BISHI,   T_SKIN_SIZHI,   T_SKIN_SISHENG, T_SKIN_ELY1,
    T_SKIN_ELY2,    T_SKIN_ELY3,    T_SKIN_ELY4,    T_SKIN_ELY5,    T_SKIN_ELY6};

void build_skins() {""", 1)

if "lv_obj_t *g_toast_lbl" not in s:
    s = s.replace("lv_obj_t *g_toast = nullptr;",
                  "lv_obj_t *g_toast = nullptr;\nlv_obj_t *g_toast_lbl = nullptr;", 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("names table + toast label added")
