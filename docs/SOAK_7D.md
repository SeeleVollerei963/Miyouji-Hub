# 7 天桥在线率长测（B5）— 采样器说明

## 目的
验证「中枢 ↔ 手机」桥在 7×24 挂机下的在线率、内存漂移与断线重连表现，替代人工盯盘。

## 组成
- 采样脚本：`pc-hub/tools/bridge_sampler.ps1`（PowerShell，纯 ASCII，无第三方依赖）
  - 每 60s `GET http://127.0.0.1:8088/health`，追加一行 CSV；
  - 文件按天轮转：`pc-hub/soak/bridge-rate-YYYYMMDD.csv`；
  - 中枢未运行时写 8 个空列，便于统计「离线时长」。
- 列定义（02:22 之后的采样）：
  `ts,clients,rss_mb,cpu_pct,threads,queue,phone,version,miyoushe`
  - `clients`：WS 客户端数（≥1 即在线）
  - `phone`：手机是否 connected（0/1）
  - `version`：手机 app_version
  - `miyoushe`：米游社数据是否已成功拉取过（0/1）
  - 注意：02:08–02:22 的早期行是 5 列（`ts,clients,rss_mb,cpu_pct,threads`），分析时按列数兼容。
- 自启动：`%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\MiyoujiHub-BridgeSampler.lnk`
  （开机登录后以隐藏窗口拉起；`schtasks`/`Register-ScheduledTask` 在本机需要管理员，改用启动目录快捷方式）。
- 手动起停：
  ```powershell
  # 起
  powershell -NoProfile -ExecutionPolicy Bypass -File pc-hub/tools/bridge_sampler.ps1 -IntervalSeconds 60
  # 停
  Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" |
    Where-Object { $_.CommandLine -like '*bridge_sampler*' } | ForEach-Object { Stop-Process -Id $_.ProcessId }
  ```

## 分析口径（7 天满后跑一次）
```powershell
Get-ChildItem pc-hub/soak/bridge-rate-*.csv | ForEach-Object {
  Import-Csv $_.FullName | Where-Object { $_.ts } | Select-Object @{n='f';e={$_.PSChildName}},*
} | Measure-Object clients -Minimum -Maximum -Average
```
需要给出：在线率（clients≥1 占比）、最长连续离线、平均重连时长、RSS 首尾差值、CPU 均值。

## 已知噪声
- 我手动重启中枢 / 装 APK 会造成 6–7 秒级断开，统计时用「连续 ≥3 个空样本才算真实掉线」过滤。
- 米游社 1034 限流期间的 `miyoushe=0` 与桥在线率无关。
