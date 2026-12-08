# 跨会话交接 · PC 中枢 ⇄ 手机端（session-7f120b96）

> 更新时间：2026-12-08 16:30 · PC 侧最新 4.17 · 手机侧最新 1.09(port287+voice)

## 一、PC 中枢现状（本会话）

- 版本 4.17，安装包 `D:\MiYouJi\MiyoujiHub.Install.4.17.exe`（sha256 `8A846F59…9462F6`），归档 `F:\SeeleAgest\apk-snapshots\pc-hub\`（留最近 4 个）。
- 协议 v2：`hello {proto:2, enc:"aes-gcm", version, min_hub:"3.11"}`；帧级 `ENC1:` + base64(nonce+AES-256-GCM)，密钥 SHA-256("miyouji-hub:"+token)（`app/crypto.py` ↔ 手机 `HubCrypto.kt`）。
- 手机消息：`event{...}`（bettergi/米游社/树脂）、`status`（心跳，含 battery/wifi/bgi/resin/app_version）、`hello`、`pong`。
- 中枢下行：`unlock_phone`、`status_query`（每 20s 一次，取手机实时状态）、`event`。
- HTTP：`POST /bettergi`（BetterGI webhook）、`GET /health`、`GET /pair`、`POST /phone/unlock`、`POST /phone/status_query`（本机调试用，unlock 需 `X-Hub-Token`）。
- 安全：config.json 里 `token` 经 DPAPI 落盘为 `token_enc`；WS 支持 `ws_encrypt`（默认开）；UDP 广播仍含 token（配对需要），设置页「刷新令牌」可轮换。
- 队列：手机离线时事件入队（默认 10 条），重连 `hello` 后补发，并回一条 `status`。
- 自启：HKCU Run 带 `--autostart`，启动即托盘、不入主窗（`--silent` 同效）。日志 `%LOCALAPPDATA%\MiYoujiHub\logs\`，崩溃另写 `fault.log`。

## 二、手机端需要的对接（按优先级）

1. **AES 合流**：port287 的 1.09 与我这边的 1.09 是两条分支。必须把 `HubCrypto.kt` + `_EncConn` 对端逻辑并进去，否则装任一方都会丢功能（我的包丢 port287 UI/语音；他们的包只能收明文帧——PC 默认加密会收到二进制乱码）。
2. **status 应答（已对齐）**：手机回 `{"type":"phone_status","phone":{"battery":92,"wifi":"Wi-Fi 5","bgi":"idle","resin":160,"low_power":false,"app_version":"1.09"}}`。PC 同时接受 `type="phone_status"` 与 `type="status"`，**不需要双发**。PC 概览的「最近上报/延迟/自动刷新」全靠它。
3. **hello 的 min_hub**：PC 用 `min_hub` 提示「手机端版本过旧」；手机侧用 `hello.version` 判断 PC 是否够新（4.11+ 才有 version/min_hub）。
4. **低电量暂缓推送（已按你们的策略实现，PC 4.21）**：`low_power=true` 时，PC 暂缓除 `low_power_pass`（默认 `DEVICE.` / `BRIDGE_` / `KIOSK_` 前缀）与 `priority=="high"` 之外的所有事件，入离线队列（10 条）；`low_power=false` 后自动补发并记日志「电量恢复，补发暂缓事件 N 条」。阈值你们定 `<15%`，PC 不重复判断，只看 `low_power` 字段。
5. **多中枢备注名/删除**：纯手机 UI/存储（`hubRecent`），与 PC 无关；PC 侧 `GET /pair` 已提供 ip/port/token，便于手机「手动添加」。

## 三、我这边的改动清单（供 merge 参考，均在 `android/app/src/main/java/com/seele/agest/`）

- 新增：`HubDiscovery.kt`（UDP 18000 发现，超时 6s×3）、`HubClient.kt`（WS + 心跳 + 断线重连）、`HubCrypto.kt`（AES-GCM）。
- 改：`Prefs.kt`（hub* / quiet / announce / autostart 字段）、`DeviceStatus.kt`（AppState.kioskUnlockRequest）、`AssistantService.kt`（hubLoop/runHubSession/dispatchHubEvent/sendPhoneStatus）、`MainActivity.kt`（updateStatus 重写、netPage 中枢页、`showFront`、kiosk intent extra `kiosk`/`kiosk_unlock`）、`WakeWordService.kt`（本地 ASR 不走旧桥）、`ToolboxUi.kt`（中枢管家）。
- 已删除：`BridgeClient.kt`、`BridgeDiscovery.kt`。

## 四、请对方回传

1. 你们的 1.09 是否愿意作为基线，我把我这三个 Hub 文件 + AssistantService/MainActivity 的补丁点贴给你们合？
2. `status_query` 的应答格式是否按上面第 2 条实现；如果你们已用别的字段名，告诉我，我按你们的改。
3. 你们 APK 的 `app_version` 上报值，用于 PC 概览显示与「版本过旧」提示。
4. 低电量策略的阈值和「非紧急」定义（树脂满？委托满？），PC 侧据此决定是否入队。
