# v2 协议与中枢灰度 · 发布前检查（2026-12-11）

范围：手机端 1.12.x ↔ 中枢 Miyouji 0.4.50（proto=2），灰度前逐项核对。

## 结论速览

| # | 检查项 | 结论 | 证据 |
|---|---|---|---|
| 1 | hello 携带 proto/min_hub/version_code | ✅ | `pc-hub/app/wsserver.py:183-188` → `"proto": 2`, `"version_code": 201`, `"min_hub": MIN_SUPPORTED` |
| 2 | 手机端解析 hello 字段 | ✅ | `AssistantService.kt:436-441` 读取 `proto / min_hub / min_hub_code / version_code`，日志 `hello hub=… proto=… ver=…` |
| 3 | **proto<2 的降级分支** | ❌ 缺口 | 手机端只存值、无按 proto 分支的行为差异；v2 实际等价于「字段存在」 |
| 4 | 加密协商（aes-gcm） | ⚠️ 取决于令牌 | 中枢仅在配置令牌时加密；`AssistantService.kt:360/676` 按 `HubCrypto.isEncrypted` 判断，明文链路可用 |
| 5 | 天气两端一致 | ✅ | 中枢 `push_weather` + 手机 `weather` 分支；实测 HUD「多云 5°C」与中枢日志「天水市 多云 5℃」逐字一致 |
| 6 | 更新双阈值（minVersion/latestVersion） | ⚠️ 半实现 | `version.json` 有 `minVersion/latestVersion`；手机端仅跳 GitHub `releases/latest`（`AssistantService.kt:484`），**未按 minVersion 强制升级** |
| 7 | `version.json` 自洽 | ❌ 已过期 | 文件内 `version=0.4.42/193`，而 `version.py=0.4.50/201`、`latestVersion=0.4.50/latestVersionCode=201` → 每次发版必须同步 `version/latestVersion` |
| 8 | 灰度名单 | ❌ 空 | `gradation: []`；当前等于全量 |
| 9 | 回滚预案 | ✅ 有机制 | 配置回滚：把 `latestVersion` 指回上一稳定版，不改客户端版本号 |
| 10 | 24h 挂测 | 🟡 进行中 | `pc-hub/soak/sampler.py` 每分钟采样 `/health`，输出 `soak/live-*.csv` + 在线率 |

## 灰度前必须处理

1. **补 proto 分支**：`proto < 2` 时禁用 v2 才有的字段（目前无差异，可先记录为“惰性兼容”）。
2. **客户端 minVersion 拦截**：`AssistantService` 拿到 `version.json`/hello 的 `min_hub_code` 后，低于阈值应弹「必须升级中枢」而不是仅记录。
3. **version.json 同步**：发版脚本里加一步 `version → latestVersion/latestVersionCode`，并写 `updatedAt`。
4. **灰度名单**：至少给 `channel: beta` 的内测机（Q3 / Nova 3e）填 `gradation`，再切 `stable`。

## 已验证可发布项

- WS 握手、心跳、断线重连（`BridgeLink` / `note`）
- 加密链路（配置令牌时 aes-gcm，明文时自动回落）
- 天气下发（本次新增，两端数字零差异）
- 事件队列与低电量降级（`queue`/`pass_list`）

## 建议发布顺序

`0.4.50 + 1.12.52` 先内测两台 → 观察 24h soak 在线率 ≥ 99% → 填 `gradation` 灰度 20% → `channel: stable` 全量；任何一步异常按 `latestVersion` 回滚。