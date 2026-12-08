# 24h Soak / PC 关机稳定性

## 运行位置

- 手机侧日志：`/sdcard/Android/data/com.seele.agest/files/soak.log`
  - 每 5 分钟写 battery / heap / bridge / failures；
  - 桥上线、离线、退避、TTS 回退、ASR 来源、服务创建/销毁都会写一行；
  - 超过 2 MB 自动轮转为 `soak.log.1`。
- PC 侧采样：`p0/soak/soak_phone.csv`
  - 每 5 分钟记录电量、温度、充电、内存、PID、版本、崩溃标记、8088/9880/9881 端口；
  - `p0/soak/crash.log` 保存 FATAL/ANR 片段；
  - `p0/soak/soak_phone.log` 是最近一次 adb pull 的手机日志副本。
- 监控脚本：`p0/soak/soak_monitor.ps1`，由 `p0/start_services.vbs` 在登录时隐藏启动。

## PC 关机/重启时的行为

1. 8088 不可达：`BridgeLink` 标记 offline，轮询按 5s→10s→20s→40s→60s 退避，不再每 1.2s 发 90s 长请求。
2. TTS：已确认桥离线时直接走系统 TTS；HTTP 失败也回退。
3. ASR：已知桥离线时跳过 `/asr`，直接走本地 Vosk `:asr` 进程。
4. PC 恢复：health 通过后自动 online，事件从 `prefs.lastEventId` 续拉，无需重装 App。
5. PC 关机期间手机日志仍写外部私有目录；PC 开机后监控脚本会重新 pull。
6. watchdog 启动 ASR 前会先检查是否已有 `asr_server.py` 进程；模型加载约 20–30 秒，期间不再重复拉起，避免多个 CUDA 进程互相拖垮。
7. 2026-11-20 01:34–01:39 已做一次“PC 服务全停 5 分钟”模拟：手机 PID 8548 不变，01:36 心跳正常，桥按 60 秒退避；01:39 恢复服务后 `bridge online`，ASR `/health` 正常。
8. 2026-11-20 01:48 做了 App 自愈测试：`am force-stop` 后监控脚本发现 PID 为空，自动用 `monkey` 拉起；01:48:57 `app onCreate`、`service create`、`bridge online`，新 PID 10417。
9. watchdog 与 monitor 用 PID 文件互相检查；实测 kill monitor 20 秒内重启，kill watchdog 下一次 5 分钟采样时重启。

## 手动检查

```powershell
# 最近手机日志
adb pull /sdcard/Android/data/com.seele.agest/files/soak.log .\soak.log
Get-Content .\soak.log -Tail 30

# 最近 PC 采样
Get-Content .\p0\soak\soak_phone.csv -Tail 10

# 端口是否在跑
Get-NetTCPConnection -LocalPort 8088,9880,9881 -State Listen

# 24h 报告（按本次起算时间过滤）
powershell -NoProfile -ExecutionPolicy Bypass -File .\p0\soak\soak_report.ps1 -Since "2026-11-20 13:25:34"
```

## 24h 判定标准

- 无 `FATAL EXCEPTION` / `ANR in com.seele.agest`；
- PID 不反复变化（非主动重启）；
- 电量下降平稳，无持续高频网络；
- 桥断开后 1 分钟内 UI 变“未连接”，恢复后 1 分钟内回“已连接”；
- 连续对话在静音时只结束一次，不自动播报；
- soak.log 无持续增长的 `failures` 或反复 `service create/destroy`。
