import io, re
S = r"watch/src/"

# ---------- ui.cpp ----------
p = S + "ui.cpp"
s = io.open(p, encoding="utf-8").read()
s = re.sub(r"[ \t]*if \(m\.listening\)[^\n]*\n", "", s)
s = s.replace("m.listening", "false")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)

# ---------- link.cpp ----------
p = S + "link.cpp"
s = io.open(p, encoding="utf-8").read()
s = s.replace("    ui::m.listening = false;\n", "")
s = re.sub(r"[ \t]*ui::m\.listening = [^;]*;\n", "", s)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)

# ---------- main.cpp ----------
p = S + "main.cpp"
s = io.open(p, encoding="utf-8").read()
for case in ("K_VOICE_REPLY", "K_VOICE_START", "K_VOICE_STOP"):
    s = re.sub(r"      case msg::" + case + r":\n(?:.*\n){1,3}?\s*break;\n", "", s)
# console_say 里写语音页的部分
s = s.replace('  snprintf(ui::m.voice_q, sizeof(ui::m.voice_q), "%s", text);\n', "")
s = s.replace('  snprintf(ui::m.voice_a, sizeof(ui::m.voice_a), "%s", reply);\n', "")
s = s.replace("  ui::set_page(ui::PAGE_VOICE);\n", "")
s = s.replace("!ui::m.listening && ", "")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("remaining refs cleaned")
