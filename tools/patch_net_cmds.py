# -*- coding: utf-8 -*-
"""加配网串口命令：n <ssid> <pwd> / H <host> / K <token>，并把连接状态打出来。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

anchor = '  } else if (!strcmp(cmd, "o")) {'
assert anchor in s

block = '''  } else if (!strcmp(cmd, "n") && arg) {
    char *pwd = strtok(nullptr, " \\t");
    net::connect_wifi(arg, pwd ? pwd : "");
    Serial.printf("[cmd] 配网 ssid=%s pwd=%s\\n", arg, pwd ? pwd : "(空)");
  } else if (!strcmp(cmd, "H") && arg) {
    net::set_host(arg);
    Serial.printf("[cmd] 桥地址 = %s\\n", arg);
  } else if (!strcmp(cmd, "K") && arg) {
    net::set_token(arg);
    Serial.printf("[cmd] token = %s\\n", arg);
'''
s = s.replace(anchor, block + anchor, 1)

s = s.replace('  Serial.println("  t           弹一个测试悬浮窗");',
              '  Serial.println("  t           弹一个测试悬浮窗");\n'
              '  Serial.println("  n <ssid> <pwd>  配 WiFi（写入 NVS 并立刻连接）");\n'
              '  Serial.println("  H <host:port>   设置 PC 桥地址");\n'
              '  Serial.println("  K <token>      设置桥 token");')

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("main.cpp ok")

# link.cpp / link.h：补 set_host / set_token
H = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\link.h"
h = io.open(H, encoding="utf-8").read()
if "set_host" not in h:
    h = h.replace("// 首次配网：BLE 下发 SSID/密码\nvoid connect_wifi(const char *ssid, const char *pwd);",
                  "// 首次配网：BLE 下发 SSID/密码\nvoid connect_wifi(const char *ssid, const char *pwd);\n\n"
                  "// 桥地址 / token（串口或 BLE 下发）\nvoid set_host(const char *host);\n"
                  "void set_token(const char *token);")
    io.open(H, "w", encoding="utf-8", newline="\n").write(h)
    print("link.h ok")

C = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\link.cpp"
c = io.open(C, encoding="utf-8").read()
if "void set_host(" not in c:
    j = c.find("String token() {")
    k = c.find("\n}", j) + 2
    c = c[:k] + (
        "\nvoid set_host(const char *h) {\n"
        "  if (h && h[0]) g_prefs.putString(\"host\", h);\n"
        "}\n\n"
        "void set_token(const char *t) {\n"
        "  if (t && t[0]) g_prefs.putString(\"token\", t);\n"
        "}\n"
    ) + c[k:]
    io.open(C, "w", encoding="utf-8", newline="\n").write(c)
    print("link.cpp ok")
