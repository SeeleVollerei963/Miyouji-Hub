# 米游姬 · Android 壳（P1）

> **已构建**：`dist/seele-agest-release-0.5.41.apk`（`assembleRelease` 成功，2026-11-20）
>
> 版本：`0.5.41`（versionCode 149），包名 `com.seele.agest`，minSdk 26 / targetSdk 28 / compileSdk 36。
>
> **横屏版**：`MainActivity` 与 `AvatarActivity` 锁定 `landscape`；左侧竖排导航、中间事件流、右侧希儿。
>
> 这一版：**左上角状态卡右侧收短 1/5**；上一版带来改名“米游姬”、待机语音、菜单命中区加大、本地记忆滚动、待机动作、皮肤/场景面板靠左、圆形头像框、手机图标与温度、更新日志摘要化。

这是 P0 通知链路之后的原生 Android 终端：

- 前台服务，1.2 s 轮询 PC 桥 `/events`
- 事件列表 + 高优先级通知（`task.error` / `task.cancel`）
- 开机自启动
- Kiosk / Device Owner 入口
- 连接设置（桥地址 + Token + DeepSeek Key）
- 截图显示（Coil），空白截图自动跳过

---

## 直接装 APK

```bash
adb install -r android/dist/seele-agest-debug.apk
```

也可以在手机上允许“未知来源”后手动安装。

---

## 构建

