import io

p = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
L = io.open(p, encoding="utf-8", errors="replace").read().split("\n")

# 把 fd 的声明提到使用之前（第 537 行用了 fd、538 行才声明）
for i, l in enumerate(L):
    if "const lv_font_fmt_txt_dsc_t *fd = (const lv_font_fmt_txt_dsc_t *)f->dsc;" in l:
        decl = l
        del L[i]
        for j, m in enumerate(L):
            if "const lv_font_t *f = &lv_font_cn16;" in m:
                L.insert(j + 1, decl)
                break
        break

io.open(p, "w", encoding="utf-8").write("\n".join(L))
print("moved fd decl above use")
