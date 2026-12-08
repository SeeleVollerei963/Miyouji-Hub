import io
p = r"watch/src/ui.cpp"
s = io.open(p, encoding="utf-8").read()
s = s.replace("""  refresh_time();
  refresh_battery();

  switch (m.page) {
    case PAGE_FACE: refresh_face(); break;
    case PAGE_RESIN: refresh_resin(); break;
    case PAGE_EVENT: refresh_events(); break;
    case PAGE_SKIN: refresh_skins(); break;
    default: break;
  }""",
"""  Serial.println("[ui] refresh_time");
  refresh_time();
  Serial.println("[ui] refresh_battery");
  refresh_battery();

  Serial.println("[ui] refresh_page");
  switch (m.page) {
    case PAGE_FACE: refresh_face(); break;
    case PAGE_RESIN: refresh_resin(); break;
    case PAGE_EVENT: refresh_events(); break;
    case PAGE_SKIN: refresh_skins(); break;
    default: break;
  }
  Serial.println("[ui] init done");""")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("traced refresh")
