import io
P = r"watch/src/link.cpp"
s = io.open(P, encoding="utf-8").read()
s = s.replace("static const uint8_t rnd_addr[6] = {0xC4, 0x3B, 0x7E, 0x11, 0x5C, 0x8A};",
              "static const uint8_t rnd_addr[6] = {0xC4, 0x3B, 0x7E, 0x11, 0x5C, 0xC7};  // 末字节高两位必须为 11（静态随机地址）")
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("static-random MSB fixed")
