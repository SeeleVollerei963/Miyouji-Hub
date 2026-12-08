import io, re
p = r"watch/src/main.cpp"
s = io.open(p, encoding="utf-8").read()

# 1) brightness_sweep 前置声明
if "static void brightness_sweep();" not in s:
    s = s.replace("static void serial_help() {", "static void brightness_sweep();\n\nstatic void serial_help() {")

# 2) ota::cancel / g_bright_reg 修正
s = s.replace("    ota::cancel();", '    Serial.println("[ota] 取消（未实现删除，忽略）");')
s = s.replace("g_bright_reg, (int)g_aod", "g_bright_pct, (int)g_aod")

# 3) 去掉残留的 request_tts 调用
s = re.sub(r"\n\s*net::request_tts\([^;]*\);", "", s)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("fixed")
