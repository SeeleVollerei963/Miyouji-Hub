import io
LH, LC, MN = r"watch/src/link.h", r"watch/src/link.cpp", r"watch/src/main.cpp"

lh = io.open(LH, encoding="utf-8").read()
if "request_tts" not in lh:
    lh = lh.replace("void request_voice(bool start);", "void request_voice(bool start);\nvoid request_tts(const char *text);")
io.open(LH, "w", encoding="utf-8", newline="\n").write(lh)

lc = io.open(LC, encoding="utf-8").read()
if "void request_tts(const char *text) {" not in lc:
    impl = """void request_tts(const char *text) {
  if (!text || !*text) return;
  if (!g_tts_req) {
    strncpy(g_tts_text, text, sizeof(g_tts_text) - 1);
    g_tts_text[sizeof(g_tts_text) - 1] = 0;
    g_tts_req = true;
    Serial.printf("[tts] 已排队：%s\\n", g_tts_text);
  }
}

"""
    i = lc.find("void request_voice(bool start) {")
    assert i > 0
    lc = lc[:i] + impl + lc[i:]
io.open(LC, "w", encoding="utf-8", newline="\n").write(lc)

m = io.open(MN, encoding="utf-8").read()
if '!strcmp(cmd, "tts")' not in m:
    anchor = '  } else if (!strcmp(cmd, "tap")) {'
    m = m.replace(anchor, '  } else if (!strcmp(cmd, "tts")) {\n'
                  '    Serial.printf("[cmd] tts: %s\\n", arg ? arg : "");\n'
                  '    net::request_tts(arg ? arg : "希儿在呢");\n' + anchor, 1)
io.open(MN, "w", encoding="utf-8", newline="\n").write(m)
print("serial tts command v2")
