# 1.12.56 – 1.12.66（2026-12-11 ~ 12-12，Android 收口）

| 版本 | code | 时间 | 变更 | SHA-256 |
|---|---|---|---|---|
| 1.12.55 | 1160 | 12-11 16:36 | 更新页「检查更新 / 下载最新版」双按钮 + 状态行；更新日志页去内部滚动条 | `03998d6f…` |
| 1.12.58 | 1163 | 12-11 19:5x | 更新页顶栏吸附、内容不再压住标题；错误文案落在按钮下方 | `54853e1d…` |
| 1.12.60 | 1165 | 12-11 20:1x | 中枢 hello 下发 `app{latest,min}`，手机更新检查失败时回退中枢版本（首次接入） | `57dd6d61…` |
| 1.12.61 | 1166 | 12-11 20:55 | 回退逻辑修正 + 状态行标注「（来自中枢）」；实测 GitHub 不可达时显示「已是最新版本 · 1.12.61（来自中枢）」 | `17a1fcaf…` |
| 1.12.62 | 1167 | 12-11 21:0x | 更新页彻底去掉右侧滚动条（ScrollView 不显示 bar） | `2b873590…` |
| 1.12.63 | 1168 | 12-11 21:26 | 黑希关怀句 `gen_400..403` 用黑希 SoVITS 模型重录（原 edge-tts 音色不符） | `95f9c630…` |
| 1.12.64 | 1169 | 12-12 15:11 | 白希/爱莉希雅关怀句各自 SoVITS 重录；新增 `voice/tools/regen_care_sovits.py`；`tools/gen_care_lines.py` 降级为 DEPRECATED | `5ceee233…` |
| 1.12.65 | 1170 | 12-12 18:1x | （内部构建，未归档）会话等待改为 30s 建连超时 + 2s 巡检 + 45s 无下行看门狗；增加 20s 应用层 ping | — |
| 1.12.66 | 1171 | 12-12 18:30 | 断连修复完成：叠加 `registerDefaultNetworkCallback` + `hubWake` 通道，网络恢复 150ms 内重连 | `45218007…` |

## 0.4.66（2026-12-12 18:55）P2 收尾：性能采样节流 + 托盘状态 + 日志入口

- **P2-④ 富文本/刷新耗时**：无头基准（60 次 `_refresh`/`_update_perf`，offscreen）显示
  `_update_perf` **14.3ms → 0.41ms**（38x），`_refresh` **7.3ms → 4.8ms**。做法：
  1. `psutil.num_threads()/num_handles()` 与日志目录体积在 Windows 上要枚举全系统进程/目录（单次 ≈10ms），改为 **10 秒节流重采样 + 缓存**；
  2. `_set_state()` 的 `setStyleSheet` 增加脏检查（状态未变直接返回），避免每次 refresh 触发整棵控件 polish；
  3. 新增 `_stext()`：`setText` 前比较，文本没变不重排。
- **P2-⑤ 托盘状态点/悬停**：状态点三态——绿（手机在线）/ 黄（米游社冷却）/ 灰（等待连接），悬停提示追加「米游社冷却中：MM:SS 后重试」，并保留 版本/手机/米游社/星铁/运行时长。无头单测 9/9 PASS（三个状态点取色、tooltip 内容、state 计算）。
- **设置页「日志目录」入口**：确认已有（点「打开」调 `sysmod.log_dir()` → explorer），本轮补截图存证 `tools/shots/p2_0.4.66.png`。
- 归档：`F:\SeeleAgest\apk-snapshots\pc-hub\MiyoujiHub.Install.0.4.66.exe`（122,330,624 B，SHA-256 `D536ACA9…7DA1` 为安装包；payload exe `7AE400D8…`）。
- 已知：设置页在 1080 宽窗口下右侧按钮仍会被裁掉（PrintWindow 取证同样可见），属布局最小宽度问题，未在本轮范围。

## 1.12.66（1171，2026-12-12 18:30 +08，lead）
- 类型：修复（补丁级）
- 变更：`AssistantService.runHubSession` 不再无限等 `done.await()`（原上限 6h）；改为「30s 建连超时 → 每 2s 巡检 → 45s 无下行看门狗 → 主动 close 重连」，与 `HubRuntime.connected` 解耦；`statusJob` 循环去掉 `connected` 条件；新增应用层 `{"type":"ping"}`（20s）与 `ConnectivityManager.registerDefaultNetworkCallback`（`hubWake` 立即打断退避）。
- 根因：socket 半开且 OkHttp 回调不触发时 `done` 永不 complete；同时看门狗因 `connected=false` 提前退出。夜间表现为断连 2h+ 不恢复。
- 验证（中枢 8088 / ANE-AL00）：Wi-Fi 断 → `hub fail ConnectException`（3s）；Wi-Fi 恢复 → `network available，触发立即重连` → `ws open` 150ms；熄屏 3 分钟无需唤醒自动重连（`18:23:04`）；事件落卡正常。
- 灰度：全量（自用机）。
- 回滚预案：`latestVersion` 指回 1.12.64（1169）。
- 归档：`F:\SeeleAgest\apk-snapshots\1.12.66(1171)`。
- 已知遗留（PC 侧，不归本会话）：中枢 `/health` 的 `clients` 按设备名登记，旧连接关闭会把同名新连接一起删掉，出现「手机显示已连接、PC 显示 0 台」。
- 负责人：lead

### 1.12.58 (1163) · 2026-12-11
- 更新日志页美化：顶部版本卡（图标/当前版本/已安装）+「检查更新」「下载最新版」；版本条目卡片化（UI 徽标 + 要点列表 + 最新标签）；滚动时标题栏浮起遮住溢出正文。
## 0.4.65（2026-12-11 22:50）PC 正式候选：启动收口

- **启动耗时收口**：0.4.56–0.4.64 连续回归定位到 3 个真实阻塞点并全部修掉：
  1. 远端最低手机版本同步请求（GitHub 慢时卡 10s+）→ 移到后台线程 `hub-minphone`；
  2. PyInstaller 在「多线程已启动后主线程再 import PySide6」时的导入锁卡死 → 启动早期预热 `app.tray/app.ui_main`；
  3. 轮询线程 + GPU 偏好注册挪到首屏可见之后（`_start_pollers_and_gpu`）。
- **回归修复**：0.4.62/0.4.63 因缩进改动引入 `NameError: app`、0.4.64 引入 `NameError: splash`；现于 main 作用域显式占位（`app = _qt_app`、`splash = None`）。
- **实测**：`tools/boot_stability.ps1 -Count 6` → **6/6 OK，均值 7.23s（4.39–12.45s）**，CSV `soak/boot-stability-0.4.65.csv`；对比 0.4.57 的 0/3、0.4.64 的 4/6（均值 21.6s）。
- **天气改由手机端本地获取**：PC 不再拉取 MSN 天气、不再 `push_weather`（用户 2026-12-11 决定），日志改为「天气：由手机端本地获取（PC 端不拉取）」。
- **端口占用体验**：检测到 8088 被自家中枢占用（/health 有 ok/clients）时安静退出，不再弹「Web端口已被占用」模态框。
- 归档：`F:\SeeleAgest\apk-snapshots\pc-hub\MiyoujiHub.Install.0.4.65.exe`（122,330,624 B，SHA-256 `7842EC3D…AA18`）。
- 版本策略：0.4.56–0.4.64 为内部回归构建、未对外发布；0.4.63 在 GitHub 标 `prerelease`，0.4.65 为正式版。

## 1.12.6 / 1111 — 2026-12-10 22:35（二级页 overlay 重构）
- 类型：修复（补丁级）
- 变更：`ToolboxUi.dialog()` 全部改为 `ToolboxUi.PageOverlay`（Activity 内 overlay，挂 decorView，按 displayCutout 反向平移），工具箱 1→5 级不再经过 Dialog 窗口；`MainActivity.onBackPressed()` 优先关闭最上层 overlay 并支持子页回退；皮肤选择页上移（topMargin 12dp、高度 92%）。
- 验证：`assembleRelease` 通过，Nova 3e 实机截图 `.shots/ov6.png`（工具箱）、`.shots/ov7.png`（今日陪伴）、`.shots/pa.png`（返回工具箱）、`.shots/sk3.png`（皮肤页上移）。
- 归档：`F:\SeeleAgest\apk-snapshots\1.12.6(1111)\app-release-1.12.6-1111.apk`，SHA-256 `034033DFE9E35EF0BC6638C71EE27B46258A139FCA4568769E77BA50D1F8F6DA`。
- 回滚预案：`latestVersion` 指回 1.12.5（1110）。
- 负责人：lead
## 1.12.5 (1110) · 2026-12-10

- 变更：二级页尺寸回退到 1.11.1（皮肤选择器卡片宽 45%、场景页内边距 18/12/18/14）；`ToolboxUi.dialog()` 对对话框窗口强制沉浸式，消除对话框弹出时的顶部状态栏黑带。
- 已知遗留：横屏左侧 90px 系统挖孔保留区仍表现为暗色列（`mAppBounds` 从 x=90 起），后续要么让面板背景铺到物理边缘，要么把二级页改成 Activity 内 overlay。
- 灰度：Q3 验证机 + Nova 3e 本机安装验证；回滚：`latestVersion` 指回 1.12.4。
- 归档：`F:\SeeleAgest\apk-snapshots\seele-agest-1.12.5-1110-20261210_2210.apk`（SHA-256 `8861A0DF6350CA4C70EEDD647A6170385A49D117A4A9B72DE9C7361E797A6762`）。
## Android 1.12.4 / 1109 — 2026-12-10 03:41

- 类型：补丁（首帧黑边）
- 用户反馈：二级页「打开瞬间闪」黑边。
- 根因：所有 `Dialog` 都是 `show()` 之后在 `setOnShowListener` 里才把 window 背景改透明；`show()` 到首次绘制之间窗口仍用主题默认深色底，于是首帧露黑（面板只占屏幕一部分时表现为四周/边缘黑条）。
- 修复：在 `show()` 之前就把窗口底板设成透明。
  - `MainActivity.kt` 新增 `seeleDialog()`（`Dialog(this).apply { window?.setBackgroundDrawableResource(android.R.color.transparent) }`），把 21 处 `Dialog(this)` 构造全部替换（其中 4 处 `android.app.Dialog(this)` 需保留全限定名）。
  - `ToolboxUi.kt` 的 `dialog()`、`MainActivity.showSceneDialog()`、本地记忆弹窗：透明底板与 dim 从 `setOnShowListener` 移到 `show()` 前的 `runCatching` 块。
  - 工具箱 dim 改为 0 → 0.5 的 180ms `ValueAnimator` 淡入，消除「暗场突然出现」的突兀感。
