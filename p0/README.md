# P0 · 第一步：先把“通知链路”跑通

这一步不追求好看，也不碰游戏自动化。只验证三件事里的第一件：

> **BetterGI 的事件，能不能在 2 秒内出现在 Nova 3e 上？**

跑通之后，再去做三项真机“死亡测试”（TTS/Spine、米游社 30 天、手表功耗）。

## 当前进度

- [x] PC 桥 + 手机测试页可运行
- [x] 模拟事件（dragon.end / task.error）能在手机显示
- [x] 真实 BetterGI `notify.test` 已到达手机页面（2026-11-17 01:45）
- [x] 真实 `domain.start` / `domain.reward` / `task.cancel` 已到达（2026-11-17 02:00）
- [x] `data.screenshot` 兼容 + 10 秒重复事件去重
- [x] 真实 `task.cancel` 带游戏截图（2026-11-17 02:08）
- [x] 空白/全黑截图检测：`screenshot_quality=blank` 时页面跳过
- [ ] 真实 `domain.end` 带正常游戏截图
- [ ] 手机局域网直连（不依赖公网隧道）
- [ ] 原生 Android 壳 + 手表 BLE

### 已知问题

- `domain.start` 的截图常是白屏（加载画面），`domain.reward` 常是黑屏（转场/结算瞬间）。这是 BetterGI 截图时机问题，不是桥的问题；桥已标记 `blank` 并跳过。
- 目前稳定可用的是 `task.cancel` 的真实游戏截图；`domain.end` 还需要跑一次确认。

---

## 本轮已经做好的东西

```text
p0/
├── run_bridge.ps1           # Windows 一键启动
├── bridge/
│   ├── server.py            # 零依赖 Python 桥（Webhook + 事件 API + 截图）
│   ├── mock_send.py         # 命令行模拟一条 BetterGI 事件
│   ├── static/index.html    # 手机浏览器测试页（深色希儿主题）
│   └── data/                # events.jsonl + screenshots/
└── P0记录表.xlsx            # 三项测试的记录表
```

桥的能力：

- 接收 BetterGI Webhook：`POST /bettergi/webhook?token=...`
- 保存截图到 `data/screenshots/`，事件写 `data/events.jsonl`
- 手机浏览器轮询 `/events`，1.2 s 一次
- 自带模拟按钮：一条龙完成 / 任务错误 / 震动
- 默认端口 8088，默认 token `seele-p0`（**请改**）

本机已做过的冒烟测试：

- `/health` 返回 `ok: true`
- `POST /mock` 写入事件 #1/#2
- 截图以 `image/png` 正常返回
- 错误 token 返回 `401`
- 手机页 `GET /` 正常返回

---

## 5 分钟跑通

### 1. 启动桥（PC）

```powershell
cd seele-agest\p0
.\run_bridge.ps1 -Port 8088 -Token "换成你自己的token"
```

如果 PowerShell 禁止执行脚本：

```powershell
powershell -ExecutionPolicy Bypass -File .\run_bridge.ps1 -Port 8088 -Token "换成你自己的token"
```

看到 `listen : http://0.0.0.0:8088` 就成功。

### 2. 找 PC 的局域网 IP

```powershell
ipconfig
```

找 `IPv4 地址`，例如 `192.168.1.23`。手机和 PC 必须同一个 Wi-Fi/路由器。

### 3. 手机浏览器打开

> **手机不能开 `127.0.0.1`**。`127.0.0.1` 指手机自己，不是 PC。必须用 PC 的局域网 IP。

在 Nova 3e 的浏览器输入：

```text
http://192.168.1.23:8088/?token=换成你自己的token
```

> 手机打不开时：Windows Defender 防火墙 → “允许应用通过防火墙” → 勾选 Python（专用网络）；或临时关闭“专用网络”防火墙做联调，测完再开。

点“模拟一条龙完成”。手机上应在 1–2 秒内出现卡片；有截图时会显示缩略图。

### 手机报 CONNECTION_REFUSED / TIMED_OUT 怎么查

按顺序看：

1. **地址是不是 `127.0.0.1`？** 是的话一定打不开——那是手机自己。改成 PC 的 Wi-Fi IPv4，例如 `192.168.1.13`。
2. **手机和 PC 是不是同一个 Wi-Fi？** 关掉手机移动数据、**VPN、代理、私人 DNS**；看手机 Wi-Fi 详情里的 IP 是否也是 `192.168.1.x`。状态栏出现“钥匙”图标通常就是 VPN。
3. **先访问 health**：`http://192.168.1.13:8088/health`  
   能返回 `{"ok":true...}` → 网络和防火墙通了，再开完整地址。  
   还是 refused/timeout → 看第 4、5 条。
4. **Windows 防火墙**：双击 `allow_firewall.ps1`（会弹 UAC），自动添加“仅专用网络、TCP 8088”的入站规则。  
   也可以手动允许 **运行桥的那个 Python** 通过“专用网络”。  
   DSH 环境里的解释器路径通常是：  
   `C:\Users\y2463\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe`  
   测试时可临时关闭“专用网络”防火墙，测完立刻开回来。
5. **路由器 AP 隔离**：有些路由器禁止无线设备互访；关掉“AP 隔离/客户端隔离”，或让手机连 PC 开的热点（这时用 `192.168.137.1`）。

