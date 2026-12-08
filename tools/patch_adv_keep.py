import io
P = r"watch/src/main.cpp"
s = io.open(P, encoding="utf-8").read()
old = "  net::adv_stop();  // 射频断电前先停广播，醒来再开"
new = "  // 广播常开：手机随时能连上（AOD 也只关 WiFi，不停 BLE）"
assert old in s
s = s.replace(old, new, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("AOD 不再停 BLE 广播")
