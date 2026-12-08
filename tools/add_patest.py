import io
P = r"watch/src/main.cpp"
s = io.open(P, encoding="utf-8").read()
if 'strcmp(cmd, "patest")' not in s:
    anchor = '} else if (!strcmp(cmd, "pa")) {'
    add = '''} else if (!strcmp(cmd, "patest")) {
      for (int round = 0; round < 2; round++) {
        hw::audio_pa_force(true);
        hw::play_tone(1000, 900);
        delay(400);
        hw::audio_pa_force(false);
        hw::play_tone(1000, 900);
        delay(400);
      }
      Serial.println("[patest] 完成：PA=1 / PA=0 各两次");
    '''
    s = s.replace(anchor, add + anchor, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("patest added")
