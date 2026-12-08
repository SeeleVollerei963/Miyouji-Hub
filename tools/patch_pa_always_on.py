import io
P = r"watch/src/hw.cpp"
s = io.open(P, encoding="utf-8").read()
# 与厂商例程一致：上电就把功放拉高并保持
s = s.replace("""  pinMode(AUDIO_PA_CTRL, OUTPUT);
  pa_ctrl(false);""",
"""  pinMode(AUDIO_PA_CTRL, OUTPUT);
  pa_ctrl(true);   // 与厂商例程一致：上电即开功放并保持
  delay(10);""")
s = s.replace("void audio_pa(bool on) { pa_ctrl(on && audio_inited); }",
              "void audio_pa(bool on) { (void)on; pa_ctrl(audio_inited); }  // 常开，避免每次播放切换")
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("PA always on")
