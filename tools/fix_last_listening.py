import io
p = r"watch/src/main.cpp"
s = io.open(p, encoding="utf-8").read()
s = s.replace("if (!g_aod && ui::m.page == ui::PAGE_FACE && !ui::m.listening &&",
              "if (!g_aod && ui::m.page == ui::PAGE_FACE &&")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
