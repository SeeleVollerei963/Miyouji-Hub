# -*- coding: utf-8 -*-
"""SD 种子写入加校验与重试：写完后回读 size，不一致就删掉重写（最多 3 次），
   并把每帧结果打出来，方便判断是卡慢还是写坏。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\bgplay.cpp"
s = io.open(P, encoding="utf-8").read()

start = s.index("// 第一次上卡时，把固件里内嵌的 10 帧写进 SD")
end = s.index("bool load_flash(int idx) {")
new = '''// 第一次上卡时，把固件里内嵌的 10 帧写进 SD，用户之后可以自己往 /bg 里补帧
bool seed_one(int i) {
  char path[40];
  snprintf(path, sizeof(path), "/bg/f_%06d.jpg", i + 1);
  const uint32_t want = BG_FRAME_SIZE[i];
  for (int attempt = 0; attempt < 3; attempt++) {
    File f = SD_MMC.open(path, FILE_WRITE);
    if (!f) return false;
    size_t w = f.write(BG_FRAMES[i], want);
    f.close();
    File v = SD_MMC.open(path, FILE_READ);
    uint32_t got = v ? (uint32_t)v.size() : 0;
    if (v) v.close();
    if (w == want && got == want) return true;
    SD_MMC.remove(path);
    vTaskDelay(pdMS_TO_TICKS(30));
  }
  return false;
}

bool seed_sd() {
  if (!SD_MMC.exists("/bg")) {
    if (!SD_MMC.mkdir("/bg")) {
      Serial.println("[bg] 建 /bg 目录失败");
      return false;
    }
  }
  int written = 0;
  for (int i = 0; i < BG_FRAME_COUNT; i++) {
    if (!seed_one(i)) {
      Serial.printf("[bg] 种子写入第 %d 帧失败，停止\\n", i + 1);
      break;
    }
    written++;
  }
  Serial.printf("[bg] 已把 %d/%d 帧种子写入 SD /bg/\\n", written, BG_FRAME_COUNT);
  return written > 0;
}

'''
s = s[:start] + new + s[end:]

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
