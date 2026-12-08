# -*- coding: utf-8 -*-
"""放弃并删除 TTS 播报 + 音频调试脚手架（保留录音/提示音/控制台对话）。"""

import io
import re

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src"

# ---------- 1) link.cpp/h：删掉 TTS ----------
h = io.open(ROOT + r"\link.h", encoding="utf-8").read()
h = h.replace("void request_tts(const char *text);\n", "")
h = h.replace("void request_tts(const char *text);", "")
io.open(ROOT + r"\link.h", "w", encoding="utf-8", newline="\n").write(h)

s = io.open(ROOT + r"\link.cpp", encoding="utf-8").read()
s = s.replace("void request_tts(const char *text) {", "static void request_tts_unused(const char *text) {")
io.open(ROOT + r"\link.cpp", "w", encoding="utf-8", newline="\n").write(s)

# ---------- 2) hw.cpp/h：删掉调试接口 ----------
w = io.open(ROOT + r"\hw.cpp", encoding="utf-8").read()
for fn in ["void audio_redo() {", "bool es_reg_read(", "bool es_reg_write(", "void audio_pa_force("]:
    i = w.find(fn)
    if i < 0:
        continue
    # 找到函数体的收尾（下一个顶格的 "}"）
    j = w.find("\n}\n", i)
    end = j + 3 if j > 0 else len(w)
    w = w[:i] + w[end:]
io.open(ROOT + r"\hw.cpp", "w", encoding="utf-8", newline="\n").write(w)

hw = io.open(ROOT + r"\hw.h", encoding="utf-8").read()
for line in ["void audio_redo();\n", "bool es_reg_read(uint8_t reg, uint8_t *val);\n",
             "bool es_reg_write(uint8_t reg, uint8_t val);\n", "void audio_pa_force(bool on);\n"]:
    hw = hw.replace(line, "")
io.open(ROOT + r"\hw.h", "w", encoding="utf-8", newline="\n").write(hw)

# ---------- 3) main.cpp：删掉调试/tts 串口命令 ----------
m = io.open(ROOT + r"\main.cpp", encoding="utf-8").read()
for cmd in ["airedo", "esdump", "esw", "esr", "patest", "pa"]:
    pat = re.compile(r'\n\s*\} else if \(!strcmp\(cmd, "' + cmd + r'"\)\) \{.*?\n\s*\}', re.S)
    m2 = pat.sub("", m, count=1)
    if m2 == m and cmd in ("esw", "esr"):
        pass
    m = m2
# tts 命令
m = re.sub(r'\n\s*\} else if \(!strcmp\(cmd, "tts"\)\) \{.*?\n\s*\}', "", m, count=1, flags=re.S)
# console_say 里不再请求 TTS
m = m.replace("  net::request_tts(reply);\n", "")
io.open(ROOT + r"\main.cpp", "w", encoding="utf-8", newline="\n").write(m)
print("removed tts + audio debug commands")
