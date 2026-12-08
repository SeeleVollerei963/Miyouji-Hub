# 米游姬 · 双端助手
> 最新安装包（PC + Android）：[GitHub Releases](https://github.com/SeeleVollerei963/Miyouji-Hub/releases/latest)

> 中枢只做路由，终端只做呈现：电脑上 BetterGI 与米游社的数据，加密、无感地送到手机上。

## 先看什么

| 文件 | 用途 |
| --- | --- |
| [`pc-hub/README.md`](pc-hub/README.md) | **PC 端中枢**：安装、配置、协议、排障 |
| [`android/README.md`](android/README.md) | **安卓端希儿终端**：构建、配对、后台保活 |
| [`docs/SESSION_STATE.md`](docs/SESSION_STATE.md) | 当前状态板（已完成 / 待办 / 阻塞） |
| [`docs/UI_BACKLOG.md`](docs/UI_BACKLOG.md) | UI 待办与验收记录 |
| [`LEGAL.md`](LEGAL.md) | 法律与版权说明 |
| [`PRIVACY.md`](PRIVACY.md) | 隐私说明 |
| [`docs/README-seele-agest-history.md`](docs/README-seele-agest-history.md) | 早期「希儿 Agest」完整方案（手表 + 手机 + PC 桥） |

## 一句话结论

**PC 中枢**负责“搬运”：接收 BetterGI Webhook、轮询米游社，WebSocket 加密推给手机，UDP 广播自动配对。
**安卓终端**负责“呈现”：锁屏终端、事件卡片、语音播报、树脂委托常驻，断线重连与离线队列补齐。
**AI、语音合成、OCR 全部留在手机端**；PC 端不跑模型、不弹窗、不抢游戏焦点。
**数据不出局域网**：Token 与米游社 Cookie 用 Windows DPAPI 加密，WebSocket 帧 AES-256-GCM。

## 双端简介

### PC · 米游姬中枢

接收 **BetterGI Webhook**（固定 `127.0.0.1:8088/bettergi`，5 秒防抖去重）
轮询 **米游社**：树脂 / 委托 / 探索，Cookie 加密落盘，失败自动退避
**WebSocket** 推送：动态端口、Token 鉴权、全帧加密；手机离线进队列（最多 10 条），重连补发
**UDP 广播**自动配对：真实网段、过滤虚拟网卡，手机零配置秒连
  托盘常驻（原生 Qt 菜单）、全局热键、开机自启、静默启动、核显节能
  进程降权 IDLE、日志 100 行滚动、可暂停/搜索/落盘
  安装包 `.exe`：自绘安装器，卸载前中文确认，清理程序、快捷方式、Run 自启项与 GPU 偏好

### Android · 希儿终端

 锁屏 / 桌面终端风格：中枢状态、待机提示、事件卡片流
 中枢推送即时播报（预渲染语音 + 本地唤醒词）
 树脂、委托、探索、BetterGI 状态常驻首屏
**扫码配对**或「监听广播，自动查找中枢」
断线自动重连（3 次失败后重新发现），后台常驻 watchdog
 深 / 浅色主题、场景壁纸、手势与语音唤醒

## 一条链路

```text
BetterGI ──HTTP POST──▶ 中枢 :8088 ──┐
                                    ├─WS(AES-256-GCM)─▶ 希儿终端（播报 / 卡片 / 锁屏终端）
米游社 API ◀─定时轮询── 中枢 ────────┘
                          │
                          └─UDP 广播（IP:动态端口:Token，每 5s）──▶ 手机自动配对
```

 中枢不代理游戏、不注入、不读内存，只转发 BetterGI 自己上报的事件。
 Token 只在局域网内使用，手机可在设置页一键「刷新令牌」。

## 快速开始

**PC**

1. 下载 [MiyoujiHub.Install.x.xx.exe](../../releases/latest)，安装到任意可写目录（默认 `D:\MiYouJi`）。
2. 打开「扫码配对」页，手机扫码；或在手机端填 `IP:端口:Token`。
3. BetterGI 里把 Webhook 指向 `http://127.0.0.1:8088/bettergi`。
4. 设置页可开：开机自启、静默启动、核显节能、全局热键（默认 `Ctrl+Alt+M`）。

**Android**

1. 安装 [APK](../../releases/latest)（Android 8.0+，华为设备需允许后台运行）。
2. 设置 →「中枢与网络」→ 扫码配对，或点「监听广播，自动查找中枢」。
3. 按需绑定米游社 Cookie（PC 网页 F12 获取，整串粘贴即可）。

## 安全与隐私
 WebSocket 全帧 **AES-256-GCM**（密钥 = SHA-256(`miyouji-hub:` + Token)），抓包仅见密文；旧版手机回落明文兼容。
 令牌与米游社 Cookie 使用 **Windows DPAPI（当前用户）** 加密存储，日志与配置不出现明文。
 连续鉴权失败自动锁定；解锁指令需 Token。
 详见 [`PRIVACY.md`](PRIVACY.md) 与 [`LEGAL.md`](LEGAL.md)。

## 版本与发布

 版本号形如 `x.xx`，PC 与安卓各自独立递增，**每出一个可安装包 +0.01**。
 安装包在 Releases 发布；本地归档只保留最近 4 个版本。
 变更记录见 [`docs/SESSION_STATE.md`](docs/SESSION_STATE.md) 与各目录 `MANIFEST-*.md`。

## 目录

| 路径 | 说明 |
| --- | --- |
| [`pc-hub/`](pc-hub/) | PC 中枢（Python + PySide6 + Flask + websockets） |
| [`android/`](android/) | 安卓终端（Kotlin + Jetpack） |
| [`pc-hub/installer/`](pc-hub/installer/) | 自绘安装器与自解压引导 |
| [`docs/`](docs/) | 方案、状态板、UI backlog、历史文档 |
| `soak/`、`watch/`、`esp_test/` | 稳定性 / 手表 / ESP32 实验记录 |
