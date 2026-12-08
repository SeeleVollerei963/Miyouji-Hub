import io
P = r"watch/src/hw.cpp"
s = io.open(P, encoding="utf-8").read()

# 1) 音量拉到最大
s = s.replace("es8311_voice_volume_set(es, 70, nullptr);", "es8311_voice_volume_set(es, 100, nullptr);")

# 2) 新增调试用：读/写 ES8311 寄存器 + 强制功放
if "bool es_dbg_write(" not in s:
    anchor = "void audio_pa(bool on) { pa_ctrl(on && audio_inited); }"
    helper = '''bool es_reg_write(uint8_t reg, uint8_t val) {
  if (!es) return false;
  return es8311_write_reg(es, reg, val) == ESP_OK;
}

bool es_reg_read(uint8_t reg, uint8_t *out) {
  if (!es) return false;
  return es8311_read_reg(es, reg, out) == ESP_OK;
}

void audio_pa_force(bool on) {
  pinMode(AUDIO_PA_CTRL, OUTPUT);
  pa_ctrl(on);
  Serial.printf("[audio] PA_CTRL(GPIO%d) = %d\\n", AUDIO_PA_CTRL, on ? 1 : 0);
}

'''
    s = s.replace(anchor, helper + anchor, 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)

H = r"watch/src/hw.h"
h = io.open(H, encoding="utf-8").read()
if "es_reg_write" not in h:
    h = h.replace("void audio_pa(bool on);",
                  "void audio_pa(bool on);\nbool es_reg_write(uint8_t reg, uint8_t val);\nbool es_reg_read(uint8_t reg, uint8_t *out);\nvoid audio_pa_force(bool on);")
io.open(H, "w", encoding="utf-8", newline="\n").write(h)
print("audio debug api added")
