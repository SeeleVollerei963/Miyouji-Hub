# -*- coding: utf-8 -*-
"""皮肤包上传改成"分块 + ACK"协议，设备侧只收小块，避免 CDC FIFO 溢出丢字节。

固件侧（main.cpp）：
  u <len>   → 分配缓冲，回 READY <len>
  c <n>     → 接着收 n 字节，回 OK <got>/<len>；收满就写 SD 并重载皮肤
"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

start = s.index("// 串口收一个皮肤包（裸字节）→ 写 SD → 重新加载")
end = s.index("void serial_cmd(char *line) {")
new = '''// ---------- 皮肤包分块上传 ----------
static uint8_t *g_up_buf = nullptr;
static uint32_t g_up_len = 0, g_up_got = 0;

void upload_skin_begin(uint32_t len) {
  if (g_up_buf) {
    free(g_up_buf);
    g_up_buf = nullptr;
  }
  g_up_len = g_up_got = 0;
  if (len < 12 || len > 512UL * 1024UL) {
    Serial.printf("[skin] 长度不合法 %u\\n", (unsigned)len);
    return;
  }
  g_up_buf = (uint8_t *)heap_caps_malloc(len, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
  if (!g_up_buf) {
    Serial.println("[skin] PSRAM 不足");
    return;
  }
  g_up_len = len;
  Serial.printf("[skin] READY %u\\n", (unsigned)len);
}

void upload_skin_chunk(uint32_t n) {
  if (!g_up_buf || g_up_got >= g_up_len) {
    Serial.println("[skin] 没有进行中的上传");
    return;
  }
  if (g_up_got + n > g_up_len) n = g_up_len - g_up_got;
  Serial.setTimeout(3000);
  size_t got = Serial.readBytes((char *)(g_up_buf + g_up_got), n);
  Serial.setTimeout(1000);
  g_up_got += (uint32_t)got;
  Serial.printf("[skin] OK %u/%u\\n", (unsigned)g_up_got, (unsigned)g_up_len);

  if (g_up_got >= g_up_len) {
    bool ok = skinpack::save(g_up_buf, g_up_len);
    free(g_up_buf);
    g_up_buf = nullptr;
    if (!ok) {
      Serial.println("[skin] 写 SD 失败");
      return;
    }
    skinpack::load();
    ui::reload_skins();
  }
}

'''
s = s[:start] + new + s[end:]

s = s.replace('''  } else if (!strcmp(cmd, "u") && arg) {
    uint32_t len = (uint32_t)strtoul(arg, nullptr, 0);
    upload_skin_pack(len);''',
'''  } else if (!strcmp(cmd, "u") && arg) {
    upload_skin_begin((uint32_t)strtoul(arg, nullptr, 0));
  } else if (!strcmp(cmd, "c") && arg) {
    upload_skin_chunk((uint32_t)strtoul(arg, nullptr, 0));''')

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("firmware ok")
