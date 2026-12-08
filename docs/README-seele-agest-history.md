# 希儿 Agest · 实体原神助手

> 一个“住在手机里、戴在手腕上、看得见提瓦特”的希儿。  
> 在线是 Agent，断网是桌宠；能给建议，但不代打。

## 先看什么

| 文件 | 用途 |
| --- | --- |
| [`p0/README.md`](p0/README.md) | **第一步：P0 通知链路已可运行**（5 分钟跑通） |
| [`p0/P0记录表.xlsx`](p0/P0记录表.xlsx) | 三项真机测试的记录表 |
| [`android/README.md`](android/README.md) | **P1 原生 Android 壳**（v0.4.2，已构建 APK） |
| [`LEGAL.md`](LEGAL.md) | 法律与版权说明 |
| [`PRIVACY.md`](PRIVACY.md) | 隐私说明 |
| [`HELP.md`](HELP.md) | 使用说明 |
| [`CHANGELOG.md`](CHANGELOG.md) | 版本更新日志 |
| [`docs/希儿Agest_实体原神助手方案.docx`](docs/希儿Agest_实体原神助手方案.docx) | 完整方案（Word，约 50 页，含图） |
| [`docs/希儿Agest_实体原神助手方案.pdf`](docs/希儿Agest_实体原神助手方案.pdf) | 完整方案（PDF，便于手机看） |
| [`docs/一页纸速览.md`](docs/一页纸速览.md) | 一页纸速览（先看这个） |
| [`docs/希儿Agest_实体原神助手方案.md`](docs/希儿Agest_实体原神助手方案.md) | 完整方案（Markdown，便于改） |
| [`visuals/00_封面.png`](visuals/00_封面.png) | 封面概念图 |
| [`visuals/01_系统架构.png`](visuals/01_系统架构.png) | 横版系统架构图 |
| [`visuals/02_交互流程.png`](visuals/02_交互流程.png) | 横版交互流程图 |
| [`visuals/03_手机端.png`](visuals/03_手机端.png) | 手机端 UI 概念图 |
| [`visuals/04_手表端.png`](visuals/04_手表端.png) | 手表端 UI 概念图 |
| [`visuals/05_四皮肤.png`](visuals/05_四皮肤.png) | 四套 Q 版 Spine 设定图 |

## 一句话结论

- **手表**（ESP32-S3）负责“在场”：唤醒、触摸、震动、表盘、短通知，占终端任务约 20%。
- **手机**（华为 Nova 3e）负责“思考”：Spine、ASR、GPT-SoVITS、Agent、米游社、BetterGI，占约 80%。
- **PC** 跑 BetterGI + Webhook 桥，只“看见”游戏，不代打。
- **云** 用 DeepSeek `deepseek-flash`（视觉/工具/长上下文），难题用 `deepseek-v4-pro`。
- 断网进入 **PET 桌宠**：本地意图 + 缓存语音 + 预渲染动作，不编造实时数据。

## 先做这三个测试

1. Nova 3e 跑 GPT-SoVITS ONNX：15 字中文首音是否 ≤ 6–8 s？
2. 米游社扫码登录能否稳定 30 天？
3. 手表 WakeNet + BLE + 常亮 1 Hz 平均电流是否 ≤ 20 mA？

三个都过，再谈外观与量产；任何一个不过，方案里已有降级路径。

## 目录

```text
seele-agest/
├── p0/              第一步：可运行的 P0 通知桥 + 记录表
├── android/         P1 原生 Android 壳（Kotlin）
├── docs/            方案 Markdown / DOCX / PDF
├── visuals/         概念图与阅读版图
├── assets/
│   ├── spine/       从 RAR 解出的四套 Spine 4.1.24（仅本地）
│   └── characters/  封面裁切的四角色立绘（仅示意）
├── tools/           解析/裁切/生成图表/构建 DOCX 的脚本
```

## 素材与版权

- 希儿、原神相关版权归米哈游。
- Q 版 Spine 由“做自我就好”制作；本仓库只做本地个人学习/自用，不公开分发、不商用、不二次售卖。
- 语音克隆仅限个人使用；公开传播需配音演员/权利方授权。
- 米游社接口非官方，可能随时失效；BetterGI 自动化可能违反游戏 ToS。方案默认只读、限频、可降级。

## 重新生成

```powershell
# 生成全部概念图
python tools/make_visuals.py
# 裁掉阅读版图底部空白（如需）
# 由 Markdown 构建 DOCX
python tools/build_docx.py
```

> 概念图中的手机/手表 UI 是设计示意，不是已实现截图；Spine 角色图是封面裁切，实际以运行效果为准。

