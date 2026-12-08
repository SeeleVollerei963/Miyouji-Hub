# 24h Soak 报告（2026-11-21 17:18）

## 结论

0.5.41/149 的 25.08 小时运行**未通过**当前 PASS 标准：

- span：25.08h（>=23.5h 通过）
- alarms：97（>=90 通过）
- crashes：0（通过）
- **maxGap：32.2 分钟（要求 <=10 分钟，失败）**
- longGapsOver10Min：2
  - 2026-11-21 01:36:02 → 02:08:14（32.2 min）
  - 2026-11-21 02:10:28 → 02:23:14（12.8 min）

`soak.log` 在 01:36–02:08 仍有服务日志/桥离线退避，但没有 5 分钟心跳；判断为华为深度待机把进程冻结，alarm 被 OEM 延后。`setExactAndAllowWhileIdle` 不足以保证 15 分钟心跳。

## 已处理

- 源码 `SoakAlarm.kt` 改为 `AlarmManager.setAlarmClock(AlarmClockInfo(at, pi), pi)`：API 21+ 使用 alarm clock 类型，Doze/厂商待机不会像普通 exact alarm 那样被批量延后；保留 `setExactAndAllowWhileIdle` 兜底。
- 版本 **0.5.46 / 154**（在 0.5.45 的 Elysia 6 动作/语音、KB 231、Toast 修复、TTS 冷却之上加 alarm clock 心跳）。
- APK `android/dist/seele-agest-release-0.5.46.apk`，69,912,152 B，SHA-256 `072B3A7554A5AA8311399A86FF93A877EE27F9F07E3EA37DBFD32E7CD057E89C`。
- F `F:\SeeleAgest\apk-snapshots\seele-agest-0.5.46-072b3a75.apk` + `MANIFEST-0.5.46.json`，DENY W。
- F 快照按“最多 10 个版本”删除最旧 0.5.34。
- 手机已覆盖安装 0.5.46；最后 `app onCreate` **2026-11-21 17:22:18**，PID **7210**；`service create` 17:22:19，`batteryOptIgnored=true`，`bridge online`。
- `dumpsys alarm` 确认下一次 `SOAK_ALARM` 为 17:37:19，类型 RTC_WAKEUP、window=0、带 `showIntent`（alarm clock）。

## 新 24h 基线

- 起算：**2026-11-21 17:22:18**
- 预计完成：**2026-11-22 17:22:18**
- 手机：0.5.46/154，PID 7210
- 报告命令：

```powershell
cd C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest
powershell -NoProfile -ExecutionPolicy Bypass -File p0\soak\soak_report.ps1 -Since "2026-11-21 17:22:18"
```

## 尚未完成

- 新 24h 跑满并 PASS（重点看 maxGap）。
- 真实 PC 关机→开机回归（本次夜间疑似 PC 关机，但缺少关机前证据）。
- 0.5.46 上验证 KB 231、Toast、TTS 冷却、Elysia 动作。
- 补 Piper 模型或切 GPT-SoVITS；手机补 API Key/米游社 Cookie。
