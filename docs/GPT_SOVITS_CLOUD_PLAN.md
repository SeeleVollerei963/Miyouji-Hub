# GPT-SoVITS 云端训练方案（希儿 / 爱莉希雅）

> 目标：为 `seele-agest` 训练两个独立的角色 TTS 模型，训练在云端完成，推理回到本地 PC。
>
> 注意：GPT-SoVITS 输出的是 `.pth`（SoVITS）+ `.ckpt`（GPT），不是 Piper 的 `.onnx`。当前项目里缺失的 `voice/seele_bh3/model/seele_final.onnx` 是 Piper 模型路径，不能直接拿 GPT-SoVITS 文件替代。

## 0. 先确认路线

| 路线 | 用途 | 是否适合当前项目 |
|---|---|---|
| Piper | 本地轻量 TTS，当前 `/tts` 后端 | 已有，但音色/情感有限 |
| GPT-SoVITS | 角色音色、语气、对话 TTS | **推荐主线** |
| So-VITS-SVC | 歌声转换/翻唱 | 第二条线，不做实时对话 |

当前 App 只依赖桥接的 `/tts` 返回 WAV；后端可以替换，不需要改 App。

## 1. 数据准备（决定成败）

每个角色单独一份数据，**不要混说话人**。

- 目标：**30 分钟–2 小时干声**；30 分钟能出雏形，1 小时以上更稳。
- 格式：wav，单声道，16k/32k/44.1k 都可，建议统一 32k 或 44.1k。
- 内容：角色语音、剧情台词、角色 PV、语音包；不要战斗音效、BGM、观众声。
- 处理链：
  1. UVR5/MDX-Net 分离人声；
  2. Demucs 二次去伴奏；
  3. 去混响（可选）；
  4. 按 3–10 秒切片；
  5. 去掉静音/气口过长的片段；
  6. 统一响度，避免爆音。
- 标注：GPT-SoVITS 的 `.list` 格式通常为：
  `音频路径|说话人|语言|文本`
  文本必须准确；游戏台词可从 Wiki/语音包文本核对，不要用 ASR 结果直接当标签。

数据量建议：

| 角色 | 最低 | 推荐 |
|---|---|---|
| 希儿 | 30 min | 60–90 min |
| 爱莉希雅 | 30 min | 60–90 min |

## 2. 云端机器

推荐：

- AutoDL / 优云智算 / RunPod；
- GPU：RTX 4090 24GB 或 3090 24GB；
- 系统盘 30GB + 数据盘 100GB；
- 镜像：GPT-SoVITS 社区镜像，或 Ubuntu + CUDA 12 + PyTorch；
- 成本：4090 约 ¥2–3/小时，整套 6–10 小时约 ¥15–30（不含存储）。

不建议 8GB 以下显存；batch 只能很小，训练时间明显变长。

## 3. 环境与预训练模型

```bash
git clone https://github.com/RVC-Boss/GPT-SoVITS.git
cd GPT-SoVITS
pip install -r requirements.txt
```

需要下载并放到 `GPT_SoVITS/pretrained_models/`：

- `s1bert25hz-5kh-longer-epoch=12-step=369668.ckpt`
- `s2G2333k.pth`
- `s2D2333k.pth`
- `chinese-hubert-base`
- `chinese-roberta-wwm-ext-large`

以官方仓库当前 README 的文件名为准；不要混用 v1/v2/v3 的预训练权重。

## 4. 训练流程

### 4.1 WebUI（最稳）

```bash
python webui.py
```

按顺序：

1. 填数据集目录；
2. 文本标注/校对；
3. 切分与特征提取（HuBERT、语义 token）；
4. 训练 SoVITS（s2）；
5. 训练 GPT（s1）；
6. 推理试听。

### 4.2 命令行（适合云端跑长任务）

官方脚本大致顺序：

```bash
python GPT_SoVITS/prepare_datasets/1-get-text.py
python GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py
python GPT_SoVITS/prepare_datasets/3-get-semantic.py
python GPT_SoVITS/s2_train.py --config <s2_config>
python GPT_SoVITS/s1_train.py --config <s1_config>
```