- 验证（Nova 3e，1.12.4/1109）：工具箱 `.shots/r1.png`、场景 `.shots/r2.png` 渲染正常，无窗口底/边框异常。
- 归档：`F:\SeeleAgest\apk-snapshots\seele-agest-1.12.4-noblackflash-1cf4370d.apk`，SHA-256 `1CF4370D79C12349B122CFB79EEF58EB297BC32C4F180BD5915B80C86AE6BF63`，manifest `MANIFEST-1.12.4-noblackflash.json`。
- 回滚：`latestVersion` 指回 1.12.3/1108。

## Android 1.12.3 / 1108 — 2026-12-10 03:31

- 类型：补丁（UI 回退 + 统一样式）
- 回退：撤销 1.12.1 的「二级页铺满屏宽」，工具箱 / 设置 / 本地记忆 / 皮肤选择器恢复原来的居中卡片（720dp 或 86%/88% 宽、居中/左上），内边距恢复 20/16/20/18、18/14/18/12、14/12/12/12。
- 保留（不回退）：沉浸式 `LAYOUT_FULLSCREEN|LAYOUT_HIDE_NAVIGATION` 与 `resetRootGeometry()`，它们解决的是退出二级页后整屏 (90,90) 偏移，与铺满无关。
- 修「闪黑边」根因：`fitTheme(window)` 原来把对话框窗口设成 `layoutInDisplayCutoutMode = 1`（NEVER）且 systemUiVisibility 缺 LAYOUT 标志，导致对话框窗口在横屏挖孔机上整体内缩，贴边瞬间露出黑色条；改为 `SHORT_EDGES` 并补 `LAYOUT_FULLSCREEN|LAYOUT_HIDE_NAVIGATION`。
- 场景弹窗统一：`showSceneDialog()` 由 `CyberPanelDrawable` 换成 `HoloMemoryPanelDrawable`，窗口透明 + dim 0.5f，卡片改用 `Theme.cardBg / navSel / accent / cardStroke / soft / divider`，与工具箱、本地记忆同风格。
- 验证（Nova 3e，1.12.3/1108）：抽屉仍贴顶贴左、右缘两个圆角有粉色微光；工具箱恢复居中卡片（`.shots/q2.png`）；场景弹窗全息底板 + 主题色卡片（`.shots/q9.png`）。
- 归档：`F:\SeeleAgest\apk-snapshots\seele-agest-1.12.3-restorecards-fe103a05.apk`，SHA-256 `FE103A0580EEBFD1F47F8B2B31478CF4629232F81DBFAC86F67FE0A7D04812BB`，manifest `MANIFEST-1.12.3-restorecards.json`。
- 回滚：`latestVersion` 指回 1.12.2/1107（`seele-agest-1.12.2-drawerflush-622c3278.apk`）。

## Android 1.12.2 / 1107 — 2026-12-10 03:22

- 类型：补丁（UI 视觉）
- 变更：
  - 抽屉面板真正贴屏幕顶/左：`activity_main.xml` 根布局带 `fitsSystemWindows="true"`（内边距=刘海/系统栏），把 overlay 反向平移并放大到整屏（`overlay.translationX/Y = -root.paddingLeft/Top`，`lp.width/height += padding`）。
  - 顶部头部行 48dp → 44dp、`paddingTop` 2dp → 0dp，面板内上边距 6dp → 2dp，头像/标题上提。
  - `HoloMemoryPanelDrawable.rightEdgeGlow` 改为沿右侧圆角描边（clip 到右侧 1.8×圆角），右上/右下两个圆弧一起发光，三层柔光（7dp/3.2dp/1.1dp）。
- 验证（Nova 3e，1.12.2/1107）：抽屉面板 y=0、x=0；右上/右下圆角均见粉色微光（`.shots/corner-tr2.png` / `corner-br2.png`）；关闭后首页标题 bounds 仍为 `[198,47][370,162]`。
- 构建：`$env:JAVA_HOME='D:\android\androidsteudio\jbr'; .tools\gradle-8.7\bin\gradle.bat -p seele-agest\android assembleRelease`；APK 119.6 MB。
- 归档：`F:\SeeleAgest\apk-snapshots\seele-agest-1.12.2-drawerflush-622c3278.apk`，SHA-256 `622C32789FC66D603879C9EE1B367607A2BD2A4DD01A7D5667E837EF397B5E36`，manifest `MANIFEST-1.12.2-drawerflush.json`。
- 回滚：`latestVersion` 指回 1.12.1/1106（`seele-agest-1.12.1-fullbleed-537c5304.apk`）。

# 发布记录

> 更早的历史条目（Android 1.9.4/1.9.5 迭代、旧版本表）已归档到 `docs/HISTORY_RELEASES.md`；本文件只保留最近版本。

## Android 1.12.1 / 1106 — 2026-12-10 03:09
- 类型：补丁（布局） · versionCode 1106 · 生命周期：内部灰度（仅验收机）
- 需求：用户 02:50 反馈「进入所有二级卡片左侧留白黑边」「退出二级卡片主屏幕有概率向右下移动」，并给出 PySide6 风格的排查建议（背景铺满内容缩进、退出时强制复位 margin / 动画）。
- 根因 A（左侧黑边）：工具箱页面是 `AlertDialog`，窗口宽度被限制为 `min(720dp, 86% 屏宽)` 且用 `Gravity.CENTER`；设置页/本地记忆/皮肤页也是 86%~88% 居中的面板，左右自然留出背景条，看起来就是黑边。
- 根因 B（向右下偏移）：`enterFullImmersive()` 里 `window.decorView.systemUiVisibility = LAYOUT_STABLE|FULLSCREEN|HIDE_NAVIGATION|IMMERSIVE_STICKY` **覆盖**掉了 `WindowCompat.setDecorFitsSystemWindows(window,false)` 写入的 `LAYOUT_FULLSCREEN|LAYOUT_HIDE_NAVIGATION`。窗口重新按系统栏内缩，decor 加了 (90,90) padding；`dumpsys`/日志实测 root 的 `getLocationOnScreen()` 从 (0,0) 变成 (90,90)，正好是一个状态栏高度（90px）。
- 修复 A：`ToolboxUi.dialog()` 宽度改为整屏宽、`Gravity.START|TOP`，`root` 内边距 26dp/26dp/16dp；`showSettings` / `showLocalMemoryDialog` / 皮肤选择器改 `FrameLayout.LayoutParams(-1, -1)` 或整宽 + TOP，左右 `leftMargin=0`。事件卡与卡片内容不变。
- 修复 B：沉浸式 flags 补回 `SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN` 与 `SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION`；新增 `MainActivity.resetRootGeometry()`（清零 root/contentPanel 的 translationX/Y、重放 `applyImmersive()`、重新 `requestApplyInsets`），在 `onResume`、`dismissSettings`、`dismissSkinPicker`、`dismissMenu`（动画后 210ms）、`ToolboxUi` 对话框 dismiss 时调用。
- 验证（Nova 3e 实机，1.12.1/1106）：工具箱页背景贴到 x=0（`.shots/w1.png`），设置页同样贴边（`.shots/w2.png`）；连续 3 次「打开设置 → 返回」，首页标题 bounds 恒为 `[198,47][370,162]`，此前会变成 `[288,137][460,252]`（+90,+90）。
- 构建：`JAVA_HOME=D:\android\androidsteudio\jbr` + `.tools\gradle-8.7\bin\gradle.bat -p seele-agest\android assembleRelease`。
- 归档：`F:\SeeleAgest\apk-snapshots\seele-agest-1.12.1-fullbleed-537c5304.apk`（125,362,778 B，SHA-256 `537C5304E708ACDB6CDEB3EC0E425003347A8420A3F6F2B58AC2F738D52FA389`）+ `MANIFEST-1.12.1-fullbleed-537c5304.json`，`icacls /deny Yang\Yang:(WD,AD)`。
- 回滚：`latestVersion` 指回 1.11.1；布局改动集中在 `ToolboxUi.dialog()`、`showSettings`、`showLocalMemoryDialog`、皮肤选择器与 `enterFullImmersive`，可单独 revert。
## Android 1.11.1 / 1104 — 2026-12-10 02:47
- 类型：补丁（修复皮肤切换 + 事件卡随角色换色） · versionCode 1104 · 生命周期：内部灰度（仅验收机）
- 根因（皮肤切换不了）：`MainActivity.onCreate` 的星铁模式分支 `if (!cur.assetBase.startsWith("star_")) prefs.skinIndex = 10`。`SpineSkins.all` 只有 0..9（assets 里也没有任何 `star_*`），索引 10 越界后 `byIndex(10)` 回落 `all[0]`，任何皮肤点选都被重置成「愈生佑翎」，表现为「希儿皮肤切换不了」。
- 修复：
  - 删除该强制重置分支，星铁模式下也按所选皮肤设置 `Theme.character`；删除 `fitSpine()` 里 `skinIndex == 10` 的死分支。
  - `SpineSkins.normalize(index)` + `onCreate` 中 `prefs.skinIndex = SpineSkins.normalize(prefs.skinIndex)`，兼容旧安装残留的 10。
  - 新增 `EventCardDrawable`（`android/app/src/main/java/com/seele/agest/EventCardDrawable.kt`）：圆角 16dp、半透明渐变毛玻璃、顶部高光、1dp 描边 + 3.4dp 柔光，随 `Theme.character` 走希儿（深蓝填充 `0xB32B3B5E→0x9E22304D`、蓝青描边 `0x8C8FD6FF`、柔光 `0x2E7CC8FF`）或爱莉希雅（深紫填充、粉色描边/柔光）。`EventAdapter.VH.bind()` 首行 `binding.root.background = EventCardDrawable.of(Theme.character)`。
  - 坑：`elysia` 必须声明在 Paint 之前求值，否则 Kotlin 属性初始化顺序让它恒为 false，卡片永远是蓝的（1.11.0 首发即此问题，1.11.1 修正）；`0x9E…`/`0x4D…` 这类颜色字面量在 Kotlin 里要 `.toInt()`。
