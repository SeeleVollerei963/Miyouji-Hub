# v2 协议与中枢灰度 · 发布前检查（2026-12-11）

范围：手机端 1.12.x ↔ 中枢 Miyouji 0.4.50（proto=2），灰度前逐项核对。

## 结论速览

| # | 检查项 | 结论 | 证据 |
|---|---|---|---|
| 1 | hello 携带 proto/min_hub/version_code | ✅ | `pc-hub/app/wsserver.py:183-188` → `"proto": 2`, `"version_code": 201`, `"min_hub": MIN_SUPPORTED` |
| 2 | 手机端解析 hello 字段 | ✅ | `AssistantService.kt:436-441` 读取 `proto / min_hub / min_hub_code / version_code`，日志 `hello hub=… proto=… ver=…` |
| 3 | proto<2 的降级分支 | ✅ 已补 | `Prefs.hubProto` 记录协议号；`WeatherRefresh` 仅 `hubProto>=2` 采信中枢天气；`hubEncrypted` 仅 `proto>=2 && enc=aes* && token!=空` 才启用加密 |
| 4 | 加密协商（aes-gcm） | ⚠️ 取决于令牌 | 中枢仅在配置令牌时加密；`AssistantService.kt:360/676` 按 `HubCrypto.isEncrypted` 判断，明文链路可用 |
| 5 | 天气两端一致 | ✅ | 中枢 `push_weather` + 手机 `weather` 分支；实测 HUD「多云 5°C」与中枢日志「天水市 多云 5℃」逐字一致 |
| 6 | 更新双阈值（minVersion/latestVersion） | ✅ 已实现 | 新增 `UpdateGuard.kt`：读 `appMinVersion/appLatestVersion`（回落 `minVersion/latestVersion`）；低于 min 弹不可取消「需要更新才能继续」，低于 latest 一天一次软提示；`--ez updateForceTest true` 验收弹窗 |
| 7 | `version.json` 自洽 | ✅ 已修 | 同步为 `0.4.51/202`（`version/latestVersion/latestVersionCode/latestCode` 全部一致），并新增 `tools/sync_version_json.py` 发版前自动同步 |
| 8 | 灰度名单 | ✅ 已填 | `gradation: ["ANE-AL00","Q3"]`，`channel: beta`；验证后由 sync 脚本改回 stable |
| 9 | 回滚预案 | ✅ 有机制 | 配置回滚：把 `latestVersion` 指回上一稳定版，不改客户端版本号 |
| 10 | 24h 挂测 | 🟡 进行中 | `pc-hub/soak/sampler.py` 每分钟采样 `/health`，输出 `soak/live-*.csv` + 在线率 |

## 本轮已补齐（2026-12-11 16:35）

1. **proto 分支**：`hubProto` 落地；v1 中枢下天气改回本地拉取、加密强制明文（`hello enc=plain`）。
2. **minVersion 拦截**：`UpdateGuard` 已接入 `onCreate`，强制弹窗文案「当前 X 已低于最低支持版本 Y」；同时 hello 的 `min_hub_code > version_code` 会置 `HubRuntime.hubTooOld`。
3. **version.json 同步**：`pc-hub/tools/sync_version_json.py`（默认读 `app/version.py`），发版前置步骤。
4. **灰度名单**：已填 `ANE-AL00`（Nova 3e）与 `Q3`，`channel=beta`。

仍待人工：真机语音唤醒/ASR/TTS 对喊验证；24h soak 跑满后回填在线率。

## 已验证可发布项

- WS 握手、心跳、断线重连（`BridgeLink` / `note`）
- 加密链路（配置令牌时 aes-gcm，明文时自动回落）
- 天气下发（本次新增，两端数字零差异）
- 事件队列与低电量降级（`queue`/`pass_list`）

## 建议发布顺序

`0.4.50 + 1.12.52` 先内测两台 → 观察 24h soak 在线率 ≥ 99% → 填 `gradation` 灰度 20% → `channel: stable` 全量；任何一步异常按 `latestVersion` 回滚。