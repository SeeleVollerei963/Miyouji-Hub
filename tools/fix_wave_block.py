import io
p = r"watch/src/ui.cpp"
s = io.open(p, encoding="utf-8").read()
old = """  // 录音波形
    for (int i = 0; i < 11; i++) {
      int h = 6 + (esp_random() % 34);
      lv_obj_set_height(g_wave[i], h);
      lv_obj_set_y(g_wave[i], 190 - h / 2);
    }
  }
"""
assert old in s
s = s.replace(old, "")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wave block removed")
