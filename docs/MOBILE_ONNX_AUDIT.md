# 手机端 GPT-SoVITS ONNX 可行性审计

日期：2026-11-17

## 本机模型实测

| 模型 | 文件 | 大小 |
| --- | --- | --- |
| GPT (s1) | `logs/Cyrene/logs_s1_v2Pro/ckpt/epoch=14-step=390.ckpt` | 931 MB |
| SoVITS (s2) | `logs/Cyrene/logs_s2_v2Pro/G_233333333333.pth` | 951 MB |
| SoVITS 判别器 | `D_233333333333.pth` | 758 MB，纯推理不需要 |

完整 GPT-SoVITS 推理还需要：

- `chinese-hubert-base`：约 360 MB
- `chinese-roberta-wwm-ext-large`：约 1.3 GB
- 导出后的 T2S encoder / first-stage decoder / stage decoder / VITS decoder 多份 ONNX

即使只保留推理必需部分，手机端也要 **2.5–3.5 GB** 模型，Nova 3e 的 4 GB 内存和 APK 体积都不适合。

## 结论

**完整 Seele GPT-SoVITS 直接搬手机端不可行。**

不是 ONNX Runtime 接不上，而是模型本身太大，且每句话要走：

```text
文本 -> BERT -> GPT 语义 token -> SoVITS -> 声码器
```

Nova 3e 上首句延迟和内存占用都会不可接受。

## 可选路线

### A. 轻量 VITS ONNX（推荐做离线）

- 模型约 30–80 MB
- 手机本地推理，断网可用
- 保留每套皮肤的音高/语速
- 代价：不是 Seele 原声，是通用中文女声
- 适合做“离线兜底”，在线仍用 PC GPT-SoVITS

### B. 继续用 PC GPT-SoVITS + 手机缓存

- 音色保持当前 Seele
- 在线实时合成，离线用缓存 14 条 + 系统 TTS
- 不增加手机负担
- 当前方案已经是这个

### C. 蒸馏/微调小模型

- 用 Seele 数据训练一个 30–80 MB 的小 VITS
- 音色接近，但需要训练和大量试听
- 工程量最大，效果不保证

## 建议

先做 **A** 作为离线兜底，在线继续用 B。这样断网也能说话，但明确标注“离线通用音色”，不冒充 Seele 原声。

如果必须手机端也是 Seele 原声，只能走 C，且需要单独训练周期。

## 蒸馏数据审计（2026-11-17）

本机可用的训练集 `linaiya_train`：

- 53 条 WAV
- 约 672 秒（11.2 分钟）
- 标注说话人：`Linaiya`，不是希儿
- 这份数据只能训练/微调 Linaiya 音色，不能直接蒸馏希儿

希儿目前只有：

- `voice/refs/seele_ref_01.wav` 参考音频
- `voice/refs/seele_newyear.mp3`

没有成对的“希儿音频 + 文本”训练集。

## 蒸馏路线的前提

小 VITS 蒸馏需要至少 20–60 分钟目标音色语音及对应文本。可选：

1. **教师合成语料**：用当前 PC GPT-SoVITS 生成 500–1500 句希儿语音，作为蒸馏数据（自动，但需要数小时合成 + 训练）。
2. **真实语料**：你提供 20–60 分钟希儿干净语音和转写。
3. **只做通用离线音色**：轻量 VITS，不冒充希儿。

没有数据就训练不出“希儿小模型”，这不是代码问题。

## 已完成的教师语料试跑

已用当前 PC GPT-SoVITS 生成 20 条希儿教师音频：

- `voice/seele_distill/wavs/0001.wav` … `0020.wav`
- `voice/seele_distill/metadata.csv`：`wav|文本`
- 总时长约 1 分钟，仅用于验证蒸馏数据链路

正式训练需要扩到 **500–1500 条 / 20–60 分钟**，再用轻量 VITS 训练并导出 ONNX。RTX 3050 Laptop 4 GB 可以跑，但需要数小时。

## 崩坏3 Wiki 声源抓取（2026-11-17）

