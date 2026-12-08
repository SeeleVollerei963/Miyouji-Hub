# -*- coding: utf-8 -*-
"""在 bgplay::begin() 里打印 LittleFS 根目录与 /bg 的内容，用来查"为什么找不到帧"。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\bgplay.cpp"
s = io.open(P, encoding="utf-8").read()

if "没有 /bg 目录" not in s:
    old = "  g_frames = count_frames();"
    new = """  {
    File root = LittleFS.open("/");
    int shown = 0;
    for (File f = root.openNextFile(); f && shown < 8; f = root.openNextFile()) {
      Serial.printf("[bg] /%s %u\\n", f.name(), (unsigned)f.size());
      shown++;
    }
    if (shown == 0) Serial.println("[bg] 根目录是空的");
    if (LittleFS.exists("/bg")) {
      File d = LittleFS.open("/bg");
      int n = 0;
      for (File f = d.openNextFile(); f && n < 5; f = d.openNextFile()) {
        Serial.printf("[bg] /bg/%s %u\\n", f.name(), (unsigned)f.size());
        n++;
      }
    } else {
      Serial.println("[bg] 没有 /bg 目录");
    }
  }
  g_frames = count_frames();"""
    assert old in s
    s = s.replace(old, new, 1)
    io.open(P, "w", encoding="utf-8", newline="\n").write(s)
    print("inserted listing")
else:
    print("already inserted")