- 构建：`assembleRelease` 通过；APK 125,362,778 B，SHA-256 `1308A3F240B913486D5C8B5FC14663B16270C210E35BA206CE234198BDE15702`。
- 验证（Q3 真机 8GP7N18627002566，`versionName=1.11.1`）：
  - 抽屉→角色与外观→皮肤：爱莉希雅「女仆皮肤」→ 希儿「彼岸双生·白希」→ 爱莉希雅「嗨♪爱愿妖精」→ 再回「彼岸双生·白希」，模型/背景/「使用中」标注都随之切换，重启后保持。
  - 事件卡：希儿皮肤下为蓝青描边 + 深蓝毛玻璃；爱莉希雅皮肤下为粉色描边 + 深紫毛玻璃。
- 归档：`F:\SeeleAgest\apk-snapshots\seele-agest-1.11.1-skinandcard-1308a3f2.apk` + `MANIFEST-1.11.1-skinandcard-1308a3f2.json`（`icacls /deny Yang\Yang:(WD,AD)`）。
- 回滚：`adb install -r` 回 1.11.0/1103（不降 versionCode 时需先卸载，或用 latestVersion 配置回滚）。
- 负责人：lead
## Android 1.10.2 / 1102 — 2026-12-10
- 类型：补丁（中枢离线重连退避，止住「正在重连（第 N 次）」刷屏） · versionCode 1102 · 生命周期：内部灰度（仅验收机）
- 变更（`AssistantService.kt` / `HubClient.kt` / `MainActivity.kt`）：
  - `hubLoop()` 重写：失败退避 2/5/10/20/30s；连续失败 ≥3 次进入 `HubRuntime.offlineMode`，之后只在每 3 次尝试时广播发现一次，且发现窗口 6s→3s（省电）。
  - `HubRuntime` 新增 `offlineMode`、`nextRetryAt`、`retryDelaySec`；`onOpen()` 与手动「重新发现」都会复位。
  - 横幅文案：<3 次仍显示「中枢离线 · 正在重连（第 N 次）」；≥3 次改为「离线模式 · 请检查电脑端中枢是否已启动（每 30 秒自动重试）」，且只在文案变化时 setText，避免每秒重排造成闪烁观感。
- 实测：断 Wi-Fi 后 t+14s 显示「第 2 次」，重连节奏由原来的 ~1.2s/次变为 2→5→10→20→30s；Wi-Fi 恢复后自动回到「中枢 · 已连接」。
- 构建：`assembleRelease` 通过；APK 125,362,782 B，SHA-256 `0AA05939…`；归档 `F:\SeeleAgest\apk-snapshots\seele-agest-1.10.2-offline-0aa05939.apk`（写入保护 `icacls /deny Yang\Yang:(WD,AD)`）。
- 验证（未闭环）：本机 USB 被并发会话占走后 `adb devices` 显示 device offline，1.10.2 未能在 Q3 复装截图；1.10.1/1101 已由并发会话装过并验证。
- 回滚：`adb install -r` 回 1.10.0/1100（`seele-agest-1.10.0-drawer-bf107dc4.apk`）。
- 负责人：lead
## 1.10.1 / 1101 — 2026-12-10
- 类型：补丁（星铁播报回退 + 中枢离线模式）
- versionCode：1101 · 生命周期：已构建归档（两台会话各出一版，最终以 offline 版为准）
- 变更：
  - 星铁播报缺台词时回退通用句：`StandbyVoiceBank.playAny()` 逐条尝试，`AssistantService.starrailSpeak` 回退到 `standby_095`（elysia）/`standby_149`（seele）；commit `ba2d2e6`。
  - 中枢离线模式（并发会话）：连续失败 ≥3 次进入 offline（慢速 30s 重试、省电广播发现、横幅只改一次避免闪烁）+ 退避 1/2/5/10/20/30s；涉及 `AssistantService.kt`、`HubClient.kt`、`MainActivity.kt`。
- 构建（本会话，干净 worktree + 补拷 61MB voice assets）：125,362,782 B，SHA-256 `7029CBF97716D289FCE9CF0A6C21F9707F448B167D5860632DA1FBCF18B0671B`；归档后因与并发会话产物重复、且保留上限 10 个，已删除该副本。
- 构建（并发会话，含离线模式 WIP）：`seele-agest-1.10.1-offline-4a8c3585.apk`，125,362,782 B，SHA-256 `4A8C3585…`（归档保留，作为 1.10.1 最终产物）。
- 构建坑：干净 worktree 里 `keystore.properties`、`android/keystore/seele-release.jks`、`app/src/main/assets`（voice 包，61MB，未入 git）都是本地文件，必须从主工作区拷入，否则报 `SigningConfig "release" is missing required property "storeFile"` 或 APK 缩水到 88MB。
- 验证（未闭环）：安装后 `/health` 报 `phone.app_version=1.10.1 code=1101`；随后 USB 掉线（`adb devices` 空），完整 125MB 包未能在 Q3 复验、截图未取。待设备插回后补装补验。

## v0.4.36 (187) — 2026-12-11

**DS 签名收敛 + 防封控策略 + 中枢 ID 防串台 + 隐私小字**（按用户规格实现）

| 规格项 | 落点 | 验证 |
|---|---|---|
| ① DS 签名部署在 `task_miyoushe.py`，salt / app_version 写 config.json，暗改只改配置 | 新增 `pc-hub/app/miyoushe_ds.py`（单一实现：`salt_of` / `ds_salt_of` / `app_version_of` / `ds_sign` / `ds_header`），`app/task_miyoushe.py` re-export；`GenshinPoller` 的 `_make_ds/_salt/_app_version/_ds` 全部委托；config 新增 `miyoushe_salt` / `miyoushe_ds_salt` / `miyoushe_app_version` | 自测 `test_ds`：配置覆盖生效、salt 影响签名摘要 |
| ② 15 分钟 ±60 秒抖动 | `interval()` 改 `miyoushe_jitter_sec`（默认 60，`random.uniform(-N, +N)`） | 200 次采样区间 840–960 秒 |
| ③ 1034 立刻暂停 10 分钟，UI 倒计时，期间不发请求 | `_cooldown_seconds()`：`miyoushe_cooldown_sec`（默认 600），连续触发 10/20/30 分钟封顶；冷却期间 `_tick_once` 直接返回；`_update_cooldown_ui` 已有倒计时 | 自测 600/1200/1800 |
| ④ -100 Cookie 失效 → WebSocket 通知手机弹「请重新绑定」 | `GenshinPoller._notify_expired()`（置 `miyoushe_expired`、落盘、`on_expired` 回调），`main.py` 注入 `hub.broadcast({"type":"miyoushe_expired"})`；Android `AssistantService` 新增 `miyoushe_expired` 分支 → `NotificationHelper.showMihoyoExpired` | 自测：on_expired 被调用、标记置位；成功刷新后清除 |
| ⑥ Webhook 保持 127.0.0.1；UDP 广播加中枢 ID，手机只认已绑定 ID | `udp_broadcast.payload()` → `MIYOUJI_HUB:IP:端口:Token:中枢ID`（config `hub_id` 首次自动生成）；`HubDiscovery`/`HubEndpoint` 解析第 5 段；`Prefs.hubId` 记住；发现结果与已存 ID 不一致时忽略（日志「忽略其他中枢」） | 抓到广播 `MIYOUJI_HUB:192.168.1.10:52814:0D4304:HUB0B9166`；手机 logcat `hub discovered … id=HUB0B9166` 并连上 |
| ⑦ 隐私小字：Cookie+UID 仅本机、DPAPI、绝不上传 | 账号页说明改「Cookie 与 UID 仅存本机：Windows DPAPI 加密落盘，绝不上传任何服务器；不写日志，config.json 中只有密文。」 | 截图 `tools/shots/privacy_0.4.36.png` |

配套：Android 1.12.13(1118) 带 hub-id 解析与 -100 通知（APK `DEB27134…CC8A`，装机验证 `clients=1`）。

**未完成/注意**：DS 线上验证受阻——当前 `config.json` 里的米游社 Cookie 已失效（`fetch_daily_note` 返回 10001 Please login），需用户重新粘贴 Cookie 后再验 1034/-100 实链路；`hub_id` 目前只在内存生成，等下一次配置保存才落盘。

- 观察期发现：还有一个 **2026-12-10 19:49 启动的旧采样器** 在跑（9 列旧格式），它和本轮新采样器同时写 `soak/bridge-rate-*.csv`，把 CSV 列搞混。已结束旧进程；`tools/sampler.ps1` 改成严格按 `soak_report.py` 的 9 列 schema 写（`ts,clients,rss_mb,cpu_pct,threads,queue,phone,version,miyoushe`），并与 `/health` 实时值逐列核对一致；混入的 10 行旧格式已剔除（保留 111 行）。
> 说明：0.4.43 / 0.4.44 为中间构建，未单独发布（被 0.4.45 取代），仅本地留档。

## 0.4.55（2026-12-11 17:33，构建 206）
- 启动链路：页面懒加载（概览先建，其余导航时建）、Qt 预取防卡死、启动里程碑日志（构建开始/完成/show）。
- 启动回归：`pc-hub/tools/boot_stability.ps1`（UTF-8 BOM + 时间戳判据 + 共享读）实测 **20/20 OK**，冷启动 9.76–13.29s（均值 11.15s，PySide6 首次导入占大头）。
- M4 性能自检：新增「内存 · 线程趋势」行（近 4 分钟、每 2 秒采样，峰值/均值）；托盘悬停信息含版本/手机/米游社/星铁/运行时长。
- 设置页「日志目录」直达；更新检查失败重试 3 次；启动 6s 后台预取 update（点「检查更新」立即出结果，不再等 2.5 分钟）。
- 自启项迁移：`MiyoujiHub` → `米游姬`（旧值自动迁移并删除）。
- 显示名统一「米游姬」（0.4.52 起）。

## 0.4.54（2026-12-11 17:30，构建 205）
- 页面懒加载 + 启动打点；自启迁移；日志目录入口；更新重试；后台预取。
- 6 次启动回归受「另一实例占单实例名」干扰，最终以 0.4.55 的 20 次回归为准。