已从你给的三个页面抓取希儿语音并处理：

- [愈生佑翎 4220](https://baike.mihoyo.com/bh3/wiki/content/4220/detail?bbs_presentation_style=no_header)
- [死生之律者 2560](https://baike.mihoyo.com/bh3/wiki/content/2560/detail?bbs_presentation_style=no_header)
- [彼岸双生 72](https://baike.mihoyo.com/bh3/wiki/content/72/detail?bbs_presentation_style=no_header)

产出：

- 168 条真实希儿语音
- 总时长约 **16.6 分钟**
- 32 kHz / 单声道 WAV
- 已做首尾静音裁剪 + loudnorm
- 文本来自页面台词，168 条 `wav|文本|标题`
- 路径：`voice/seele_bh3/`
  - `wavs/seele_001.wav` … `seele_168.wav`
  - `metadata.csv`
  - `manifest.json`

这批是**希儿本人**素材，不是 Linaiya。下一步用当前 PC GPT-SoVITS 作教师扩到 500–1500 条，再训练轻量 VITS + 量化 ONNX。

注意：素材仅本机个人训练使用，不再分发。

## 4090 训练结果（2026-11-17）

租用的 RTX 4090 24 GB：

- 168 条真实希儿语料上传并预处理完成
- GPT-SoVITS 教师：SoVITS 12 epoch + GPT 12 epoch
- 教师推理已跑通，生成 `/workspace/teacher_out/output.wav`
- 学生 Piper VITS（medium, 22.05 kHz）训练中，第 139/200 epoch 时已可导出
- 学生 ONNX：
  - FP32：61 MB
  - FP16：32 MB，可正常用 piper 推理
  - 全量 int8：约 19 MB，但本机 ONNX Runtime CPU 不实现 `ConvInteger`，不可用

学生模型文件：

- `voice/seele_bh3/model/seele_e39.onnx`（61 MB）
- `voice/seele_bh3/model/seele_e39_fp16.onnx`（32 MB）
- 试听：`voice/seele_bh3/model/test_fp16.wav`

## 200 epoch 最终结果

- 学生 Piper VITS 训练完成 **200 epoch**
- 最终权重：`epoch=199-step=4000.ckpt`
- 最终导出：
  - `voice/seele_bh3/model/seele_final.onnx`：61 MB
  - `voice/seele_bh3/model/seele_final_fp16.onnx`：32 MB
  - 配置：`seele_final_fp16.onnx.json`
- 试听：`voice/seele_bh3/model/final_test.wav`
- FP16 推理已通过
- 全量 int8 仍因 CPU ORT 不支持 `ConvInteger` 不可用

下一步：

1. Android 端 ONNX Runtime / sherpa-onnx 推理与 Piper 音素表适配
2. 教师扩到 500–1500 条后再微调学生
3. 音质人耳验收与四皮肤音高/语速适配

## Android 接入准备

已生成：

- `voice/seele_bh3/model/tokens.txt`：从 Piper phoneme_id_map 生成，含 `_ / ^ / $ / space`
- `voice/seele_bh3/model/model.json`：Piper 推理配置
- `voice/seele_bh3/model/espeak-ng-data/`：中文 `cmn` 所需的 eSpeak 数据

Android 端建议用 sherpa-onnx 的 `OfflineTts` 加载 Piper VITS：

- `model = seele_final.onnx`
- `tokens = tokens.txt`
- `dataDir = espeak-ng-data`
- `noiseScale=0.667`, `noiseScaleW=0.8`, `lengthScale=1.0`

官方 sherpa-onnx JitPack AAR 当前解析失败（`com.github.k2-fsa:sherpa-onnx:v1.12.6` 无法拉取），下一步需要：

- 用 NDK 编译 sherpa-onnx Android AAR，或
- 复用预编译 APK 中的 JNI `.so` 和 Kotlin API

在这之前 APK 不会加入这 32 MB 模型，避免“模型塞进去了但不能合成”。

## Android 实测失败点（2026-11-17）

尝试了官方 `sherpa-onnx-1.12.6.aar`：

- 模型、tokens、espeak-ng-data 全部打进 APK
- 启动 `OfflineTts(context.assets, config)` 时
- 在 `Java_com_k2fsa_sherpa_onnx_OfflineTts_newFromAsset` 处
  **SIGABRT / native terminate**
- 改用 filesDir 绝对路径后仍在同一处崩溃
- 不是 Kotlin 异常，无法用 try/catch 兜住

为避免用户点“本地语音”直接闪退，已把本地 ONNX 运行时和 90 MB 资源从 APK 撤下。当前 APK 保持在线 GPT-SoVITS + 缓存语音；模型文件保留在 `voice/seele_bh3/model/`。

下一步需要：

1. 换 sherpa-onnx 版本/AAR，或自己用 NDK 编译
2. 用 `OfflineTts` 的文件路径构造方式（不是 AssetManager）
3. 先用官方英文 Piper 模型验证 AAR 本身，再换 Seele 模型
4. 修复后再重新接入 APK

## newFromAsset 崩溃定位记录

已补上 Piper → sherpa 所需 ONNX 元数据：

```text
sample_rate=22050
n_speakers=1
has_espeak=1
language=Chinese
voice=cmn
model_type=vits
comment=piper
```

- Python sherpa 可以 `created 22050 1`，但提示 `No frontend available`
- Android 仍在 `Java_com_k2fsa_sherpa_onnx_OfflineTts_newFromAsset` SIGABRT
- 改为 filesDir 绝对路径仍崩溃
- 不是缺 `sample_rate` / `n_speakers` 单个字段；AAR 的 native frontend/asset 初始化仍有问题

目前本地 ONNX 运行时已从 APK 撤下，安全版 APK 13.2 MB。

## 两项隔离测试结果

### 测试 1：官方英文 Piper 模型 + 同一 AAR

- 模型：`vits-piper-en_US-amy-low`
- 已补 `sample_rate=16000`、`n_speakers=1`、`has_espeak=1`、`comment=piper`
- 结果：仍在 `OfflineTts_newFromAsset` SIGABRT

结论：**不是 Seele 模型 metadata/opset 的问题，AAR/设备组合本身就不行。**

### 测试 2：换版本 / 混合 native libs / noCompress

试过：

- sherpa-onnx `1.13.8` AAR
- `1.13.8` JNI classes + `1.10.0` native libs（含 `libpiper_phonemize.so`、`libespeak-ng.so`）
- 显式 `System.loadLibrary("espeak-ng")`、`piper_phonemize`
- `androidResources.noCompress += "onnx"`
- 结果：全部仍在同一处 native SIGABRT

结论：当前 AAR 的 `newFromAsset` 在 Nova 3e / Android 9 上不可用；需要自己 NDK 编译，或改用 C API 文件路径构造，而不是继续换 AAR。

安全版 APK 已恢复：12.8 MB，v0.4.30。

## 关键突破：1.10 `newFromFile` 可用

发现 `sherpa-onnx 1.10` 的 Kotlin API 有：

```kotlin
OfflineTts(assetManager = null, config)
```

它会走 JNI 的 `newFromFile`，而不是 `newFromAsset`。

用 1.10.0 的 `Tts.kt` + 1.10.0 native libs 实测：

- 官方英文 Piper 模型：**成功**
  - `samples=28672 rate=16000`
  - 说明 `newFromAsset` 崩溃可以通过文件路径构造绕过
  - 不需要先 NDK 重编译就能解决 AssetManager 路径问题

## Seele 模型仍卡在 frontend

同一个 1.10 `newFromFile` 路径：

- 英文模型成功
- Seele 模型在 `PiperPhonemizeLexicon` 构造函数中 SIGABRT
- 即使换成英文 tokens、英文 metadata 仍崩
- 不是 `newFromAsset` 的问题，是 Seele 模型的 Piper 音素/词表兼容问题

当前 APK 仍不包含本地 ONNX，避免闪退。下一步应把 Seele 模型改成 **sherpa 的字符/lexicon frontend**，或重新导出带兼容 tokens 的模型，而不是继续调 AAR。

## 字符 frontend 说明（2026-11-17）

“改成 sherpa 字符 frontend”不是改一个 metadata 字段，原因是：

- 当前学生模型是 **音素模型**，157 个 token 对应 eSpeak 音素
- 字符 frontend 的 token 是汉字，词表大小和 embedding 都不一样
- 直接把 tokens.txt 换成汉字、metadata 改 `frontend=characters`，模型看到的是错误 ID，输出会是乱码/噪声

正确做法是重新训练一个**字符级 VITS**：

1. 从 168 条希儿台词提取汉字词表（约数百字）
2. 用字符 token 重新预处理音频
3. 重新训练学生 VITS
4. 导出 ONNX，metadata 设置 `frontend=characters`
5. 再用 sherpa 1.10 `newFromFile` 加载

这一步需要 GPU。当前 4090 实例已释放，无法直接继续训练。


安全版 APK 已恢复：12.8 MB，v0.4.30。












## 字符级 Seele 模型（v0.4.31）

2026-11-18 完成：

- 从 168 条台词提取 68 个汉字/符号 token
- 用字符 token 重新预处理音频
- 200 epoch 字符级 VITS
- 导出 ONNX，Squeeze 去掉多余维度
- 不再使用 sherpa frontend

Android 端改用 **onnxruntime-android** 直接推理：

- OnnxTtsEngine
- 输入 input / input_lengths / scales
- 输出 float 波形，AudioTrack 播放
- 实测 session ready，生成 108288 samples 并播放成功

APK v0.4.31，87.5 MB，arm64。

限制：

- 字符词表只有 168 条台词里的 68 个字
- 不在词表里的字会被跳过；现在会在覆盖率过低时回落到在线语音
- 要覆盖完整对话，需要扩充台词/教师语料后重训


## 扩充字符词表（进行中）

168 条真实台词只有 68 个字，覆盖不了正常对话。已开始扩充：

- 用 wordfreq 取 700 个常用汉字
- 用音素教师模型合成 700 条 希儿，{字}。
- 与 168 条真实台词合并为 868 条
- 字符词表扩大到 1012 个字符/符号
- 重新训练字符级 VITS

当前训练到 80 epoch，试听文件：

- oice/seele_char_exp/final_test.wav
- 8 个字符约 1.15 秒，语速偏快，质量还没到可长期使用

v0.4.32 已替换为 1012 字、80 epoch 的扩充版；APK 88.3 MB。训练继续到 200 epoch 后可再替换。


## v0.4.33

- 采用 1012 字、80 epoch 字符模型
- Android 推理 length_scale 从 1.0 调到 1.25，解决语速过快
- 训练到 100 epoch 时 loss 反而变差，停止继续训练
- APK 88.3 MB，arm64

合成语料是短句 希儿，{字}。，所以模型语速/停顿仍偏短；下一轮要用更长合成句和更多真实台词重训。


## 长句合成语料尝试

为了修正短句导致的语速/停顿问题，生成了 700 条更长、更自然的合成句：

- 指挥官，关于{字}的事情，希儿已经准备好了，今天也要一起战斗。
- 字符词表 1013
- 但长音频让训练极慢：4 分钟只跑到 2 epoch
- 已停止这轮训练，避免继续占用 4090

当前仍保留 v0.4.33（1012 字、80 epoch、length_scale=1.25）。下一步应减少长句数量或从现有 checkpoint 微调，而不是从零训练全量长句。


## v0.4.34 微调

- 从 1012 字模型的 epoch=99 checkpoint 微调
- 数据：168 条真实 + 前 300 条长句合成，共 468 条
- 10 epoch，checkpoint 到 epoch=109
- length_scale 调到 1.5
- 17 字试听约 3.4 秒

微调主要改善停顿/长句，不会自动修正所有发音；长句语料仍只用了 300 条。


## v0.4.35

- 微调 checkpoint 到 epoch=119
- 数据 468 条（168 真实 + 300 长句）
- length_scale 1.5
- 17 字试听约 4.55 秒
- APK 88.3 MB


## v0.4.36 真实台词微调

- 从 epoch=119 继续
- 只用 168 条真实希儿台词，微调到 epoch=129
- 目的：把音色/发音拉回真实希儿，减少合成语料带来的偏差
- length_scale 1.5
- APK 88.3 MB


## 续补真实希儿语音（采集中）

从 BH3 WIKI 三个希儿页面重新解析：

- 571 个唯一 MP3
- 下载并转换成 452 条有效 WAV（0.8–60 秒）
- 这些额外语音在 WIKI 里 voice-bottom 为空，没有文本
- 已上传到 4090，准备用 faster-whisper 转写
- HuggingFace 模型下载被网络阻断，ASR 暂未跑通

原始文件在 voice/seele_bh3_extra/。下一步先解决 ASR 模型下载或使用本地 ASR，把 452 条转成文本后再筛选、训练。


## ASR 打通与真实语音扩充

- HuggingFace 不可用，改用 sherpa-onnx Paraformer 中文 int8
- 571 条额外 MP3 中，452 条有效 WAV
- ASR 转写后筛选出 426 条中文文本
- 与 168 条原台词合并为 582 条真实语音数据

但 ASR 文本有识别错误，直接用这批数据微调时 loss 明显偏高（约 44），质量不如 v0.4.36。

当前仍保留 v0.4.36。下一步需要 ASR 置信度过滤/人工清洗文本，再训练，不能直接把 426 条全部灌进去。


## ASR 清洗结果

- 571 条额外语音中，452 条有效
- ASR 后 426 条中文
- 规则清洗、去重、去掉与 168 条原台词近似重复后：286 条
- 与 168 条合并为 446 条
- 直接用这批数据微调 loss 仍偏高（约 44），没有达到替换 v0.4.36 的标准
- 训练 checkpoint 多次被环境覆盖/清理，进一步微调受限

当前 APK 仍为 v0.4.36。下一步是修 ASR 文本（LLM 纠错/人工校对），而不是继续直接训练。

## v0.4.37 本地唤醒

下一项做了离线唤醒：

- 集成 Vosk Android 0.3.47
- 中文小模型 vosk-model-small-cn-0.22（42 MB）
- WakeWordService 优先本地 Vosk 识别“希儿”
- 模型加载失败/无模型时回退 PC ASR
- 模型已实测加载，AudioRecord 16 kHz 已启动
- 连续监听 + 30 秒冷却

APK 141 MB（含 Vosk 模型和字符 TTS 模型）。

## v0.4.39 桥接链接优化

- 主界面桥接地址只显示 host:port，不再显示完整 http://
- 状态改为“桥 · 检测中 / 桥 · 已连接 / 桥 · 未连接”
- 健康检查 2 秒超时，15 秒自动刷新
- 点击桥状态或地址直接打开连接设置
- 修复桥离线时 SocketTimeoutException 未捕获导致闪退的问题

APK 141 MB。

## v0.4.41 最终真实语音混合训练

- 大模型纠错 286 条额外 ASR 文本
- 人工抽查人名、断句，删除 25 条存疑和 4 条多人对白
- 保留 257 条额外真实语音
- 与 168 条高质量台词合并为 425 条
- 字符词表 868 字
- 从零训练字符模型到第 69 轮
- 本地 ONNX 推理测试：17 字约 4.4 秒
- APK 141 MB

# 语音模型根因

metadata.csv 每行被追加了第三个字段，形如 `wav|台词|舰桥互动N`。Piper 预处理只取最后一列，训练文本实际变成了“舰桥互动1、2、3……”，不是希儿台词。这是 68/1012 字模型都只会电子音或机械重复的原因。

已清理本地 metadata 为两列，并在干净 168 条数据上重训 200 轮；模型仍不够清晰，暂不替换 APK。
