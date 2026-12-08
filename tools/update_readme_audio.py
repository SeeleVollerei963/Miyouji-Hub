import io
p = r"watch/README.md"
s = io.open(p, encoding="utf-8").read()

# 1) 串口命令表：去掉 tts/r/beep/pa 之类
for bad in ["| `tts`", "| `r`", "| `beep`", "| `pa`", "| `esw`", "| `esr`", "| `patest`", "| `airedo`"]:
    lines = [l for l in s.split("\n") if not l.startswith(bad)]
    s = "\n".join(lines)

# 2) 第 14 节改写为"已放弃"
i = s.find("## 14.")
if i > 0:
    s = s[:i] + """## 14. 语音播报：已放弃（v2.6 回滚）

- 链路本身是通的：`p0/bridge/server.py` 有 `GET /tts?text=`（Windows SAPI，返回 16k 单声道 WAV），手表能下载完整字节并"播放完毕"。
- **但没有声音**：喇叭/功放/ES8311 硬件正常（烧官方 `08_ES8311` 例程能听到音乐），而我们固件里 `i2s.write` 返回满额、ES8311 寄存器与官方例程逐字节一致（`docs/vendor_regs.txt` vs `docs/watch_regs.txt` 80 个寄存器全同）、功放 GPIO46 常开，仍然静音 —— 根因未定位。
- 决定：**放弃并删除手表端 TTS/音频调试脚手架**（`request_tts`、`tts` 命令、`beep/pa/patest/esw/esr/esdump/airedo`、`audio_selftest` 与 `r` 命令）。保留 `hw::play_tone`（界面点击/闹钟/通知用），但同样听不到。
- 桥端 `/tts` 保留未删，将来若换板子或定位到时钟问题可直接复用。
"""
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("README updated")