具体参数以你用的版本为准；不要直接照抄旧版 v1 的配置。

### 4.3 参数建议（24GB 显存）

| 项目 | 30 min 数据 | 60–90 min 数据 |
|---|---|---|
| batch_size | 4–6 | 6–8 |
| s2 epochs | 8–10 | 10–15 |
| s1 epochs | 15–20 | 20–30 |
| save_every | 5 | 5 |
| 精度 | fp16 | fp16 |

原则：

- 先保证**不爆显存**，再谈步数；
- 每 5 epoch 存一次，最后用 3–5 个 checkpoint 试听选；
- loss 下降但听起来发虚/过拟合，就停早一点；
- 两个角色分开训练，不要合并数据集。

## 5. 评估

用同一组 20 句测试文本，覆盖：

- 短句/长句；
- 疑问/陈述/惊讶；
- 中文数字、游戏术语（原神、星穹铁道、树脂、圣遗物）；
- 角色口癖。

评分只看：

1. 音色像不像；
2. 语气自然不自然；
3. 有没有电流/杂音/吞字；
4. 长句是否稳定。

不要只看 loss。

## 6. 导出与本地推理

训练完成后下载：

- `SoVITS_weights_v2/<角色>.pth`
- `GPT_weights_v2/<角色>.ckpt`

本地或云端启动 `api_v2.py`：

```bash
python api_v2.py -a 127.0.0.1 -p 9880 -c GPT_SoVITS/configs/tts_infer.yaml
```

`tts_infer.yaml` 填：

- `t2s_weights_path`: GPT `.ckpt`
- `vits_weights_path`: SoVITS `.pth`
- `bert_base_path`: `chinese-roberta-wwm-ext-large`
- `cnhuhbert_base_path`: `chinese-hubert-base`

测试：

```bash
curl "http://127.0.0.1:9880/tts?text=希儿，今天天气怎么样&text_lang=zh&ref_audio_path=ref.wav&prompt_text=参考文本&prompt_lang=zh"
```

返回 WAV 即可。

## 7. 接入 seele-agest

当前链路：

```text
Android GptSoVitsEngine
  -> 桥接 8088 /tts
  -> p0/tts_server.py (Piper)
```

改成：

```text
Android GptSoVitsEngine
  -> 桥接 8088 /tts
  -> p0/tts_sovits_server.py (FastAPI 包装)
  -> GPT-SoVITS api_v2 9880
```

要点：

- 保持 `/tts?token=...&text=...` 返回 `audio/wav`，App 不改；
- `/health` 在模型未加载时返回 503，让 App 走系统 TTS 回退；
- 保留 Piper 作为 fallback；
- 角色切换时按 `SpineSkin.character` 选择 `.pth/.ckpt`；
- 固定台词（充电、唤醒）可继续用预录 WAV，减少延迟。

## 8. 常见坑

1. **BGM/音效没清干净**：训练出来会带背景噪声。
2. **数据太少**：30 分钟以下容易过拟合，句子一长就崩。
3. **文本标注错**：错一个字，韵律就偏。
4. **两个角色混训**：音色会串，必须分开。
5. **采样率/预训练权重不匹配**：v2 权重配 v2 配置。
6. **云端忘记存盘**：训练完先下载 `.pth/.ckpt`，再关机。
7. **直接拿 GPT-SoVITS 文件改名成 `.onnx`**：不可行；Piper 和 GPT-SoVITS 是两套模型格式。

## 9. 建议执行顺序

1. 先做希儿 45–60 分钟干声，训一版；
2. 接入本地 `/tts`，替换 Piper；
3. 听 20 句测试，确认音色/稳定；
4. 再做爱莉希雅；
5. 最后才考虑 So-VITS-SVC 做翻唱。

版权与授权：游戏角色声线属于原权利方，训练/使用/传播前请自行确认授权范围，不要公开分发模型或合成音频。
