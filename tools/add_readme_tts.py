import io
p = r"watch/README.md"
s = io.open(p, encoding="utf-8").read()
if "## 12. TTS 语音播报" not in s:
    s += """
## 12. TTS 语音播报（v2.6）

手表把文字交给桥，桥合成 16k/16bit 单声道 WAV 回传，手表用 ES8311 + NS4150B 播放。

- 桥接口：`GET /tts?text=<urlencoded>&token=...` → `audio/wav`
  - 实现在 `seele-agest/p0/bridge/server.py` 的 `sapi_tts()`，用 Windows SAPI（`Microsoft Huihui Desktop`）+ `audioop` 转 16k 单声道，**离线可用**，不依赖 GPT-SoVITS。
  - 桥跑在 8088（`pythonw.exe p0/bridge/server.py`），这是防火墙已放行的端口；**8090 从手表侧连不通**（`HTTP -1`），别再另起端口。
- 手表命令：
  - `tts <文本>`：直接播一段
  - `say <文本>`：走控制台对话，回答会自动调 TTS 播出来（`console_say()` 里 `net::request_tts(reply)`）
- 日志：`[tts] GET … / 收到 N/N 字节 / 开始播放 / 播放结束`；实测 5 万字节约 3 秒、14 万字节约 6 秒。

> ⚠️ 两个坑：① 中文必须先百分号编码再拼进 URL，否则 `http.begin()` 直接失败；② WiFi 断线重连后 IP 会变（如 `192.168.137.42`），TTS 请求要等 `[wifi] up` 之后再发。
"""
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("README TTS section added")