## 0.4.53 (204) · 2026-12-11 17:05 品牌名统一「米游姬」+ 启动打点
- 显示名：窗口标题、横幅、页脚、更新弹窗、托盘通知、诊断报告头全部改为「米游姬」；exe 名 `MiyoujiHub.exe`、单实例名 `MiyoujiHub-<user>` 不变。
- 安装面：开始菜单 `米游姬\米游姬.lnk`；卸载项 DisplayName=米游姬（HKCU）。
- 新增 `_boot_mark` 分段打点（概览/账号/设置/星铁 + 星铁卡片/滚动容器 + 账号页内 3 点）。
- 构建：`MiyoujiHub.Install.0.4.53.exe` 122,320,896 B，SHA-256 `70BD50BFD6375670DC00CF9F6094B45837804721DDDD2FF5BC5095BF6D9B94FC`；发布 GitHub v0.4.53。

## 0.4.52 (203) · 2026-12-11 16:48 启动卡死根因修复
- 根因：天气线程运行期 `from . import weather` → shiboken 非主线程首次 import 走 `inspect.getsource/linecache`（持 import lock 做文件 IO），与主线程建页面互卡。
- 修复：`app/hub.py` 顶层 `from . import weather`；`push_weather()` 不再运行期 import。
- 构建 SHA-256 `A16BC9152069458E44D22AE1388CE4B1BB91D01ECC268C31BE2EAC924E8D2E4C`。

## 0.4.51 (202) · 2026-12-11 16:20 排查钩子
- `MIYOUJI_FAULT=1` 启用 `faulthandler.dump_traceback_later(12, repeat=True, file=logs/fault-<pid>.log)`。

## 0.4.50 (201) · 2026-12-11 15:20 启动期看门狗
- `_startup_watch` 线程：启动 >8s 写 `logs/boot-hang-<stamp>.log`（全线程栈）；`win.show()` 后置 done。
- 构建 SHA-256 `1A7979DD092F9BF40AAAA84FEEBBDC487747BF46BF9401B69547336D923FB1FA`。

## 0.4.48 - 2026-12-11（日志面板增量渲染，修界面卡顿）

### 修复
- **界面卡顿（hang-*.log 误报/真卡）**：`app/ui_main.py` `LogView.load()` 原来每次日志条数变化都 `clear()` 后重插最多 300 行富文本，主线程阻塞到秒级；改为**增量追加**（记录 `_rendered` 与过滤签名，仅在过滤变化或历史被裁剪时全量重建）。实测 300 行全量 13.3ms → 增量 1.0ms。
- **watchdog 误报说明**：`main.py` 的 `_watchdog` 在写 MainThread 栈时追加注解——停在 `app.exec()` 的 C++ 层多为原生重绘（`PrintWindow`/`WM_PRINT`）、模态调用，不等于 Python 死锁。
- 排查用工具：`pc-hub/tools/shot.ps1` 新增 `-Mode auto|screen|print`，auto 在窗口可见且未最小化时走屏幕抓取，避免 WM_PRINT 让被拍进程同步重绘（14:29–14:36 的 hang 日志即由此触发）。

### 验证
- 单测（脚本已删）：300 行首载只 clear 一次；追加 5 行不重建（`clears` 不变、`_rendered` 长度 305）；`add_line` 同步；切到「仅报错」才全量重建。
- 装机：15:0x 部署 0.4.48，14:44:45 启动后至 14:47 无新 `hang-*.log`（此前 14:29/14:35/14:36 连续 5 份）。
- 归档：`F:\SeeleAgest\apk-snapshots\pc-hub\MiyoujiHub.Install.0.4.48.exe`（122,317,824 B，SHA `1E531373A569B31FE8E11B43809503A42FFD5E48E2FD653FF0CE0AEB5FB2F477`），MANIFEST-0.4.48.md，保留最新 10 个（裁掉 0.4.35/0.4.36）。

## 0.4.47 (198) · 2026-12-11 14:18

- **语音打断（第 3 项）**：全局热键触发时除显隐窗口外，`hub.broadcast({"type":"voice_stop","reason":"hotkey"})`，手机端立即停播并清空待播队列。
- 手机端 1.12.43/1148：`handleHubMessage` 新增 `voice_stop` → `StandbyVoiceBank.stop()` + 日志「语音打断：已停止播报」；`MainActivity.startListening()` 入口先 `StandbyVoiceBank.stop()`（再次说话即打断，barge-in）。
- 安装包：`MiyoujiHub.Install.0.4.47.exe` 122,315,264 B，SHA-256 `2FDC246F04C9E228700051817A0D8EEBA73632CC2CA267E786D34A77E52FE174`；APK `1.12.43(1148)` SHA-256 `DA60416BC1E1A1DB0C0BE08233E4B7FA8273985F1205B77B85C82234AF36A701`（已装机，versionName 1.12.43 code 1148）。
- 备注：首次 Android 构建在 PC PyInstaller 并行时出现 Kotlin ICE，串行重跑成功。

## 0.4.46 (197) · 2026-12-11 14:06

- **托盘「检查更新」接通**：之前只 `hub.notify("update-check")` 而无人订阅，点了完全无反应（用户 14:00 反馈）。现 `main.py` 的 `on_kind` 处理该事件：先 `win.show_front()` 亮出主界面，再在 GUI 线程 `_check_update(manual=True)`。
- **托盘「打开日志目录」修复**：`app/system.py` 缺 `log_dir()`，`tray._open_logs` 每次 AttributeError → 日志「托盘：打开日志目录失败」（13:53:44、13:54:01 两次）。已补 `log_dir()`（`%LOCALAPPDATA%/MiYouJiHub/logs`，自动建目录）。
- 无头单测：`on_kind("update-check")` → show_front + manual 检查（PASS）；`tray._open_logs()` → 打开真实存在的 logs 目录（PASS）。
- 安装包：`MiyoujiHub.Install.0.4.46.exe` 122,317,824 B，SHA-256 `86D4FFCF F799EFCA CB8B389C 79406931 20F9AEF1 D1A44BF2 1CA8DBE1 2EAFD92A`（部署后 exe 哈希一致）。

## 0.4.45（0.4.45/196，2026-12-11 13:30）

- **修复**：米游社拉取在开机/重启后被误判「电脑已空闲 15 分钟」而暂停——`MiyoushePoller` 记录 `_started_at`，只有进程运行满 15 分钟才允许进入空闲暂停。
- **改进**：星铁便笺 retcode 细分：`10035` → 「米游社拒绝（风控/限流，稍后重试）」；`-10001` → 「请求被拒（参数/签名不符）」；米游社 `10001` → 登录失效提示 + 失效通知。
- **验证**：最低手机版本阈值端到端生效——阈值临时设为 1200 时，手机 1.12.37(1142) 被断开并收到 `need_update`（日志实证）；正式阈值设为 1100 / 「1.11.x」。
- 版本：`app/version.py` 0.4.45（code 196）；安装包 122,316,800 B，SHA-256 `D37E4D021823BBDFC09DB67424B9C65678A54CA388CF7D62269D33EEFF85F55F`。
- Release：https://github.com/SeeleVollerei963/Miyouji-Hub/releases/tag/v0.4.45

## 0.4.42（PC 端 · 2026-12-11 01:47）

- 版本：**0.4.42 / 193** · `MiyoujiHub.Install.0.4.42.exe` 122,216,960 B
- SHA-256：`5CF526BC589B4103B245B3B929E23873176FC8D9B80D4EC3C58B666A32550616`
- 变更：设置页「自检操作」新增 **导出诊断包**（`app/diagnostics.py` + UI 按钮）。
  - 内容：`meta.json`（版本/构建时间/Python/系统/时区）、`config.json`（脱敏）、`health.json`（与 /health 同源）、`logs.txt`（当前日志尾 300 行）、`events.json`（最近动态 200 条）、`README.txt`。
  - 脱敏规则：`token*` / `*cookie*` 等字符串只留 `<redacted len=N>`；布尔/数值开关原样保留（如 `udp_include_token: true`）。
  - 输出：优先桌面、其次下载，文件名 `miyouji-diag-YYYYmmdd-HHMMSS.zip`；导出后托盘提示并打开所在目录。
- 验证：设置页点「导出诊断包」→ 日志 `诊断包已导出：C:\Users\y2463\Downloads\miyouji-diag-20261211-014812.zip（6.7 KB）`；解包确认 6 个条目齐全、`token`/`miyoushe_cookie` 已脱敏、`udp_include_token` 保持 true。

## 0.4.41（PC 端 · 2026-12-11 01:32）

- 版本：**0.4.41 / 192** · `MiyoujiHub.Install.0.4.41.exe` 122,210,816 B
- SHA-256：`894E4D6AC9A1050A3776FC7336B545830A7E27B5DF3A3DC1FD78F75EE265A616`
- 变更：
  - `main.py`：`--headless` 默认把 `udp_port` 置 0（不抢主实例的 18000 广播），新增 `--no-poll`（采样器不重复轮询米游社/星铁）。
  - 新增 `tools/sampler.ps1`：60s 采一次 `/health` 写 `soak/bridge-rate-*.csv`，默认 `--no-poll`。
- 验证：
  - 主实例（正常模式）日志仍为 `UDP 广播已启动（端口 18000，目标 6 个网段…）`。
  - 采样器：`python main.py --headless --no-tray --no-poll --webhook-port 8089` →
    `Webhook 已启动：http://127.0.0.1:8089/bettergi`、`UDP 广播已关闭（headless 采样模式，避免与主实例抢端口）`、
    `轮询已关闭（--no-poll：采样/验证模式）`、`[hub] READY webhook=8089 ws=63991`。
- 计划任务：`tools/install_soak_task.ps1` 改用 `/XML` 注册并置 `StartWhenAvailable=true`，04:10 机器关着也会在开机后补跑（已重建任务并核对 `StartWhenAvailable=true`）。
- 踩坑：PowerShell 5.1 读无 BOM 的 UTF-8 脚本会按 ANSI 解析，中文注释可让 param 块报「assignment expression is not valid」——本脚本注释已改纯 ASCII。
- 背景：01:21/01:24 日志里的「未填写 Cookie，9s 后重试」噪音来自一个漏掉的 headless 采样进程（用 pc-hub 本地空配置在跑轮询），已清理；此版本起不会再出现。

