# M4 验收指南（PC 中枢）

## 1. 24h 驻留（内存/CPU）

1. 启动 `D:\MiYouJi\MiyoujiHub.exe`，确认托盘绿点、手机已连接。
2. 保持运行 ≥24h，中途可正常开关机（开机自启已可开）。
3. 采样：浏览器或 PowerShell 访问 `http://127.0.0.1:8088/health`，看 `proc.rss_mb` 与 `proc.cpu`。

```powershell
1..240 | ForEach-Object {
  $h = Invoke-RestMethod http://127.0.0.1:8088/health
  "{0:HH:mm} rss={1}MB cpu={2}% threads={3}" -f (Get-Date), $h.proc.rss_mb, $h.proc.cpu, $h.proc.threads
  Start-Sleep 360
} | Tee-Object -FilePath D:\MiYouJi\soak-24h.log
```

判定：CPU 常驻 ≤0.1%，内存 30–80MB 区间且 24h 内无单向增长（偶发 GC 波动正常）。
若持续增长：优先看日志是否超过 100 行（已硬限制）、Webhook 是否有超大 body（`title/body` 已截断 2000 字符）。

## 2. 核显绑定

程序启动时会自动写 `HKCU\Software\Microsoft\DirectX\UserGpuPreferences` 的 `GpuPreference=1;`（节能/核显）。
设置页也有「核显节能 · 启用」开关可手动切换。

验收：开原神 → 任务管理器 → 性能 → RTX 3050 → 「专用 GPU 内存」曲线不因中枢波动。

## 3. 断网 / 休眠恢复

1. 睡眠 → 唤醒，观察日志是否出现「网络变化：局域网地址 … 广播与配对码已刷新」（20s 轮询）。
2. 手机端：WS `ping_interval=20/ping_timeout=20` 会踢掉死连接；手机 3 次失败后清空端点，用 UDP 重新发现（实测 6s 内重连）。
3. 若唤醒后长时间不重连，检查防火墙规则是否仍存在：`netsh advfirewall firewall show rule name=MiyoujiHub-Webhook`。
