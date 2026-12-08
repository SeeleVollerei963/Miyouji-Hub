import pathlib

p = pathlib.Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp")
s = p.read_text(encoding="utf-8", errors="replace")

if "case 'G'" not in s:
    # 找到串口命令链里的 "s" 分支，在其后插入二进制帧缓冲导出
    anchor = '} else if (!strcmp(cmd, "i")) {'
    add = '''} else if (!strcmp(cmd, "G")) {
    Serial.printf("[fbraw] %d %d\\n", LCD_WIDTH, LCD_HEIGHT);
    delay(30);
    Serial.write((const uint8_t *)g_fb, (size_t)LCD_WIDTH * LCD_HEIGHT * 2);
    Serial.flush();
    Serial.println("[fbraw] end");
  '''
    s = s.replace(anchor, add + anchor, 1)
    p.write_text(s, encoding="utf-8")
    print("patched: G command dumps raw framebuffer")
else:
    print("already patched")