## 0.4.40（PC 端 · 2026-12-11 01:13）

- 版本：**0.4.40 / 191** · `MiyoujiHub.Install.0.4.40.exe` 122,211,840 B
- SHA-256：`C68123B7A02EA37B9A10D23FFC9AD640EAC47511D56F62C8A958C448CB7D78FC`
- 变更：
  - **全局热键失败可见 + 自动备用键**：注册失败时按 `Ctrl+Alt+H → Ctrl+Alt+F9 → Ctrl+Shift+H → Ctrl+Alt+F8` 依次回退，成功即写回 `config.hotkey` 并发托盘通知；
    全部失败则记 `config.hotkey_failed`、托盘气泡提示、设置页该键变红显示 `✗` 且副标题写明原因。
  - **soak 汇总每日自动生成**：`tools/soak_daily.py`（无 UI）+ `tools/install_soak_task.ps1` 注册计划任务
    `MiyoujiHub-SoakReport`（每天 04:10，当前用户），日志 `pc-hub/soak/soak_daily.log`。
- 验证：
  - 用 `tools/hold_hotkey.py` 占住 `Ctrl+Alt+M` 后启动：日志
    `全局热键 Ctrl+Alt+M 被占用（已注册 Ctrl+Alt+H（window）），已自动改用备用键 Ctrl+Alt+H；设置页可重新录制`，
    随后重启日志 `全局热键：已注册 Ctrl+Alt+H（window）`，`config.hotkey` 已落盘为 `Ctrl+Alt+H`。
  - 设置页截图 `pc-hub/tools/shots/hotkey_fallback_0.4.40.png`（v0.4.40 (191) + 热键显示 Ctrl+Alt+H）。
  - 计划任务：`schtasks /Query /TN MiyoujiHub-SoakReport` → `Status: Ready`，手动跑一次写
    `2026-12-11 01:06:15 OK report=...\docs\SOAK_REPORT.md cost=0s`。
- 已知限制：热键若被系统级程序占用（`RegisterHotKey` 返回 0 且 `GetLastError=0`），本版已能自动换键，不再静默失效。

## 0.4.39（PC，2026-12-11 00:55）

- **版本**：`0.4.39` / versionCode `190` / BUILD_TIME `2026-12-11 00:55`
- **构建**：122,210,304 B / SHA-256 `C28A09181EEABEFED56AC040864B50904933026CAA268356DBE64C0E2ACFCAF4`
- **更新链路加固**：`updater.download_verified()` 下载后按 GitHub asset 的 `digest` 做 SHA-256 比对，不一致直接删包并提示；`cleanup_old_installers()` 成功下载后清掉 `%TEMP%\MiyoujiHub.Install.*.exe` 旧包。
- **最低手机版本可远端下发**：`version.json` 新增可选 `minPhoneVersion`/`minPhoneCode`，启动时 `updater.apply_remote_min_phone(cfg)` 落到本地 `min_phone_name/min_phone_code` 并写日志；不填则保持本地手动设置（当前仍为「不限制」）。
- **自测**：临时脚本 5/5 PASS（digest 命中/不命中/无 digest/下载失败/远端下发），跑完即删。
- **为什么没做**：Android 端「低于最低版本就断开并提示更新」的强制逻辑属于手机侧，已移交 `docs/CROSS_SESSION_MSG.txt`。

## 0.4.38（PC，2026-12-11 00:42）

- **版本**：`0.4.38` / versionCode `189` / BUILD_TIME `2026-12-11 00:42`
- **触发**：用户在 00:36 点「立即更新」，目标 `v0.4.38` 是 0.4.37 验证时造后又删掉的测试 Release → `fetch_assets` 404 → 旧逻辑只在隐藏的 `plabel` 里写原因、按钮只剩「重试」，看起来像卡死。
- **修复**：`_resolve_and_download` 区分 `GONE:`（Release 不存在/无附件）与 `ERR:`（网络等）；`_on_done` 把原因**写进弹窗正文**（红字，可见），`GONE` 时按钮变「重新检查」→ 关窗并重跑 `_check_update(manual=True)`，其余情况仍是「重试」。证据截图 `pc-hub/tools/shots/update_gone_0.4.38.png`。
- **验证**：`MIYOUJI_UPDATE_SIM` 指向不存在的 `0.4.99` → 弹窗 → 立即更新 → 日志 `更新失败：该版本的安装包已下架或上传缺失` + 正文提示 + 「重新检查」按钮（截图同路径）。
- **发布**：v0.4.38 已上传，asset digest `sha256:d5244f18…7e8d`（与前次 9C8F2137 不同因重编译）。

## 0.4.37（PC，2026-12-11 凌晨）

- **版本**：`0.4.37` / versionCode `188` / BUILD_TIME `2026-12-11 00:24`
- **构建**：122,204,160 B / SHA-256 `9C8F213717B48DE4BC7CAD01CD5A11C50EA683D1A7A5EB6EA92953C2DFCA5797`
- **修复**：应用内「立即更新」卡在「正在准备…」——根因 `UpdateDialog._resolve_and_download()` 无 try/except，附件解析/下载任一步抛异常都会让线程静默死掉、按钮永不复位。现改为 try/except 捕获并把原因显示成「下载失败：<原因>（也可点稍后提醒到网页手动下载）」+「重试」，同时写中枢日志与 `%TEMP%\miyouji_upd.log`（`MIYOUJI_UPD_DEBUG=1` 时）。
- **E2E 验证**：造测试 Release `v0.4.38`（同 exe）→ `tools/upd_sim_live.json` → `MIYOUJI_UPDATE_SIM=<绝对路径>` 启动 → 日志 `更新检查：发现新版本 0.4.38` → DPI-aware 点击「立即更新」(物理坐标 1435,862) → `更新：开始解析/开始下载/下载完成 122204160 字节`（约 16 秒）→ 应用退出并拉起 `MiyoujiHubInstaller`。测试 Release 已删除，latest 回到 v0.4.37。
- **坑**：`Set-Content -Encoding UTF8` 写出的 sim JSON 带 BOM，`json.load` 失败且被静默忽略（表现成「查不到最新」）；未 `SetProcessDPIAware()` 时 `CopyFromScreen` 按 0.8 缩放，据此算的点击坐标必偏。

## 0.4.33 / 0.4.34 / 0.4.35（PC，2026-12-10 晚）
- 0.4.33：UDP 单播兜底（`wsserver` 记录 last_phone_ip，`udp_broadcast` 广播后补单播），实测中枢启动 1 秒内手机自动连回。
- 0.4.34：防火墙放行覆盖 public 网络（`app/system.py` profile=private,domain → private,domain,public），家庭/热点被判「公用」时也能连。
- 0.4.35：修 `updater.fetch_assets()` 裸版本号请求 `releases/tags/0.4.35` 恒 404 → 「立即更新」退化为打开浏览器；改为自动补 `v` 前缀重试。
- 0.4.35 已知限制：应用内下载 122MB 在本地代理（Steam++）下 70s 未落盘，对话框停「正在准备…」；同一代码 CLI 65s 可下完（122,199,552 B）。
- 0.4.35 SHA-256 `EBF0884F7CCBD11AABFB669063F82FB6600C2216506A1FDF8D37DE2AD01A9134`，Release `v0.4.35` 已发布。

## 0.4.32

| 项 | 值 |
|---|---|
| 版本 | **0.4.32 / 183**，BUILD_TIME `2026-12-10 22:20` |
| 变更 | 更新检查穿透 CDN 缓存：`fetch_latest()` 请求 `version.json` 与 GitHub Releases API 时带 `?_=<时间戳>` + `Cache-Control: no-cache`，发布后立即能读到新 `latestVersion`（此前 raw.githubusercontent 有约 5 分钟 `max-age=300` 缓存，点「检查更新」会短暂显示「已是最新」） |
| 安装包 | `dist/installer/MiyoujiHub.Install.0.4.32.exe`，122,201,600 B，SHA-256 `61FEA11599B801C2F3DF489D800AC761199A6FC7BA70FB0B1E5F7C9B10DC18DF` |
| 验证 | 22:12 实测：裸 URL 返回 `0.4.30`（缓存），加时间戳返回 `0.4.31`（最新提交值）→ 穿透成立；部署 0.4.32 后 `检查更新` 返回「已是最新」 |
| 部署 | robocopy `dist\MiyoujiHub` → `D:\MiYouji`，当前运行 0.4.32 |
| 归档 | 已归档 `F:\SeeleAgest\apk-snapshots\pc-hub\MiyoujiHub.Install.0.4.32.exe` + `MANIFEST-0.4.32.md`（2026-12-10 22:45 补） |

## 0.4.31

| 项 | 值 |
|---|---|
| 版本 | **0.4.31 / 182**，BUILD_TIME `2026-12-10 22:10` |
| 变更 | 星铁控制台顶部 banner 换用新主题图（用户提供，3692x1136）：`Banner(fit="full")` 整图完整显示、宽度贴合、按原图比例自适应高度（约 300px），不裁切不压缩；仅底部渐变压暗保证标题可读 |
| 安装包 | `dist/installer/MiyoujiHub.Install.0.4.31.exe`，122,201,600 B，SHA-256 `8869D4B5201D16956C0FC066D1329852F842B0379BECD37A9344CF5BE3C2839B` |
| 部署 | robocopy `dist\MiyoujiHub` → `D:\MiYouji`（排除 config.json 等），当前运行 0.4.31 |
| 验收 | 截图 `pc-hub/tools/shots/starrail_banner_0.4.31.png`：整图可见、无裁切，标题/副标题压在原图上 |
| 兼容 | `version.json` latestVersion=0.4.31；Android 1.12.x 协议不变 |
| 归档 | 已归档 `F:\SeeleAgest\apk-snapshots\pc-hub\MiyoujiHub.Install.0.4.31.exe` + `MANIFEST-0.4.31.md`（2026-12-10 22:45 补） |

