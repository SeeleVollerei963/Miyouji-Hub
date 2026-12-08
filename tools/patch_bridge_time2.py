import io
P = r"watch/src/link.cpp"
s = io.open(P, encoding="utf-8").read()
s = s.replace("""    if (ui::m.now_year < 2024) {
      hw::rtc_set(tt);""",
"""    hw::Time cur{};
    if (!hw::rtc_get(cur) || cur.year < 2024) {
      hw::rtc_set(tt);""", 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("guard fixed")
