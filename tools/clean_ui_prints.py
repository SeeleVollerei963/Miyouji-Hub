import io, re
p = r"watch/src/ui.cpp"
s = io.open(p, encoding="utf-8").read()
for m in ["[ui] build_statusbar","[ui] build_face","[ui] build_resin","[ui] build_events","[ui] build_skins","[ui] build_alarm","[ui] build_overlays","[ui] build done","[ui] refresh_time","[ui] refresh_battery","[ui] refresh_page","[ui] init done"]:
    s = s.replace('  Serial.println("%s");\n' % m, '')
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ui prints removed")
