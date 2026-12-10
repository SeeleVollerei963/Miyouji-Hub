# 米游姬 PC 端方案（Hub 中枢 · 2026-12-07）

> 权威来源：《米游姬PC端全栈开发手册.docx》（用户 OneDrive）。本文件是其在本仓库的落地记录；
> 旧版"Electron 单宿主"提案已作废——手册明确 PC 端**只做局域网数据路由器**，AI/TTS/OCR 全留手机。

## 1. 决定

- 放弃旧 HTTP 轮询桥（`p0/bridge/server.py`：`/events?since=`、`/health`、`/screenshots/*`、`/tts`、`/asr`）。
- PC 端改为 **米游姬中枢 Miyouji Hub**：BetterGI Webhook → 去重 → WebSocket 转发 → 手机；附带扫码配对与 UDP 发现。
- 手机端仍是唯一"大脑"：DeepSeek 对话、GPT-SoVITS 语音包、OCR、Spine、Kiosk 全部保留在 Android。
- 工程位置：`seele-agest/pc-hub/`（Python 3.12 + PySide6 + Flask + websockets + pystray + qrcode）。

## 2. 架构

```
BetterGI ──POST 127.0.0.1:8088/bettergi──▶ Flask（5s 去重）
                                              │ 在线：立即推送
                                              │ 离线：内存队列 ≤10，重连补发
手机 ◀──────── WebSocket（端口=0 动态，?token=&device= 鉴权 + 白名单）────────┘
手机 ◀── UDP 18000 每 5s：MIYOUJI_HUB:<PC-IP>:<WS端口>:<Token>（扫码即连）
```

开机后 Hub 自动执行：端口探测（8088 被占 → 界面红色报错，不闪退）→ 生成本机 IP/Token →
启动 Flask/WS/UDP → 渲染二维码（`http://<ip>:<webhook_port>/pairing` 亦可获取 JSON）。

## 3. 协议（手机端 M2 对接用）

详见 `pc-hub/README.md`。要点：

- 连接：`ws://<ip>:<ws_port>/?token=<token>&device=<自定义设备名>`；非法 → close 4003。
- 下行：`hello` / `event`（`kind` 与旧 `BridgeEvent.kind` 对齐）/ `status` / `unlock_phone`。
- 上行：`phone_status`（电量/树脂/WiFi/BGI）、`resin`、`bgi`。
- 断线重连后先补发离线事件，再收 `status` 快照。

## 4. 与旧桥的差异

| 维度 | 旧桥 | 中枢 |
| --- | --- | --- |
| 传输 | 手机长轮询 `/events?since=` | WebSocket 推送（毫秒级） |
| 发现 | 手工填 IP:8088 | 扫码 + UDP 广播自动发现 |
| 鉴权 | 无 | Token + 设备白名单（close 4003） |
| 离线 | 依赖手机端重试 | PC 端内存队列 ≤10，重连补发 |
| 端口 | 固定 8088 单一服务 | Webhook 固定 8088 + WS 动态端口 |
| PC 负担 | 同进程宿主 | 只做路由，无 AI/无 TTS |

## 5. 手机端改造清单（M2）

1. [x] 设置页新增「中枢连接」：PillSwitch 开关 + 状态行 + 地址/令牌输入 + 「监听广播，自动查找中枢」；收到 UDP 包自动写入端点。
2. [x] `BridgeLink` 轮询替换为 WebSocket 客户端（`HubClient`，OkHttp WS），事件按 `kind` 投递到现有 `EventRepository`。
3. [x] 上报 `phone_status`（25s 一次，电量/网络/BGI/树脂）；`unlock_phone` 已注入 `AppState.kioskUnlockRequest` 调 Kiosk 解锁。
4. [x] 旧桥保留为降级开关（`Prefs.hubEnabled=false` 回退 HTTP 轮询，入口在设置「兼容旧桥（降级备用）」）。

## 6. 里程碑

- [x] M1 中枢骨架（2026-12-07）：Webhook 去重、离线队列、WS 鉴权/补发、UDP、动态端口、主界面、托盘。
  - 证据：`pc-hub/tests/smoke.py` 10/10 PASS；`pc-hub/screenshots/pc_hub_ui.png`；`--self-check` 全 ok。
- [x] M2 手机端适配（2026-12-07）：UDP 发现 + WS 直连 + 三态状态 + 术语统一（UI 2.64）。
  - 证据：Nova 3e 日志 `hub discovered 192.168.1.10:49780` → `hub ws open`；中枢日志 `手机已连接: ANE-AL00`；`screenshots/hub_phone_status.png`（已连接）、`hub_phone_offline.png`（离线）、`hub_phone_reconnect.png`（中枢换端口后 6s 重新发现）。
