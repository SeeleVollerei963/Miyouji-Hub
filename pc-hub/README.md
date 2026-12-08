# 米游姬中枢 · Miyouji Hub

PC 端「局域网数据路由器」：接收 BetterGI Webhook，去重后经 WebSocket 秒传给手机；手机离线时排队、重连补发；UDP 广播让手机自动发现并配对。

- 不做 AI / TTS / OCR / 弹窗；静默驻留托盘。
- 手机端仍是唯一大脑（对话、语音、视觉、Kiosk 都在 Android）。

## 运行

- 安装版：`MiyoujiHub.Install.<ver>.exe` → 安装到 `D:\MiYouJi` → 桌面/开始菜单快捷方式。
- 源码运行：`python main.py`（依赖见 `requirements.txt`，第三方轮子已 vendored 在 `vendor/`）。
- 常用参数：`--tray` 静默启动、`--headless` 无界面（调试）、`--self-check` 自检。

## 配置（config.json，与 exe 同目录）

| 键 | 说明 |
| --- | --- |
| `webhook_port` | BetterGI Webhook 端口（默认 8088，被占则启动报错并提示） |
| `ws_port` | WebSocket 端口，0 = 系统动态分配；实际端口写进二维码/UDP 广播 |
| `udp_port` | UDP 发现广播端口（默认 18000） |
| `token` | 手机连接令牌（用于 WS 鉴权与二维码） |
| `queue_size` | 离线队列上限（≤10） |
| `hotkey` | 全局热键，默认 `Ctrl+Alt+M`（设置页用对话框选择） |
| `hotkey_enabled` | 是否启用全局热键 |
| `auto_status` | 设备状态自动刷新：每 20s 向手机请求一次状态 |
| `silent_start` | 静默启动：不弹主窗，仅驻留托盘 |
| `autostart` | 开机自启（HKCU\\...\\Run） |
| `miyoushe_cookie_enc` | 米游社 Cookie（Windows DPAPI 加密后的密文；明文 key 永不落盘） |
| `app_version` / `app_version_salt` | 米游社接口签名参数，升级时只改配置不必重新打包 |

## 协议

### BetterGI → Hub
`POST http://127.0.0.1:8088/bettergi`，JSON 事件体；5 秒内相同事件去重。

### Hub → 手机（WebSocket）
连接：`ws://<ip>:<ws_port>/?token=<token>&device=<name>`；token 不匹配 → close 4003。

- `{"type":"hello","hub":"miyouji-hub","proto":1,"version":"4.x"}`：连上即发
- `{"type":"event","event":{...}}`：BetterGI 事件（含 `id` 用于补发去重）
- `{"type":"status",...}`：在线统计、树脂上限、BGI 状态等
- `{"type":"unlock_phone"}`：命令手机解锁 Kiosk

### 手机 → Hub
- `{"type":"status",...}`：电量/网络/树脂/BGI/心跳
- 手机端收到 `{"type":"status_query"}` 应回一次 `status`（1.08 起支持）

其余 HTTP 端点：`/health`、`/pair`（二维码 JSON）、`/phone/unlock`（仅本机）、`/miyoushe/refresh`（立即拉取）。

### UDP 发现
每 5 秒广播 `MIYOUJI_HUB:<PC-IP>:<WS端口>:<Token>` 到各真实网段（过滤虚拟网卡）。

## 安全与隐私（4.13）

| 数据 | 落盘方式 | 说明 |
|---|---|---|
| 中枢 Token | DPAPI 加密（`token_enc`） | 旧明文配置首次启动自动迁移；内存中才解密 |
| 米游社 Cookie | DPAPI 加密（`miyoushe_cookie_enc` / `miyoushe_raw_cookie_enc`） | 不写日志、不上传 |
| 设备白名单 | 明文 | 仅设备名，不含凭据 |

- WebSocket：必须带 Token；可选 `lan_allow` IP 前缀白名单；连续失败达 `ws_bad_tries`（默认 5）封禁 `ws_ban_seconds`（默认 600s）。
- Webhook：只绑定 `127.0.0.1:8088`，局域网不可直接访问。
- 强制解锁：`/phone/unlock` 仅本机可调，且必须带 `X-Hub-Token`；手机端仍可拒绝。
- 开机自启写入 `HKCU\...\Run`，命令含 `--autostart`，启动即静默驻留托盘。
- 日志：`%LOCALAPPDATA%\MiYoujiHub\logs\hub-YYYYMMDD.log`，单日 2MB 上限。