1. 安装 [Android Studio](https://developer.android.com/studio)（自带 JDK 17）。
2. `File → Open`，选择本目录 `seele-agest/android`。
3. 等待 Gradle Sync；第一次会下载依赖。
4. 连接 Nova 3e（开启 USB 调试），点 Run，或 `Build → Build APK(s)`。

命令行（如果已配置 SDK；工程尚未带 `gradlew` wrapper，先让 Android Studio 生成，或本机有 `gradle`）：

```bash
cd seele-agest/android
gradle wrapper        # 第一次，生成 gradlew
./gradlew assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

Windows:

```powershell
cd seele-agest\android
gradle wrapper
.\gradlew.bat assembleDebug
adb install -r app\build\outputs\apk\debug\app-debug.apk
```

---

## 首次配置

1. 手机和 PC 同一 Wi-Fi；P0 桥已启动（`p0/start_bridge.bat`）。
2. 打开 App → “连接设置”：
   - 桥地址：`http://192.168.1.13:8088`（按你的 PC IP 改）
   - Token：`seele-p0-9x7k2m`（或你改过的）
3. 保存并重连；右上角显示“已连接”。
4. 点“测试一条龙”，PC 桥会收到 `/mock`，列表出现事件。

> App 默认允许明文 HTTP（局域网），生产版应换 HTTPS 或只允许内网 IP。

---

## Kiosk / 常驻

一次性 Device Owner（会清空设备上的账号/数据，谨慎）：

```bash
adb shell dpm set-device-owner com.seele.agest/.SeeleDeviceAdminReceiver
```

然后打开 App → “锁定终端”。

电池白名单：

```bash
adb shell dumpsys deviceidle whitelist +com.seele.agest
```

如果 Device Owner 失败（提示已有账号），先在设置里退出所有账号/恢复出厂，或先用“屏幕固定”兜底。

---

## Spine 验证

主界面已经内嵌 Spine，不再需要点“看希儿”：

- 上半屏显示 `SeeleSpine01` 的 `1_idle`
- 事件到达时自动切动作 + 说一句（GPT-SoVITS / 系统 TTS 兜底）：
  - `dragon.end` / `domain.reward` → `4_Cheer` + “完成了，辛苦了。”
  - `task.error` / `task.cancel` → `8_CrossArms` + “出错了，要看看吗？”
  - 其他事件 → `3_WaveHands`
- 底部“说话”按钮：GPT-SoVITS 播放“我在。今天想先做哪件事？”，同时 `认真-嘴巴` slot 做 0.12 s 口型开合

`AvatarActivity` 仍保留为全屏验证页，调试时可用。

抓日志：

```bash
adb logcat -s AndroidRuntime:E SeeleAgest:V
```

当前用 `spine-libgdx:4.1.0` 加载 4.1.24 资产；`libgdx.so` 已放进 `app/src/main/jniLibs/arm64-v8a` 与 `armeabi-v7a`（Gradle 的 `gdx-platform` jar 不会自动打包 .so）。  
如果发现贴图黑边/透明异常，是 PMA（预乘 Alpha）适配问题，下一步修 `SkeletonRenderer` 的混合参数。

> 安装时如果遇到 `INSTALL_FAILED_ABORTED: User rejected permissions`：开发者选项里关掉 **“监控 ADB 安装应用”**，或手机弹窗点允许。我联调时已临时关掉，测完可以再打开。

---

## 当前范围

| 已有 | 还没有 |
| --- | --- |
| 前台服务 + 轮询 | 手机端 GPT-SoVITS ONNX（当前走 PC HTTP） |
| 事件列表 / 截图 | 手表 BLE |
| 高优先级通知 | 米游社登录 |
| 开机自启 | 离线桌宠 |
| Kiosk 入口 | 动作状态机的完整打断逻辑 |
| 主界面内嵌 Spine + 事件动作 | |
| 四皮肤切换（愈生佑翎/彼岸双生/彼岸双生·黑希/死生之律者） | |
| PC GPT-SoVITS 零样本希儿声线 | |
| PC faster-whisper 语音输入 | |
| 常用句 + 前缀语音缓存 | |
| 按住说话 | |
| “希儿”唤醒（实验，PC ASR） | |
| AgentEngine + DeepSeek + 6 轮记忆 | |
| 系统 TTS 兜底 + 口型 | |
| 设置页 / 版本 / 法律 / 隐私 / 使用说明 / 更新日志 | |
| 彼岸双生 × 死生之律者 主题 + 彼岸双生·黑希图标 | |
| 左上角三横点菜单 + 主页入口（去掉左侧导航） | |

语音接法、参考音频和启动命令见 [`voice/README.md`](../voice/README.md)。

## AgentEngine

```
AgentEngine
├── MockAgentEngine      未填 Key / 断网兜底，走 LocalAgent
└── DeepSeekAgentEngine  POST https://api.deepseek.com/chat/completions
```

- 设置页新增 **DeepSeek Key**；留空就是 Mock，不会发网络请求
- 已保存的 Key 不回显；留空点保存表示“保持不变”，要换 Key 直接填新的
- Key 只存本机 `SharedPreferences`，不写日志；正式版建议换 `EncryptedSharedPreferences`
- 默认模型 `deepseek-chat`，可在 `Prefs.DEFAULT_AGENT_MODEL` 改
- 每次回复会带最近 5 条 BetterGI 事件作为上下文
- DeepSeek 请求失败自动回退 Mock，不会让对话卡死
- 回复文本继续走 `GptSoVitsEngine`，并映射 `HAPPY / ANNOYED / THINK / SPEAK` 动作
- 已用个人 Key 实测：logcat 出现 `agent source=deepseek:deepseek-chat`，实机截图见 `screenshots/agent_deepseek.png`

## 多轮会话记忆

- `ConversationMemory` 保留最近 **6 轮 / 12 条** user/assistant 消息
- 存在本机 `SharedPreferences` 的 `agent_history_v1`，杀进程/重启后还在
- 每次请求把历史放进 `AgentContext.history`，`DeepSeekAgentEngine` 按顺序拼到 messages 里
- 当前这句用户输入只出现一次：先用旧历史建上下文，回复后再写入 user + assistant
- 设置页点 **清空记忆** 可删掉
- 实机 log 验证：第一轮 `history=0`，第二轮 `history=2`
- Mock 模式下问“刚才说了什么”，也会从历史里找上一句

## 横屏布局

- 最左 **112dp 竖排导航栏**：`SEELE / AGEST` 品牌 + 听我说 / 测试 / 设置，锁定放底部
- 中间 6/11：标题、连接状态、事件列表、对话
- 最右 5/11：Spine 希儿
- 底部按钮已移到左侧竖排导航
- 设置弹窗可滚动，DeepSeek Key 放在最上面
- 左侧细黑边是刘海安全区；要完全贴边可以再关掉安全区，但刘海可能压到角色

实机截图：`screenshots/sidebar.png`、`screenshots/sidebar_event.png`、`screenshots/sidebar_settings.png`。

## 主题与图标

参考两款手机主题的配色，不复制主题包素材：

- 《彼岸双生》：深渊黑 / 夜海军蓝 / 血红 / 冷白
- 《死生之律者》：冰蓝 / 淡紫 / 浅白云雾感
- App 内：深黑蓝渐变底、淡紫品牌、冰蓝描边、血红分隔线与锁定项
- 图标：用户提供的希儿万圣节头像，黑蓝底 + 冰蓝/橙色柔光，含自适应、圆形与 48–192 px 传统图标

参考：

- https://www.bilibili.com/video/BV1ee4y1i7ys
- https://www.bilibili.com/video/BV1yYMBzXEG1

主题配色表与图标预览见 [`theme/README.md`](../theme/README.md)。

实机截图：`screenshots/theme_final.png`、`screenshots/settings_theme_final.png`、`screenshots/home_icon.png`。

## 米游社只读

- 米游社扫码登录，自动保存 Cookie 和 UID/区服
- Cookie 失效时主动通知并唤醒提醒
- 读取每日便笺：树脂、委托、派遣
- 后台每 5 分钟轮询，树脂满生成本地事件
- Cookie 只存本机，不写日志

## 待机 / 唤醒

- 待机：屏幕常亮、18% 亮度、角色循环 idle
- 只响应触屏、唤醒词、后端事件
- 任一触发：全亮、聆听姿态、开启 5 秒录音
- 对话结束 3.5 秒回待机，30 秒兜底

## 离线桌宠 PET

- 菜单 **离线桌宠 · 开** 进入
- 停掉桥轮询、唤醒服务和 DeepSeek 请求
- 只使用本地缓存语音和系统 TTS
- 点角色切换台词和 Spine 动作
- 再点一次菜单项恢复在线模式

## 左上角菜单

左上角固定一个贴边三横点（无悬浮底），点击直接展开紧凑面板；左侧竖排导航已移除：

- 顶部：圆形头像 + “希儿” + “希儿 Agest · 本地终端” + **主页 ›**
- 分割线下方：听我说（录音 5 秒）、测试事件、连接设置、当前皮肤、唤醒、清空记忆、使用说明、法律与版权、隐私说明、更新日志、锁定终端
- 当前皮肤行高亮
- 底部分割线下方固定版本号，可点开更新日志
- 点击三横点开/关；点击面板外部关闭
- 出现动画：淡入 + 轻微下移；行区域可滚动，头像/主页/版本固定

主页入口是本地个人主页弹窗，含头像、角色、版本和“使用说明”。

实机截图：`screenshots/menu_left_main.png`、`screenshots/menu_left2.png`。

## 设置 / 版本 / 法律

设置页改成自定义深色面板，分两列：

- **连接**：桥地址、Token
- **DeepSeek Agent**：API Key（不回显，留空保持）
- **对话**：清空记忆
- **关于**：版本、使用说明、法律与版权、隐私说明、更新日志

版本来自 Gradle `BuildConfig`：

```kotlin
versionCode = 37
versionName = "0.4.30"
buildConfigField("String", "BUILD_DATE", "\"$buildDate\"")
```

升级 `versionName` 后，侧边栏和设置页会自动显示新版本；更新日志在 `assets/docs/CHANGELOG.md` 手动维护。

文档位置：

- `assets/docs/HELP.md`
- `assets/docs/LEGAL.md`
- `assets/docs/PRIVACY.md`
- `assets/docs/CHANGELOG.md`

仓库根目录也复制了同名 Markdown，方便直接阅读。

实机截图：`screenshots/settings_theme_final.png`、`screenshots/legal3.png`。



1. **按住**左侧导航的 **“听我说”**
2. 松手结束，最长录 15 秒，16 kHz WAV
3. `POST /asr` 到 P0 桥，桥转发给 PC 的 `faster-whisper small`
4. `tvDialog` 显示“你：…”和“希儿：…”
5. 回复走 `GptSoVitsEngine` 播放，同时 Spine 嘴巴开合

## 常用句语音缓存

这些句子已预生成到 `app/src/main/assets/voice/`，直接本地播放，不再等 10 秒：

- 我在。今天想先做哪件事？
- 完成了，辛苦了。
- 出错了，要看看吗？
- 没听清，再说一次？
- 好，先停下。
- 那就休息一下吧，我守着你。
- 先挑一件最想做的，我陪你。
- 收到，一条龙。BetterGI 控制接口还没接，我先记下。

DeepSeek 的自由回复仍然走 HTTP 合成；下一步可以按回复前缀做更多缓存。

## 四皮肤切换

- 左侧导航 **皮肤** → 选择：
  - 愈生佑翎（`SeeleSpine01`）
  - 彼岸双生·白希（`SeeleSpine02`）
  - 彼岸双生·黑希（`SeeleSpine03`）
  - 死生之律者（`SeeleSpine04`）
- 选择结果存 `Prefs.skinIndex`，重启后保持
- 切换在 GL 线程里重建 `SpineBundle`，旧 bundle 立即 `dispose`
- 动画名做了安全判断；某个皮肤缺 `8_CrossArms` 等动作时自动回 idle
- **尺寸统一**（0.4.3）：
  - 在空闲姿态下取头骨/刘海骨骼最高点到脚骨的距离，而不是整张包围盒
  - 按这个身高自动算 scale，发饰/飘带/镰刀不会把本体压小
  - 四皮肤再各加轻量 `fitFactor`（1.00 / 0.97 / 0.96 / 0.87）做视觉校准
  - 目标身高 `VIEW_H * 0.82`，脚底留 36 单位，避免贴边裁切\n  - 水平中心用头部骨骼 x，避免 04 左侧花枝把本体拉偏\n  - 背景、头像区、事件卡片统一为 panel2 → panel 渐变\n  - GL 层单独绘制同款渐变，右侧不再出现纯黑块\n  - 开启刘海短边布局，去掉左右黑边留白

尺寸对比：`screenshots/size_compare.png`。  
实机截图：`screenshots/skin2.png`、`screenshots/skin3.png`、`screenshots/skin4c.png`、`screenshots/skin_picker.png`。

## 唤醒“希儿”（实验）

- 左侧导航 **唤醒:关** → **唤醒:开**
- 前台服务每 3 秒录一小段，音量过阈值才送 PC ASR
- ASR 文本包含 `希儿 / 希尔 / 西尔 / 昔儿 / seele` 就拉起主界面，并播放缓存的“我在。今天想先做哪件事？”
- 按住说话时会先停掉唤醒服务，避免抢麦克风；说完再自动恢复
- 这是 **PC ASR 唤醒**，不是离线 KWS：PC/桥/ASR 任一断开就失效，且持续录音会增加耗电
- 下一步可换 Vosk / sherpa-onnx 做本地唤醒

验证时 logcat 出现：

```text
wake heard: ...希儿...
tts cache hit: 我在。今天想先做哪件事？ -> voice/line_greet.wav
```

## 前缀语音缓存

除了精确匹配，`GptSoVitsEngine` 还按前缀命中：

| 前缀 | 缓存 |
| --- | --- |
| 完成了 | `voice/line_done.wav` |
| 出错了 | `voice/line_error.wav` |
| 没听清 | `voice/line_repeat.wav` |
| 好，先停下 | `voice/line_stop.wav` |
| 那就休息 | `voice/line_rest.wav` |
| 先挑一件 | `voice/line_choose.wav` |
| 收到，一条龙 | `voice/line_dragon.wav` |
| 我在 | `voice/line_greet.wav` |

DeepSeek 回复只要以这些词开头，就直接播缓存句，避免 10 秒合成等待；完整文字仍显示在 `tvDialog`。

---

## 文件

```text
app/src/main/java/com/seele/agest/
├── MainActivity.kt              终端 UI + 设置 + Kiosk
├── AssistantService.kt          前台服务 + 轮询
├── BridgeClient.kt              /health /events /mock
├── EventRepository.kt           进程内事件流
├── EventAdapter.kt              列表 + 截图
├── NotificationHelper.kt        通知渠道
├── Prefs.kt                     地址/Token/lastId
├── BootReceiver.kt              开机自启
└── SeeleDeviceAdminReceiver.kt  Device Owner
```