## 0.4.30 / 181 — 2026-12-10
- 类型：补丁（修复「性能与系统」卡片长期空白）
- versionCode：181 · 生命周期：已发布（gray 100，公开仓库）
- 变更：
  - 根因：`pc-hub/app/ui_main.py` 中 `_update_perf` 被定义两次（控制台卡片 ~3265 行 / M4 自检卡 ~3361 行），后定义覆盖前者；且 M4 卡在 `_build()` 里用 `self.perf_cpu = QLabel(...)` 复用了控制台同名属性。结果控制台性能卡永远不刷新，日志也无从判断。
  - 修复：M4 标签改名 `m4_uptime/m4_cpu/m4_threads/m4_link/m4_poll/m4_disk`；M4 更新函数改名 `_update_perf_m4()`；控制台 `_update_perf()` 保留 psutil/运行时长/事件数并追加调用 `_update_perf_m4()`；保留一次性诊断日志（`性能卡片：psutil 已加载` / `psutil 不可用` / `性能卡片更新失败：…`）。
- 构建：`MiyoujiHub.Install.0.4.30.exe` 121,382,400 B，SHA-256 `AB7D5A09276A9AD9419D3D04C9AC595A578DD1BB5E010A3D226E867F931BA0C6`；已部署 `D:\MiYouJi`（exe 02:43:41）并启动。
- 验证：启动日志出现 `[info] 性能卡片：psutil 已加载`；首页「性能与系统」显示 `更新 02:45:33 / CPU 0% / 内存 188 MB / 运行 11s / 事件 0`，截图 `pc-hub/tools/shots/perf_fixed_0.4.30.png`。
- 说明：Q3 当前已装 1.11.0 / 1103（并发会话安装），本会话尝试回装归档的 1.10.2 被 `INSTALL_FAILED_VERSION_DOWNGRADE` 拒绝，故不再回装。
- 发布：GitHub Release `v0.4.30`（2026-12-10 02:5x）<https://github.com/SeeleVollerei963/Miyouji-Hub/releases/tag/v0.4.30>，asset `MiyoujiHub.Install.0.4.30.exe` 121,382,400 B，digest `sha256:ab7d5a09276a9ad9419d3d04c9ac595a578dd1bb5e010a3d226e867f931ba0c6`（与本地一致）。
- 回滚：`latestVersion` 指回 0.4.29。

## 0.4.29 / 180 — 2026-12-10
- 类型：补丁（M4 性能自检 + 更新检查修复 + 托盘取证）
- versionCode：180 · 生命周期：已发布（gray 100，公开仓库）
- 变更：
  - 修复「检查更新」按钮点不动：`pc-hub/app/ui_main.py` 顶部补 `import threading`（原 `_check_update` 抛 `NameError: name 'threading' is not defined`，按钮卡在「检查中…」且不写日志）。
  - 设置页新增「性能自检」卡片：运行时长 / CPU·内存 / 线程·句柄 / 在线设备·待发队列 / 米游社轮询 / 日志大小，2 秒刷新；提供「复制报告」「打开日志」。数据源 `psutil` + `hub.snapshot()` + `poller`，异常降级为「—」。
  - 更新检查容错：`app/updater.py` 新增 `_get()`，`requests.exceptions.SSLError` 时降级 `verify=False` 重试（本地代理/Steam++ 自签证书场景）；`_check_update` 加 20 秒看门狗解卡、失败写日志「更新检查失败：version.json 与 Releases 均不可达」。
  - 托盘：`BetterGI` 空值显示「—」；新增 `MIYOUJI_TRAY_DEMO=1` 演示开关（3 秒后弹出菜单，用于截图取证）。
- 构建：`MiyoujiHub.Install.0.4.29.exe` 121,378,816 B，SHA-256 `78E7756991BD8C76FE3238761E61740708BA69A546522F3A283D3975C3696E56`；归档 `F:\SeeleAgest\apk-snapshots\pc-hub\` + `MANIFEST-0.4.29.md` + `INDEX.md`。
- 验证：设置页点「检查更新」→ 显示「已是最新」，日志 `更新检查：已是最新`；「复制报告」输出 `运行时长 00:01:16 / CPU·内存 0.0% · 200 MB / 22 线程 · 1795 句柄 / 设备 1 台在线 · 0 条待发 / 米游社 正常 / 日志 0.1 MB`；托盘菜单实时截图 `tools/shots/tray_menu_0.4.29.png`。
- 内部验证版（未发布）：0.4.26(177)/0.4.27(178)/0.4.28(179) 仅用于定位「检查更新」卡死（traceback 暴露 `threading` 未导入）。
- 回滚预案：`pc-hub/version.json` 的 `latestVersion` 指回 0.4.25。
- 负责人：lead

## 0.4.25 / 176 — 2026-12-10
- 类型：补丁（UI 对齐） · versionCode 176 · 生命周期：已发布（本地部署）
- 变更：账号页「星铁 UID」输入框改为与原神 UID 同宽（均 `setFixedWidth(210)`，行尾加 `addStretch`），不再占满整行。
- 构建：`MiyoujiHub.Install.0.4.25.exe` 121,374,720 B，SHA-256 `175E4971CC9E27B16F2D848344379D901FD833E49C2F0DCD1338D91DF47A6AE7`；归档 `F:\SeeleAgest\apk-snapshots\pc-hub\` + `MANIFEST-0.4.25.md`。
- 事故记录：首次 0.4.25 构建时 `app/version.py` 被并发写入截断（`REPO` 行丢失），打包后启动报 `NameError: name 'REPO' is not defined`；已重建并复验（源码 import 正常、启动 v0.4.25、截图 `tools/shots/acct_uid_equal_0.4.25.png`）。
- 回滚预案：`pc-hub/version.json` 的 `latestVersion` 指回 0.4.24。
- 负责人：lead

## Android 1.10.0 / 1100 — 2026-12-10
- 类型：功能（侧边抽屉重构） · versionCode 1100 · 生命周期：内部灰度（仅验收机）
- 变更：
  - 面板上提：头部 52→48dp、头像 40→38dp、关闭钮 30→28dp、面板 paddingTop 8→6dp、右 12→10dp、底 6→4dp；头部三项 `center_vertical`。
  - 撑满：行高 44→48dp（`wrap_content+minHeight`）、行距 1→2dp；新增 `spreadMenuRows()` 把内容不足一屏的剩余高度均摊进可见行 topMargin（≤10dp/行），版本号固定最底边。
  - 状态改胶囊：`bg_status_badge.xml`（#1FFFC7E0 底 + 1dp #33FFB8D2 边 + 999dp 圆角）、9sp `#F0C9D8`，不再用 cyan 高亮。
  - 右缘微光：`HoloMemoryPanelDrawable.rightEdgeGlow`，抽屉右缘 1px `haloBorder@120` + 柔光。
  - 长标题：`SeeleMenuRowTitle` 改 `maxLines=2 + ellipsize=end`。
- 构建：`assembleRelease` 通过；APK 125,362,782 B，SHA-256 `BF107DC4BB64E4FB37D200CA2A1DF8C218AF739CD46E15A5B16D56BACB69B491`；归档 `F:\SeeleAgest\apk-snapshots\seele-agest-1.10.0-drawer-bf107dc4.apk` + `MANIFEST-1.10.0-drawer-bf107dc4.json`。
- 验证：装机 `versionName=1.10.0`；`ui1100_drawer_top.png`、`ui1100_drawer_scroll.png`。
- 回滚：`adb install -r` 回 1.9.9/1099（`seele-agest-1.9.9-homeglass-025805bf.apk`）。
- 负责人：lead

## Android 1.9.9 / 1099 — 2026-12-10
- 类型：功能（主页信息层级 + 事件卡视觉） · versionCode 1099 · 生命周期：内部灰度（仅验收机）
- 变更：
  - 左侧安全区：`applyContentInsets()` 沉浸态 `contentPanel` 左内边距 `maxOf(cutout.left, 26dp)`，非沉浸态叠加状态栏/挖孔 inset；`layout-land/activity_main.xml` 静态 26dp。
  - HUD 降噪：`终端` 22sp；天气/电量/网速/提醒/树脂改 muted + alpha 0.72~0.78；`待机·轻触唤醒` 10sp 灰化；`tvDialog` 11sp muted 两行。
  - 事件卡：`bg_event_glass.xml` 半透明玻璃底 + 顶部高光 + 1dp 粉色描边 + 16dp 圆角；`item_event.xml` 重排芯片行/中文标题/代码行；`EventAdapter.kt` 去代码化映射与温度化文案（含原神/星铁区分）。
  - 瞬时提示：新增 `transient()` 底部胶囊（2.6s 淡出），`lightOnly()`、空对话结束、事件到达提示全部迁移。
  - 动态反馈：事件到达触发 `spine.cheer()`（`4_Cheer`）。
- 构建：`assembleRelease` 通过；APK 125,362,134 B，SHA-256 `025805BF91C1C243035DDA0587804DE9639D91D1C9B76A7A996B43992AF19DC3`；归档 `F:\SeeleAgest\apk-snapshots\seele-agest-1.9.9-homeglass-025805bf.apk` + `MANIFEST-1.9.9-homeglass-025805bf.json`（内容写保护：`icacls /deny Yang\Yang:(WD,AD)`）。首版构建 289caaa8 在 02:00:52 被并发会话的 `git reset --hard origin/main` 丢失源码，已从 `stash@{0}`（pre-reset）恢复后重建，UI 一致。
- 验证：`adb install -r` 成功，`versionName=1.9.9 versionCode=1099`；`ui199_home_glass.png` / `ui199_card.png` 实机截图。
- 回滚：`adb install -r` 回 1.9.7/1097（`seele-agest-1.9.7-8241e8d5.apk`）。
- 负责人：lead

## Android 1.9.7 / 1097 — 2026-12-10
- 类型：补丁（功能修复） · versionCode 1097 · 生命周期：内部灰度（仅验收机）
- 变更：星铁自动化播报接静音时段闸门 `AssistantService.kt:473-479`（`prefs.inQuietHours()` 命中时只记 `quiet hours: skip starrail voice`，不播报）；`2d71045` 清除稳定性/手表/ESP32 实验材料与历史字样；`renameHub()`（`MainActivity.kt:3163`）修横屏输入法遮挡（编辑框 IME_ACTION_DONE 提交 + 对话框 `SOFT_INPUT_ADJUST_RESIZE`）。
- 实测：`1.9.7 (1097)` 已装机（HUAWEI ANE-AL00 / `8GP7N18627002566`），设置页「本机版本」一致。
- 重建（2026-12-10 00:57）：补「横屏改名对话框被输入法遮挡」修复（`renameHub()` 增加 IME_ACTION_DONE 提交 + 对话框 `ADJUST_RESIZE`，真机复验保存可达）；APK 125,360,870 B，SHA-256 `8241E8D5BA536F9F235FDCD83FC405DE7676366F2170A587A295B76E0FD2F65D`，版本号仍为 1.9.7/1097（此前未对外分发）。
- 回滚：`adb install -r` 回 1.9.6/1096（`seele-agest-1.9.6-a12-0ce1a95d.apk`）。
- 负责人：lead

