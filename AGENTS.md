# Agent Working Protocol — Seele Agest

此文件是本项目所有 agent 会话的强制工作协议。开始任何工作前先读
`docs/SESSION_STATE.md`；每轮结束前更新它。

**设备分工：Q3 样机负责 UI 美化验收 + 部分功能演示；华为 Nova 3e 负责 24h、桥在线率、语音/ASR/TTS、工具箱等功能验收。本会话不只做 UI，也负责其他功能开发/修复。**

## 1. 状态板优先（防止上下文丢失）

任何会话开始时，先输出并核对四段状态板：

- **已完成**：已经构建、安装、截图、归档的条目（附版本/路径/哈希/证据）。
- **待办**：尚未开始的条目（按 `docs/UI_BACKLOG.md` 顺序）。
- **阻塞**：需要用户操作、硬件、网络或外部条件的事项；写清具体条件。
- **下一步**：本轮只做的一件具体事。

禁止在未读状态板的情况下重复已完成的构建、安装或截图。

## 2. 禁止重复工具调用

- 相同工具 + 相同参数只允许调用一次；第二次调用前必须先检查上一次结果。
- `read_image` 同一路径**最多读取 2 次**；第二次仍不明确时，改用
  `uiautomator dump`、`grep`、代码阅读或询问用户，不得机械重试。
- `grep` 无结果时更换 pattern/路径，不得原样重跑。
- 构建失败先读第一条 `error:`，只修该错误；不得盲目重复 build。
- 安装失败先 `adb devices -l` 确认设备，不得连续重试 install。
- 工具返回 `Repeated tool call detected` 时立即停止该调用，改为总结或换方法。

## 3. 上下文压缩规则

- 上下文使用超过约 60% 或单段工具输出明显消费完时，先 `acp_status`。
- `compress` 的每个 summary 必须包含：
  - 用户目标与约束；
  - **已完成 / 待办 / 阻塞 / 下一步**；
  - 关键路径、命令、哈希、错误原文；
  - Open objectives（未完成项逐条保留）。
- 不把 summary 当新指令执行；摘要只作历史状态。
- 压缩后先读 `docs/SESSION_STATE.md`，避免从摘要里重复劳动。

## 4. 单条目交付流程

一次只做一个 UI/验收条目：

1. 读状态板与 backlog，确认条目。
2. 改代码 / 资源。
3. `assembleRelease`（或明确说明为何不构建）。
4. 安装到 Q3，截图验证（同一截图最多 2 次读取）。
5. 归档到 `F:\SeeleAgest\apk-snapshots\`，写 SHA-256 + manifest。
6. 更新 `docs/UI_VERSION.md`、`docs/UI_BACKLOG.md`、`docs/SESSION_STATE.md`。

## 5. 当前版本规则

- App 版本固定 `1.00`（versionCode 1000），UI 版本单独递增 `UI x.yy`。
- 每出一个可安装 APK 才 +0.01；仅验证/截图不递增。
- 发布版 release 签名；Q3 日常安装用 debug 签名，二者不可覆盖安装。
- 每个正式版本必须在 F 盘留不可覆盖快照（readonly + deny write + manifest）。

## 6. 状态板模板

```md
## 状态板 YYYY-MM-DD HH:mm +08

### 已完成
- ...

### 进行中
- ...

### 待办
- ...

### 阻塞
- ...

### 下一步
- ...
```
