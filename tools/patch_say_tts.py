import io
P = r"watch/src/main.cpp"
s = io.open(P, encoding="utf-8").read()
anchor = '  ui::set_expr(ui::EXPR_HAPPY);'
assert anchor in s
if 'net::request_tts(reply)' not in s:
    s = s.replace(anchor, anchor + '\n  net::request_tts(reply);   // 控制台回答也走 TTS 播出来', 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("console_say -> tts")