> PC 上可能有两个 IPv4：`192.168.137.1` 是 Windows 热点，`192.168.1.13` 是 Wi-Fi。手机连哪个，就用哪个网段的 IP。

### 4. 接 BetterGI

BetterGI → 设置 → 通知 → Webhook，填：

```text
http://192.168.1.23:8088/bettergi/webhook?token=换成你自己的token
```

建议先只勾选：

- `notify.test`
- `dragon.end`
- `domain.end`
- `task.error`

在 BetterGI 里点“测试通知”，手机应收到 `notify.test`。

### 5. 不打开手机时，用命令行验证

```powershell
python bridge\mock_send.py --token "换成你自己的token" --event dragon.end --message "一条龙完成（命令行）"
```

---

## 语音代理（可选）

如果 PC 上已启动 GPT-SoVITS API（默认 `127.0.0.1:9880`），桥会提供：

```
POST /tts?token=seele-p0-9x7k2m
{"text":"我在。今天想先做哪件事？"}
→ audio/wav
```

参考音频/参考文本在 `bridge/server.py` 顶部，可用 `P0_TTS_URL`、`P0_TTS_REF`、`P0_TTS_PROMPT` 覆盖。  
手机不直连 9880，也不需要在防火墙上再开一个端口。详见 [`../voice/README.md`](../voice/README.md)。

## 语音识别（可选）

PC 上再起一个 faster-whisper sidecar：

最省事：双击 `p0/asr/start_asr.bat`（已配好 GPU + `small`）。手写等价命令：

```powershell
$env:P0_ASR_MODEL='small'
$env:P0_ASR_DEVICE='cuda'      # 没有 N 卡就改成 cpu
$env:P0_ASR_COMPUTE='float16'  # cpu 用 int8
D:\GPT-SoVITS-v2pro-20250604\GPT-SoVITS-v2pro-20250604\runtime\python.exe `
  "C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\p0\asr\asr_server.py" --port 9881
```

启动日志会打印 `ASR model loaded: small device=cuda compute=float16`。GPU 下 4 秒音频约 0.9 秒；CPU int8 约 5 秒（但比 Vosk 准得多）。

手机把 5 秒 16 kHz WAV 以 base64 发给桥：

```
POST /asr?token=seele-p0-9x7k2m
{"wav":"<base64>"}
→ {"ok":true,"text":"今天想先做哪件事，","duration":5}
```

桥再转发给 `127.0.0.1:9881/asr`。`small` 模型比 `base` 中文准很多；CPU 下 5 秒音频约 2–4 秒。

## 三项 P0 真机测试

### 测试 A：Nova 3e 跑 GPT-SoVITS / Spine

目标：确认这台 2018 年的手机能不能撑住“端侧 TTS + 30 fps Spine”。

| 项目 | 通过线 | 不通过怎么办 |
| --- | --- | --- |
| 15 字中文首音 | ≤ 6 s | 只做离线兜底；在线切 PC/云 TTS |
| RTF（合成时长/音频时长） | ≤ 1.5 | 降模型/降采样/切云 |
| Spine 30 fps 稳定性 | 10 min 无明显掉帧 | 20 fps / 减粒子 / 升级手机 |
| 峰值内存 | < 1.6 GB | 单皮肤、分阶段加载 |
| 表面温度 | < 42°C | 降并发/加散热 |

记录到 `P0记录表.xlsx` 的 `TTS-Spine` 页。

### 测试 B：米游社扫码登录 30 天

目标：确认 Cookie 能不能活过一周/一个月。

| 项目 | 通过线 | 不通过怎么办 |
| --- | --- | --- |
| 7 天仍可刷新便笺 | 是 | 缩短缓存、提示重扫 |
| 30 天仍可刷新 | 是 | 米游社只做“提醒去 App 看” |
| 风控/验证码频率 | 可接受 | 降低频率、停自动签到 |

记录到 `P0记录表.xlsx` 的 `米游社` 页。

### 测试 C：手表唤醒 + BLE + 常亮 1 Hz 功耗

目标：确认 500 mAh 能不能撑 24 h。

| 项目 | 通过线 | 不通过怎么办 |
| --- | --- | --- |
| 平均电流（混合） | ≤ 20 mA | 降亮度/降 BLE/加大电池 |
| 常亮 1 Hz + BLE | ≤ 20 mA | 息屏策略更激进 |
| 连续语音 | ≥ 6 h | 手表只做短提示，音频走手机 |

记录到 `P0记录表.xlsx` 的 `手表功耗` 页。

---

## 安全与边界

- 只在内网使用，不要把 8088 端口映射到公网。
- 默认 token 是公开的，正式联调必须改。
- 截图可能包含 UID/账号信息；`data/` 不要提交到公开仓库。
- 这一步不调用任何游戏自动化接口；BetterGI 只作为通知源。

---

## 下一步（P0 通过后）

1. 把手机浏览器测试页替换为原生 Android `AssistantService`（Kiosk + 前台服务）。
2. 把手表 BLE 通知接进同一条事件流。
3. 用真实 GPT-SoVITS ONNX 跑测试 A，决定“端侧优先”还是“云/PC 优先”。
4. 再做 Spine 四皮肤切换与口型。
