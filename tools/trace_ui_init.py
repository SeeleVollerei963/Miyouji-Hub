import io
p = r"watch/src/ui.cpp"
s = io.open(p, encoding="utf-8").read()
s = s.replace("""  build_statusbar();
  build_face();
  build_resin();
  build_events();
  build_skins();
  build_alarm();
  build_overlays();""",
"""  Serial.println("[ui] build_statusbar");
  build_statusbar();
  Serial.println("[ui] build_face");
  build_face();
  Serial.println("[ui] build_resin");
  build_resin();
  Serial.println("[ui] build_events");
  build_events();
  Serial.println("[ui] build_skins");
  build_skins();
  Serial.println("[ui] build_alarm");
  build_alarm();
  Serial.println("[ui] build_overlays");
  build_overlays();
  Serial.println("[ui] build done");""")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ui init traced")