- [x] M3 米游社 ds 签名定时拉取（2026-12-10 收口）：`app/modules/genshin.py` 自带 DS（`_make_ds/hmac`，salt 与 app 版本可在 `config` 覆盖），`app/miyoushe_ds.py` 为单点出口并在 `task_miyoushe.py` 再导出；15 分钟自动拉取 ±60s 抖动；1034 → 10 分钟起指数冷却（20/30 封顶），-100 → WS `miyoushe_expired` + 手机通知；配置项 `miyoushe_salt / miyoushe_app_version / cooldown_until / cooldown_hits`。
  - 证据：0.4.36 起 PC 构建；`docs/RELEASES.md` 0.4.36/0.4.37/0.4.38；单测 `pc-hub/tmp_test_spec.py`（跑完即删）5/5 PASS。
- [x] M4 PyInstaller 出包 + 防火墙 + 开机自启 + 24h 稳定性验收（2026-12-10 收口）：`build_installer.ps1 -Keep 10` 出 SFX 安装包并自动归档到 `D:\MiYouJi\_releases`；`tools/fw_rule.ps1` 注册 TCP 8088/UDP 18000（0.4.34 起覆盖 Public）；开机自启写 HKCU Run；24h 稳定性见 `docs/SOAK_REPORT.md`（总在线 45.0%，最近一小时 77.1%，缺口均为 PC 侧重启）。

## 7. 风险 / 阻塞

- ~~**8088 冲突**：旧桥进程仍监听 0.0.0.0:8088~~ → 已解决：经用户批准结束旧桥进程（PID 18276/30060），中枢自 2026-12-07 02:22 起独占 8088。
- **沙箱限制**：本会话内 pip 下载被拦（已改用 vendor 内置轮子）；进程降权（IDLE 优先级）被拒（已兜底并记日志），真实桌面需复测。
- **PySide6 体积**：PyInstaller 单文件会带上 Qt，预期 60–100MB；如要求"极轻量"，可后续换 `--exclude` 或延迟加载。
- **UDP 广播**：Windows 防火墙可能拦截入站 UDP；首次运行需放行 `MiyoujiHub.exe`。

## 8. 验收方式（M4）

1. BetterGI 触发"自动秘境"→ Hub 日志出现 `recv/forward`，手机 1s 内收到播报。
2. 同内容 5s 内重复 → `dup` +1，手机不重复。
3. 手机断网 60s → 断开；恢复后补发离线事件 + `status` 快照。
4. 错误 Token → 手机端收到 close 4003 并提示重新扫码。
5. 连续运行 24h，内存稳定（psutil 采样）、无崩溃、托盘常驻。

## 4. 状态更新（4.10，2026-12-08）

### 已完成
- M1 中枢核心：Webhook(8088)、WS(端口 0 动态)、UDP 广播、离线队列(≤10)+补发、Token 鉴权、5 秒去重。
- M2 手机端：`HubClient`/`HubDiscovery`、WS 重连、UDP 发现、扫码配对、`status` 上报、`unlock_phone`、断线自动重新发现。
- M3 米游社：账号页（整串 Cookie/UID）、DPAPI 加密存储、15 分钟自动拉取 ±60s 抖动、1034 指数冷却、-100 通知、`/miyoushe/refresh`。**已闭环**（0.4.36 起）；残余：Cookie 过期后需用户重贴，`hub_id` 依赖扫码流程（已移交 Android 侧）。
- 安装与发布：PySide6 安装器（自校验 payload、单实例、更新前置校对、安装后自启）、Boot.cs 自解压外壳、`build_installer.ps1` 一键出包、归档只留 4 版并自动 MANIFEST。
- 桌面体验：Fluent 玻璃界面（背景取自官方插画裁切 + 渐变遮罩）、托盘动态状态与菜单、单实例唤起气泡、全局热键（选择对话框 + 窗口句柄注册）、日志搜索/暂停/清空（清空同步清 hub 历史）、设备状态自动刷新（20s status_query）、静默启动、窗口几何记忆、看门狗 `logs/hang-*.log`。

### 版本
- 唯一来源 `app/__init__.py::__version__`；安装器 `APP_VER` 由 `build_installer.ps1` 自动同步。
- 当前 4.10；安装包 `D:\MiYouJi\MiyoujiHub.Install.4.10.exe`；归档 `F:\SeeleAgest\apk-snapshots\pc-hub`。

### 待办
- 米游社闭环：整串 Cookie 复测；仍失败则评估「PC 网页扫码登录（WebView2 + 系统 Edge 内核，登录后取 Cookie）」。
- 手机 1.08：`status_query` 应答已写代码未打包 + 断线重连提示音。
- M4 性能自检页：CPU/内存/线程数、WS 延迟均值、24h 稳定报告。**已实现**（设置页「性能自检」卡片，CPU/内存/线程/句柄/在线设备/日志大小/复制报告；24h 汇总见 `docs/SOAK_REPORT.md`）。
- 文档：随版本更新本文件与 SESSION_STATE（已在做）。
- M4 托盘菜单：显示主界面/复制配对信息/检查更新/打开日志/打开配置/复制 Webhook/退出。**已实现**（真实右键截图 `pc-hub/tools/shots/tray_menu_real_click.png`）。