## Android 1.9.6 / 1096 — 2026-12-10
- 类型：次版本（新功能 + UI 收口） · versionCode 1096
- 变更：全屏沉浸、`fitsSystemWindows=false`、内边距 8/2/8/12dp；返回键改为退后台（避免退出崩溃）；「测试事件」移入 设置→中枢与网络→连接诊断（抽屉 `rowTest` 保持隐藏）；「清空对话记忆」移到 本地记忆页底部（设置页 actionDanger 删除）；星铁播报模板 + 10 分钟去重。
- 归档：`F:\SeeleAgest\apk-snapshots\seele-agest-1.9.6-a12-0ce1a95d.apk`（125,360,874 B，文件名后缀取 SHA-256 前 8 位 `0CE1A95D`）+ `MANIFEST-1.9.6-a12-0ce1a95d.json`。
- 验收：A1/A2/B1/B3/B4 通过；B2 仅代码门控 + 部分运行时证据（见 `docs/SESSION_STATE.md` 2026-12-10 00:50 状态板）。

## 0.4.24 / 175 — 2026-12-10
- 类型：次版本（PC 托盘菜单补齐）
- versionCode：175 · 生命周期：已发布（gray 100） · asset `MiyoujiHub.Install.0.4.24.exe`（121,373,184 B，SHA-256 `E53F2982…505B65`）
- 变更：托盘状态行「星铁：开拓力 x/y · 实训 a/b」「米游社：已更新 · UID / 读取失败 / 限流冷却 MM:SS」；菜单新增「打开配置目录」「复制 Webhook 地址」。
- 回滚预案：`pc-hub/version.json` 的 `latestVersion` 指回 0.4.23，客户端不降 versionCode。
- 负责人：lead

## 0.0.1（新规则起点，历史条目）— 2026-12-09
- 类型：新规则起点（补丁级，重置基线）
- versionCode：1
- 生命周期：已发布（gray 100）
- 变更：版本体系切到语义化 + versionCode；双阈值更新检查（GitHub Releases）；设置页「版本 / 检查更新」；更新弹窗（立即更新 / 稍后 3 天）。
- 回滚预案：`latestVersion` 指回上一稳定 tag；本版无更低基线，回滚即下架 v0.0.1 release。
- 负责人：lead

## 0.4.21 / 0.4.22 — 2026-12-09 22:50（米游社限流冷却）
- 类型：修复（补丁级），0.4.22 为同日 UI 收尾
- versionCode：172 / 173
- 触发：账号页截图「已加密保存，但米游社限流冷却中（2:25 后再验证）」——保存后只倒计时、不验证，冷却结束无任何后续动作。
- 根因：
  1. `probe_daily_note` 一次可能连发 ~14 个请求（2 个 Cookie 变体 × 角色反查 + 3 个区服 × 2 种 salt，全程无间隔），容易自己把 1034 触发出来；角色反查成功后本可只打返回的区服。
  2. 1034 固定冷却 10 分钟、不写 `miyoushe_cooldown_hits`、不写日志，冷却结束后也不补验证，只能干等 15 分钟轮询。
  3. `_update_cooldown_ui` 是死代码（没人调用），所以截图里的“2:25 后再验证”之后没有任何机制。
  4. 星铁便笺在米游社 1034 冷却期继续拉取，叠加风控（10035）。
- 变更：
  - `pc-hub/app/modules/genshin.py`：`PROBE_GAP=1.2`、`COOLDOWN_STEPS=(300,600,1200,1800)`；探测逐请求间隔 1.2s；角色反查成功后只打返回区服；1034 按阶梯冷却并写 `miyoushe_cooldown_hits` + 日志；成功后清零冷却计数；`tick()` 非阻塞互斥（手动/轮询/补验证不叠加）；轮询在冷却结束点醒来（日志带“冷却结束即验证”）。
  - `pc-hub/app/modules/starrail.py`：米游社冷却期间跳过星铁便笺请求，冷却结束自动恢复（日志各一行）。
  - `pc-hub/app/ui_main.py`：`_refresh` 接入 `_update_cooldown_ui`；冷却期“立即拉取”（设置页）禁用并显示 `冷却中 MM:SS`，“保存并验证”始终可用；保存时若在冷却，提示“已加密保存 · 限流冷却 MM:SS，结束后自动验证”，冷却结束自动补一次验证；`_bind_timeout` 冷却期不再误报“验证未通过”，成功转绿；账号页状态文本自动换行（0.4.22）。