### WebSocket 加密（4.14+）

- 帧格式：`ENC1:` + base64(nonce[12] + AES-256-GCM 密文)；密钥 = SHA-256("miyouji-hub:" + token)。
- PC 端 `app/crypto.py`；手机端 `HubCrypto.kt`（1.09+）。
- 未加密帧仍被接受（兼容旧手机）；PC 默认加密，手机按 hello 的 `enc:"aes-gcm"` 决定回包是否加密。
- 抓包只能看到密文；UDP 广播仍含 token（配对所需），可定期在设置页「刷新令牌」。

## 开机自启与静默（4.35）

- 自启项写在 `HKCU\Software\Microsoft\Windows\CurrentVersion\Run\MiyoujiHub`，命令为 `"<安装目录>\MiyoujiHub.exe" --autostart`。
- `--autostart` 只有在「静默启动」开启时才隐藏主窗；关掉静默后自启会正常弹出主界面（两者不再互相强制）。
- `config.json` 的 `silent_start` 默认 `true`；自启开着但静默关时会写一条 warn 日志提示。
- 手动双击或快捷方式启动永远显示主界面，不受 `silent_start` 影响。
- 自启失败排查：`logs/hub.log` 里搜 `--autostart`、`静默启动`；`MiyoujiHub.exe --self-check` 可确认包完整。

## 卸载（4.37）

控制面板 →「应用」→ 米游姬中枢 → 卸载，会打开自绘的卸载界面，先问数据怎么处理：

- **保留配置**：只删程序，保留 `config.json`、`miyoushe_cookie.enc`、`logs/`，重装后不用重新扫码；
- **彻底删除**：令牌、米游社绑定、日志、WebDAV 配置一起清掉。

两种模式都会：

- 结束正在运行的 `MiyoujiHub.exe`（循环重试，避免「文件被占用」）；
- 删除桌面 / 开始菜单快捷方式；
- 删除 `HKCU\...\Uninstall\MiyoujiHub` 卸载表项；
- 删除 `HKCU\...\Run\MiyoujiHub` 开机自启值；
- 删除 `HKCU\...\DirectX\UserGpuPreferences` 核显偏好；
- 尝试删除防火墙规则 `MiyoujiHub-Webhook` / `MiyoujiHub-UDP`（需要管理员权限时静默跳过）。

## 构建（一条命令）

```powershell
powershell -ExecutionPolicy Bypass -File build_installer.ps1 -Notes "变更说明"
```

脚本会：同步版本号 → 构建应用 onedir → 打包 `installer/gui/payload.zip` → 构建安装器 GUI → 打包 `installer/boot/payload.zip` → csc 出安装包 → 复制到 `D:\MiYouJi` → 归档到 `F:\SeeleAgest\apk-snapshots\pc-hub` → 生成 MANIFEST → 只保留最近 4 个版本。

只构建不部署：追加 `-NoDeploy`。

## 版本与归档

- 版本号唯一来源：`app/__init__.py::__version__`；安装器 `APP_VER` 由脚本自动同步。
- 规则：每出一个可安装包 +0.01（`4.10 → 4.11`），仅验证不递增。
- 归档目录只保留最近 4 个安装包 + 对应 `MANIFEST-<ver>.md`（含 sha256）。

## 排障

| 现象 | 处理 |
| --- | --- |
| 启动提示端口 8088 被占用 | 关掉占用进程，或设置页「重启中枢服务」 |
| 手机发现不了 | 设置 →「Windows 防火墙放行」点一次；确认同一 Wi-Fi、未开 AP 隔离 |
| 全局热键无效 | 日志会写 Win32 错误码；`1409` = 组合被占用，设置里换一个 |
| 界面卡顿/未响应 | `logs/hang-*.log` 记录全部线程栈，直接发给开发者 |
| 米游社 `1008/5003` | 冷却后换「整串 Cookie」重试；仍失败见 PC_PIVOT_PLAN 的扫码登录备选方案 |

## 目录

```
app/            # 中枢核心（hub/webhook/ws/udp/qr/modules/ui_main/tray/system/hotkey）
installer/      # 安装器（PySide6 GUI + Boot.cs 自解压外壳）
scripts/        # 构建辅助（zipdir.py）
tests/          # ui_probe / smoke
vendor/         # 受限环境用的第三方轮子
```
