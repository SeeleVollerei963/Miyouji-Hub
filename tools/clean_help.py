import io, re
p = r"watch/src/main.cpp"
s = io.open(p, encoding="utf-8").read()

# 1) 删掉录音自测函数
i = s.find("static void audio_selftest() {")
if i > 0:
    j = s.find("\n}\n", i)
    s = s[:i] + s[j + 3:]
s = s.replace('  } else if (!strcmp(cmd, "r")) {\n    audio_selftest();\n', "")
s = re.sub(r"\n\s*\} else if \(!strcmp\(cmd, \"r\"\)\) \{\s*\n\s*audio_selftest\(\);", "", s)

# 2) 重写帮助
i = s.find("static void serial_help() {")
j = s.find("\n}\n", i) + 3
help_txt = '''static void serial_help() {
  Serial.println("命令：");
  Serial.println("  ?            帮助");
  Serial.println("  h            回表盘并关闭浮层");
  Serial.println("  p <0-5>      跳页：0表盘 1树脂 2事件 3语音 4皮肤 5闹钟");
  Serial.println("  so           打开/关闭设置页");
  Serial.println("  a            亮屏 / 熄屏(AOD) 切换");
  Serial.println("  s            重新显示开机自检页");
  Serial.println("  b <0-100>    设亮度百分比");
  Serial.println("  w            亮度扫描 0%→100%");
  Serial.println("  d            开关触摸调试");
  Serial.println("  ex <0-6>     锁定表情（-1 取消）");
  Serial.println("  k <0-9>      切皮肤");
  Serial.println("  tap <x> <y>  模拟点按");
  Serial.println("  tr           触摸硬复位");
  Serial.println("  ev <文本>    推一条事件");
  Serial.println("  al <h:m|0>   设置/关闭闹钟");
  Serial.println("  say <文本>   控制台对话（只走界面）");
  Serial.println("  ps           省电模式开关");
  Serial.println("  sl <0|1>     light sleep 开关");
  Serial.println("  hz <秒>      灭屏 N 秒后自动亮");
  Serial.println("  v <fps>      动态背景帧率");
  Serial.println("  i            打印状态");
  Serial.println("  g / G        ASCII / 原始帧缓冲");
  Serial.println("  pr [n] pc pm <秒>  功耗日志");
  Serial.println("  o <url> [md5] / oy   两段式 OTA");
  Serial.println("  n <ssid> <pwd> / H <host:port> / K <token>  配网");
  Serial.println("  u <len> / c <n> / P   上传/重载皮肤包");
}
'''
s = s[:i] + help_txt + s[j:]
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("help rewritten, audio_selftest removed")