- 验证：headless 单测 4 项通过（冷却阶梯 / 探测请求数=2 且间隔 1.2s / tick 合并 / UI 状态机）；装机实测日志：22:41:24 冷却点自动验证、22:46:41 与 22:56:41 无人工操作自动探测，1034 阶梯 10→20→30 分钟（`miyoushe_cooldown_hits=3`）；账号页截图见 `pc-hub/tools/shots/acct_pending_0.4.22.png`（已加密保存 · 限流冷却 08:04，结束后自动验证）与 `acct_0.4.22_after_verify.png`（冷却 19:27 倒计时）。
- 安装包：`MiyoujiHub.Install.0.4.21.exe` SHA-256 `B60E23379246831A23B67BB8CED3ECA0BA867D816C2FA1CB67C8CD501E8653E0`；`MiyoujiHub.Install.0.4.22.exe` SHA-256 `9BC02F33A83EFC953FE6AD3D7742AD5001DEB988AB4DF381185F9E85D86313A1`（均在 `D:\MiYouJi\_releases\`，manifest 同名）。
- 回滚预案：`latestVersion` 指回 0.4.20。
- 发布：GitHub Release `v0.4.22`（2026-12-09 23:20）<https://github.com/SeeleVollerei963/Miyouji-Hub/releases/tag/v0.4.22>，asset `MiyoujiHub.Install.0.4.22.exe` 121,372,672 B，digest `sha256:9bc02f33a83efc953fe6ad3d7742ad5001deb988ab4df381185f9e85d86313a1`。
- 归档：`F:\SeeleAgest\apk-snapshots\pc-hub\`（0.4.21/0.4.22 安装包 + `MANIFEST-*.md` + `INDEX.md`），已校验 SHA-256 与源一致；ACL 为 `Everyone:(WD,AD)` 拒绝写入（注意：`/deny Everyone:(W)` 连 Synchronize 一并拒，`Get-FileHash` 都会失败，不要再用）。
- 仓库状态：2026-12-09 23:25 曾决定保持 private 自用；23:55 用户改为 **public**。早期实验目录已用 `git filter-branch` 从**全部历史**移除（97 个提交重写、tag 随 `--tag-name-filter cat` 重指，随后 `git push --force origin main --tags`）。清理后匿名校验：`raw.githubusercontent.com/.../pc-hub/version.json` → 200（latestVersion 0.4.22），`api.github.com/repos/.../releases/latest` → 200（v0.4.22）→ 客户端「检查更新」恢复可用。备份 bundle：`D:\MiYouJi\_releases\seele-agest-pre-purge.bundle`（350.9 MB）。
- 负责人：lead

## 0.4.23 / 174 — 2026-12-10 00:00（安全与可靠性补丁）
- 类型：修复 + 小功能（补丁级）
- versionCode：174
- 变更：
  - `pc-hub/app/udp_broadcast.py` + `config.py`：新增 `udp_include_token`（默认 true）。关闭后广播只发 `MIYOUJI_HUB:<ip>:<port>:`，不再把配对令牌明文投到 18000 端口；`ui_main.py` 设置 → 数据与网络 新增「广播携带配对令牌」开关，切换即存盘并写日志。
  - `pc-hub/app/hub.py`：`add_client()` 保留既有 `stats["phone"]` 字段（原来重连瞬间会把 `low_power` 冲掉）；`update_phone()` 的“电量恢复补发”仅在确有客户端时执行，手机离线时把事件留在队列等 hello 补发，不再静默丢弃。
  - `pc-hub/app/ui_main.py`：控制台设备卡片在低电量时显示“低电量·暂缓推送（队列 n）”。
  - `android`：`HubDiscovery.kt` 接受 2 段广播（无令牌）；`AssistantService.saveHub()` 空 token 不再覆盖已保存令牌 —— 与 PC 开关两侧配套，已配对设备不因关令牌掉线。
- 验证：`tmp_test_power_udp.py` 4 项断言通过（UDP 两态 / 低电量 defer / 白名单直通 / 恢复补发与离线保留）；真机 UDP 抓包两态正确（开：`MIYOUJI_HUB:192.168.1.10:54182:0D4304`；关：`MIYOUJI_HUB:192.168.1.10:50939:`）；Android `assembleRelease` 通过并装回 Q3（1.9.4/1094），装完后手机自动重连；PC 截图 `pc-hub/tools/shots/settings_0.4.23.png`。
- 安装包：`MiyoujiHub.Install.0.4.23.exe` 121,373,184 B，SHA-256 `B86E88140354FA29C4FF091F7D7984D1BDB26A109138D4C4315B54A7E32F433A`。
- Android 包：`seele-agest-1.9.4-1094-f2366347.apk`，125,360,874 B，SHA-256 `F2366347414D9B3C6865DC9EB6578C07E036736AC0DB9AED606275314315A819`。
- 回滚预案：`latestVersion` 指回 0.4.22。
- 归档：`F:\SeeleAgest\apk-snapshots\pc-hub\`（0.4.23 + `MANIFEST-0.4.23.md` + `INDEX.md`）；APK 平铺 `F:\SeeleAgest\apk-snapshots\`；ACL `Everyone:(WD,AD)` 拒写，读取校验通过。
- 事故记录：本轮调试中一次 `config.json` 经 PowerShell `ConvertFrom-Json` 重写后以异常状态被读取，中枢重新生成令牌，手机连续 `拒绝连接（Token 错误）`；恢复广播令牌后手机自动重连同新令牌（00:07 日志 `手机已连接: ANE-AL00`）。教训：改运行中的 config.json 必须先停进程，用 python json 写，且不要用 PSCustomObject 追加属性。
- 负责人：lead
# 0.4.24 / 175 — 2026-12-10 00:15（托盘菜单补齐）
- 类型：新功能（补丁级）
- versionCode：175
- 变更：
  - `pc-hub/app/tray.py`：托盘状态行新增「星铁：开拓力 x/y · 实训 a/b」「米游社：已更新 · UID … / 读取失败 / 限流冷却 MM:SS」，随 `refresh()` 实时刷新；菜单新增「打开配置目录」「复制 Webhook 地址」（写剪贴板并写日志）。
  - 米游社状态行直接读 `cfg["miyoushe_cooldown_until"]` 做倒计时，冷却期间显示 MM:SS，结束自动回到「已更新 UID」；星铁行在 `daily_total` 存在时追加「实训 done/total」。
- 验证：`tmp_test_tray.py` 4 项断言通过（菜单 7 项、状态行 disabled、星铁/米游社文本、复制剪贴板、空 `_path` 走 warn 分支）；部署到 `D:\MiYouJi` 后日志 `v0.4.24 启动`、`手机已连接: ANE-AL00`（00:19:27）。实时托盘菜单截图未取到（图标在 Windows 溢出区，UIA/SendInput 未能稳定命中），以 headless 单测为准。
- 安装包：`MiyoujiHub.Install.0.4.24.exe` 121,373,184 B，SHA-256 `E53F29824982A218A2FDDE33E1885C915E48A9580D62AAF0338871FF1F505B65`。
- 回滚预案：`latestVersion` 指回 0.4.23。
- 归档：`F:\SeeleAgest\apk-snapshots\pc-hub\`（0.4.24 + `MANIFEST-0.4.24.md` + `INDEX.md` 新行）；ACL 拒写。
- 已知限制：Windows 关闭「显示所有系统托盘图标」时图标在溢出区，本会话未能自动点开菜单做运行验证。
- 负责人：lead
## 1.12.7（1112，2026-12-10 22:40 +08，lead）
- 变更：主页删除「离线模式 / 正在重连」常驻提示，只保留中枢版本过低提醒。
- 灰度：全量（Q3 样机 + Nova 3e 自测）。
- 回滚预案：`latestVersion` 指回 1.12.6（1111），客户端不降级。
- 归档：`F:\SeeleAgest\apk-snapshots\1.12.7(1112)`，SHA-256 `161AF7EF9A8CA23919EE86DDBC835D6DFC59C32514633A20474A107F244DAC32`。

## 1.12.6（1111，2026-12-10 22:17 +08，lead）
- 变更：二级页（工具箱 1-5 级）从 Dialog 改为 Activity 内 overlay；返回键分层；皮肤选择页上移。
- 回滚预案：`latestVersion` 指回 1.12.5（1110）。
- 归档：`F:\SeeleAgest\apk-snapshots\1.12.6(1111)`，SHA-256 `034033DFE9E35EF0BC6638C71EE27B46258A139FCA4568769E77BA50D1F8F6DA`。
## 1.12.8（1113，2026-12-10 22:52 +08，lead）
- 变更：场景/专注/本地记忆改 Activity 内 overlay；今日陪伴标题补左边距；事件卡标签去掉胶囊底（不再「卡片套卡片」）。
- 回滚预案：`latestVersion` 指回 1.12.7（1112）。
- 归档：`F:\SeeleAgest\apk-snapshots\1.12.8(1113)`，SHA-256 `8DB85585C16E6C702BD7545F1B06EC93912A39572D148455C80941AABB56C018`。- **1.12.40 / 1145** · 2026-12-11 13:50 · SHA-256 `9b68dc4ac409825f88817cd5654eb4d47bf5c46557ed3c39e4dbaedaeacf99a3` · 连接设置恢复 86% 居中卡片（撤销 1.12.36 的全宽改动）；连接诊断、静音时段改 PageShell 全屏 overlay（消除打开瞬间黑边/闪边）；权限页删除「后台弹窗 / 悬浮窗」动作与状态行；HUD 去掉充电闪电，改「⚡」为「·满」/纯百分比。
- **1.12.41 / 1146** · 2026-12-11 13:56 · 关怀语（天冷/下雨）改播角色自带原声台词：爱莉希雅→standby_094「天凉了，多穿一点，随时都可以叫我。」、希儿/黑希→standby_188「被子盖好，夜里别着凉了。」；雨天爱莉希雅→standby_097。停止使用音色不符的后补 gen_400~402。真机三态截图 bt-A/bt-B/bt-C。
- **1.12.42 / 1147** · 2026-12-11 14:02 · 天气数据源换 Open-Meteo（geocoding-api + pi.open-meteo.com，WMO weather_code 映射中文/图标），wttr.in 保留兜底；真机验证 天水市清水县 冻雨 -0°C（旧 wttr 给的是「小雨 3℃」）。新增 docs/VOICE_TODO.md：希儿/黑希雨天「记得带伞，路上小心。」与 gen_400~402 整批重录。
- **1.12.45 / 1150** · 2026-12-11 14:23 · 天气不一致修复：手机改「坐标优先」，天气 弹窗新增「纬度,经度」覆盖项（与 PC 端 MSN 天气同点），城市名 geocode 支持「天水市清水县 → 清水县 → 天水市」降级；真机验证 天水市 阴 7°C，与 PC 同点 Open-Meteo 结果一致。
- **1.12.44 / 1149** · 2026-12-11 15:20 · SHA-256 `50a26836c0057ad453a1ce689685d917557d910dfbed081a0a6b65ecbd4c487f` · 关怀语恢复为角色原声：`gen_400~403` 三角色全部用 GPT-SoVITS 重录（`elysia`/`seele`/`seele_black`，新增 `gen_403`「记得带伞，路上小心。」）；`careSay()` 改为「屏幕文案可带温度、播报按固定台词精确命中」。
- **1.12.46 / 1151** · 2026-12-11 15:30 · SHA-256 `871eab6d7a5099d55f26d4eceb4cb4012cc90ccc79eae97702197833baacccb4` · HUD 只显示「天气+温度」（地点留在天气弹窗），字号 8→7.5sp，避免长串压到角色；关怀语为角色原声（`gen_400~403`，含新增 `gen_403`「记得带伞，路上小心。」）。
- **1.12.47 / 1152** · 2026-12-11 15:40 · SHA-256 `87b2f089259326d0ba8fcf5adda7babfc308408cf386b29ff569fc155533d291` · HUD 改两列网格：左列「天气+温度 / 电量」，右列「网速 / 树脂·委托」，字号 7.5sp，冷启动不再压住角色；关怀语为角色原声（`gen_400~403`）。
- **1.12.48 / 1153** · 2026-12-11 15:50 · SHA-256 `93f5e6c42190dc401a985bc406d94b9058f05a600df69fce4f4c2fe7ce83c2ff` · HUD 电池图标按状态着色：未充灰白 / 充电中亮青 `#8CF3FF` / 满电金色 `#F2C879`（不新增字符，宽度不变）。
## 1.12.58–1.12.80 收口段（2026-12-12 发布，lead）
本段为 24h 挂测后到发布收口的连续迭代；只登记有行为变化且已归档的版本，其余为内部构建（归档目录同名）。

| 版本 / code | 时间 | SHA-256（前 12） | 变更 |
|---|---|---|---|
| 1.12.63 / 1168 | 12-11 21:26 | `95f9c630f91e` | 黑希关怀句改本角色 SoVITS 重录（原 edge-tts 音色不符） |
| 1.12.72 / 1177 | 12-12 19:55 | `27be0c2aa15d` | 锁定小窗 PIN 弹窗主题化；看门狗 45s→150s；语音回归脚本 7/7 |
| 1.12.76 / 1181 | 12-12 20:15 | `c3636b14a8c6` | 锁定页铺满挖孔区（窗口 x=-safeInsetLeft、宽=屏宽+2×inset） |
| 1.12.77 / 1182 | 12-12 20:22 | `43d45dca2a38` | 关怀句三角色全部本角色 SoVITS（speed_factor 0.92） |
| 1.12.78 / 1183 | 12-12 20:35 | `94a30b3c8277` | 爱莉希雅改官方默认参考音重录（speed 1.0） |
| 1.12.80 / 1185 | 12-12 21:08 | `87183a8e80b8` | 「请说话 / 没有录到声音 / 没听到声音」气泡跟随角色主题（希儿冰蓝、爱莉粉） |
| 1.12.81 / 1186 | 12-12 21:40 | `feb2441548e3` | 事件句补齐：三角色各 6 句（gen_410–415 爱莉；gen_420–425 希儿/黑希），消除该类系统 TTS 回退 |
| 1.12.82 / 1187 | 12-12 21:46 | `e42050982eed` | 语音包去重：删旧同文本 id 14 条（seele 6 / elysia 6 / black 2）+ 孤儿 ogg 1 个，播放统一到 SoVITS 新句 |

其它已归档但无独立行为说明的版本：1.12.58(1163) `54853e1d6f6c`、1.12.59(1164) `c70a83e4e58d`、1.12.60(1165) `57dd6d61af78`、1.12.61(1166) `17a1fcafc2b0`、1.12.62(1167) `2b8735900b80`、1.12.64(1169) `5ceee233dedb`、1.12.66(1171) `45218007acd0`。

- 灰度：全量（ANE-AL00 测试机 + Q3 样机自测）；`version.json` 的 `appLatestVersion` 同步到 1.12.80 / 1185。
- 回滚预案：`appLatestVersion` 指回 1.12.78 / 1183；客户端不降级安装，只停止新版本提示。
- 已知问题：
  - 事件类播报部分句子在个别角色语音包缺失（爱莉希雅缺「一条龙跑完了…」「今天的委托…」「钓鱼结束…」「脚本卡住…」；希儿/黑希缺另一侧模板），命中缺失句时会退回系统 TTS。计划用 SoVITS 按角色补齐（见 UI_BACKLOG 新开条目）。
  - 横屏系统输入法全屏输入层左侧留白属 IME 行为，用户确认可接受。
- 负责人：lead
