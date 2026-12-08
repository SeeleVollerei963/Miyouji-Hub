# -*- coding: utf-8 -*-
"""扫描 SD 时校验 JPEG（SOI/EOI + 大小），坏帧直接删掉；坏帧删完会让 seed_sd 重新写。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\bgplay.cpp"
s = io.open(P, encoding="utf-8").read()

old_start = s.index("int count_sd() {")
old_end = s.index("// 第一次上卡时，把固件里内嵌的 10 帧写进 SD")
new = '''bool valid_jpeg(const char *path) {
  File f = SD_MMC.open(path, FILE_READ);
  if (!f) return false;
  size_t n = f.size();
  if (n < 1024) {
    f.close();
    return false;
  }
  uint8_t head[2] = {0, 0};
  uint8_t tail[2] = {0, 0};
  f.read(head, 2);
  f.seek(n - 2);
  f.read(tail, 2);
  f.close();
  return head[0] == 0xFF && head[1] == 0xD8 && tail[0] == 0xFF && tail[1] == 0xD9;
}

int count_sd() {
  int n = 0;
  int bad = 0;
  for (int i = 1; i <= MAX_FRAMES; i++) {
    char path[40];
    snprintf(path, sizeof(path), "/bg/f_%06d.jpg", i);
    if (!SD_MMC.exists(path)) break;
    if (!valid_jpeg(path)) {
      Serial.printf("[bg] 第 %d 帧损坏，删除重写\\n", i);
      SD_MMC.remove(path);
      bad++;
      break;  // 后面编号大概率也坏了，交给 seed 重写
    }
    n++;
  }
  if (bad) n = 0;  // 触发种子重建
  return n;
}

'''
s = s[:old_start] + new + s[old_end:]
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
