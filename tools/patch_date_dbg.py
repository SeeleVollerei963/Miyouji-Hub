import io
P = r"watch/src/link.cpp"
s = io.open(P, encoding="utf-8").read()
s = s.replace('  if (dateHdr.length() > 20) {',
              '  if (dateHdr.length() > 0) Serial.printf("[rtc] Date=\\"%s\\"\\n", dateHdr.c_str());\n  if (dateHdr.length() > 20) {', 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("date debug added")
