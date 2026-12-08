import io
P = r"watch/src/main.cpp"
s = io.open(P, encoding="utf-8").read()
anchor = '  } else if (!strcmp(cmd, "i")) {'
add = '''  } else if (!strcmp(cmd, "n")) {
    char ssid[33] = {0}, pwd[65] = {0};
    if (sscanf(line, "%*s %32s %64s", ssid, pwd) == 2) {
      net::connect_wifi(ssid, pwd);
      Serial.printf("[cfg] wifi ssid=%s\\n", ssid);
    } else {
      Serial.println("[cfg] 用法: n <ssid> <pwd>");
    }
  } else if (!strcmp(cmd, "H")) {
    if (arg) { net::set_host(arg); Serial.printf("[cfg] host=%s\\n", arg); }
  } else if (!strcmp(cmd, "K")) {
    if (arg) { net::set_token(arg); Serial.printf("[cfg] token=%s\\n", arg); }
'''
assert anchor in s and 'strcmp(cmd, "H")' not in s
s = s.replace(anchor, add + anchor, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("main.cpp: n/H/K commands added")
