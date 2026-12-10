## 状态板 2026-12-10 23:30 +08

### 已完成
- 1.12.11 / 1116：设置页覆盖层打开时按返回键先 `dismissSettings()`，不再直接退出 App（`MainActivity.onBackPressed` 补分支，已实测）。
- 逐页验收：`中枢与网络` 按钮行距（`.shots/vh.png`）、`关于`（`.shots/vo.png`）、`使用说明`（`.shots/vr.png`）、`法律与版权`（`.shots/vt.png`）均满屏无黑边；`隐私说明` 与法律同走 `showDoc()`。
- 归档 `F:\SeeleAgest\apk-snapshots\1.12.11(1116)`，SHA-256 `C6DDE599CB07EE0E7FC0E312884C9E38AAB4DC78E8D06BA8AF78201802549E28`。

### 进行中
- 无。

### 待办
- 隐私说明已单独截图留档：`.shots/privacy-1.12.11.png`（无黑边）。
- 把误混进 `a8d4c9e` 的 pc-hub 改动拆成独立提交（可选）。

### 阻塞
- 无。

### 下一步
- 等下一轮 UI 反馈。

## 状态板 2026-12-10 23:40 +08

### 已完成
- 1.12.10 / 1115：提醒新建页从 Dialog 改 `PageShell`，底板由 HoloMemoryPanelDrawable 兜底（`.shots/vd.png` 已验证有毛玻璃底板）。
- 设置页深浅色分段控件：外框内缩 3dp、内块圆角 6dp、尺寸 44x24，与「保存」间隔 10dp，内外描边不再贴合（`.shots/vf.png`）。
- 归档 `F:\SeeleAgest\apk-snapshots\1.12.10(1115)`，SHA-256 `01C81B26D1C5F7B94C3E0A3ED9452C8D174980A1DB0F804CB0FF50321954BEFB`。

### 进行中
- 中枢与网络页底部按钮行距复核（twoCol 已加 6dp，尚未截图）。

### 待办
- 关于/使用说明/法律与版权/隐私说明逐页截图验收。

### 阻塞
- 无。

### 下一步
- 用 Q3 逐页截图验收剩余 4 个 overlay 页面。

## 状态板 2026-12-10 23:25 +08

### 已完成
- 1.12.9 / 1114：提醒、关于、使用说明、法律与版权/隐私说明、清空对话二次确认全部从 Dialog 迁到 `PageShell`（挂 decorView），二级页不再有黑边/闪边。
- `Theme.accent/accentSoft/accentDeep` 改为皮肤优先：爱莉希雅皮肤下星铁模式不再出现绿色按钮。
- 连接设置 `twoCol` 行间补 6dp，按钮描边不再重叠。
- 归档 `F:\SeeleAgest\apk-snapshots\1.12.9(1114)`，SHA-256 `C6D6836771C61705EF3D954D2893C5BD7C855F2F62BA8F55A40F7BFE67F1D686`。

### 进行中
- 提醒页/关于页视觉复核（面板底色偏淡，可能仍需加透明度）。

### 待办
- 使用说明、法律与版权、隐私说明页逐页截图验收。
- `pc-hub/version.json` 与 Android 版本号通道区分说明补齐到 docs/RELEASES.md。

### 阻塞
- 无。

### 下一步
- 用 Q3 逐页截图验收新增 5 个 overlay 页面，再决定是否调 HoloMemoryPanelDrawable 不透明度。

## 状态板 2026-12-10 22:52 +08（1.12.8 剩余二级页 overlay 化 · lead）

### 已完成
- `1.12.8 / 1113`：新增 `MainActivity.PageShell`（模拟旧 `seeleDialog()` 的最小接口），把 `showSceneDialog()` / `showFocusDialog()` / `showLocalMemoryDialog()`（含字段编辑子弹窗）从 Dialog 换成 `ToolboxUi.PageOverlay`；页面行为不变，只是不再创建 Dialog 窗口。
- `PageOverlay` 增补：`cutoutInsetLeft` 记录反向平移量；居中面板用 `translationX = inset/2` 补正；旧 Dialog 依赖的窗口底色改为 `root.background == null` 时补 `HoloMemoryPanelDrawable`。
- `今日陪伴` 贴左面板补左边距：`root.setPadding(20dp + cutoutInsetLeft, ...)`，标题不再顶到 x≈0（`.shots/cp2.png`）。
- 主页事件卡去掉「卡片里套小卡片」：`item_event.xml` 的 `tvEvent` 移除 `bg_badge` 胶囊底与内边距，`EventAdapter` 不再 `backgroundTintList`，改为纯文字标签（`.shots/ev1.png`）。
- 验收：场景 `.shots/sc1.png`、专注 `.shots/sc3.png`、本地记忆 `.shots/sc9.png` 均无黑边/亮条，返回键与关闭都正常。
- 归档 `F:\SeeleAgest\apk-snapshots\1.12.8(1113)\app-release-1.12.8-1113.apk`，SHA-256 `8DB85585C16E6C702BD7545F1B06EC93912A39572D148455C80941AABB56C018`，`icacls DENY(W)` 已加。

### 进行中
- 无。

### 待办
- `终端静音` 目前只是开关（非二级页），无需 overlay；其余 Dialog（提醒/天气/文档/关于/危险确认等）仍为 Dialog，按需再迁。

### 阻塞
- 无。

### 下一步
- 继续收尾剩余 Dialog 页面或回到 UI backlog 下一条。
## 状态板 2026-12-10 22:40 +08（1.12.7 删除主页离线提示 · lead）

### 已完成
- `1.12.7 / 1112`：`MainActivity.refreshHubBanner()` 只在中枢版本过低时显示升级提醒；删除「离线模式 · 请检查电脑端中枢是否已启动（每 30 秒自动重试）」与「中枢离线 · 正在重连（第 N 次）」两条常驻提示（`HubRuntime.offlineMode/retryDelaySec/reconnectCount` 状态机保留，AssistantService 仍用）。
- 验收：关 Wi-Fi 50s 后主页仅剩「中枢 · 离线」+ HUD「中枢 · 搜索中」，无提示条（`.shots/off1.png`）；恢复 Wi-Fi 后无 banner（`.shots/off2.png`）。
- 归档 `F:\SeeleAgest\apk-snapshots\1.12.7(1112)\app-release-1.12.7-1112.apk`，SHA-256 `161AF7EF9A8CA23919EE86DDBC835D6DFC59C32514633A20474A107F244DAC32`，`icacls DENY(W)` 已加。

### 进行中
- 无。

### 待办
- 场景/专注/本地记忆/静音四个 Dialog 页改 `PageOverlay`（工具箱 1-5 级已完成）。
- `今日陪伴` 面板左上标题与返回箭头间距（50% 宽贴左，标题顶到 x≈0）。

### 阻塞
- 无。

### 下一步
- 继续把剩余四个二级页 overlay 化，每改一个装机截图验收。

## 状态板 2026-12-10 22:35 +08（1.12.6 二级页 overlay 重构 · lead）

### 已完成
- `1.12.6 / 1111`：二级页从 `Dialog` 改为 **Activity 内 overlay**（新增 `ToolboxUi.PageOverlay`），工具箱/今日陪伴/工具箱子页全部走 overlay；Tab 场景/专注/本地记忆/静音仍是 Dialog（下一轮）。
- 左侧挖孔列：overlay 挂到 `decorView`，再用 `displayCutout.safeInsetLeft` 反向平移 + 宽度补偿，遮罩覆盖到 x=0，不再出现亮条/黑条（证据 `.shots/ov6.png`、`.shots/pa.png`、`.shots/ov7.png`）。
- 返回键：`MainActivity.onBackPressed()` 先走 `ToolboxUi.closeTopOverlay()`；子页通过 `PageOverlay.onBackPressed` 回到工具箱层级（验证：今日陪伴 → 返回 → 工具箱）。
- 皮肤选择页整体上移：`topMargin 38→12dp`、高度 `0.86→0.92`（证据 `.shots/sk3.png`）。
- 版本号 `1.12.5/1110 → 1.12.6/1111`；APK 归档 `F:\SeeleAgest\apk-snapshots\1.12.6(1111)\`，SHA-256 `034033DFE9E35EF0BC6638C71EE27B46258A139FCA4568769E77BA50D1F8F6DA`，`icacls DENY(W)` 已加。
- 顺带修：`陪伴模式` 误触开关已复位；`ToolboxUi.kt` 行尾统一为 LF。

### 待办
- 场景/专注/本地记忆/静音四个 Dialog 也改 overlay（同套 `PageOverlay`）。
- `今日陪伴` 面板左上标题与返回箭头间距（当前 50% 宽贴左，标题顶到 x≈0）。
- 对话框类（改名/网络/更新/静音）仍为 Dialog，后续视需要改 overlay。

### 阻塞
- 无。

### 下一步
- 继续 overlay 化剩余四个二级页；每改一个装机截图验收。
## 状态板 2026-12-10 22:47 +08（lead / PC-only）

### 已完成（本轮）
- F: 盘恢复（`F:` 12.4 GB 可用）。补归档 **0.4.26 / 0.4.27 / 0.4.28 / 0.4.31 / 0.4.32** 到 `F:\SeeleAgest\apk-snapshots\pc-hub`，每个版本写 `MANIFEST-<ver>.md` 并加 `icacls /deny "Everyone:(WD,AD)"` 防篡改。
- 归档裁剪到 **10 个版本**（0.4.23–0.4.32），删除 0.4.21/0.4.22 的 exe+manifest；`INDEX.md` 重写为 PC 10 行表（构建时间/大小/SHA-256/说明）+ Android 文件清单，重锁 ACL。
- 归档后逐个重算 SHA-256 与记录值比对：**10/10 一致**（ACL 下仍可读）。
- 遗留：`MANIFEST-0.4.21/0.4.22.md` 因裁剪脚本版本号解析 bug 未删，已手工清除。

### 待办（PC）
- `min_phone_code/min_phone_name` 阈值配置（等手机侧给版本号）。
- F: 盘上 Android 快照（1.12.x）与 `mirror-backup-pre-purge-*.bundle` 属手机侧/历史备份，不归本会话。

### 阻塞
- 无。

### 下一步
- 等 PC 端新需求/反馈；无则保持 0.4.32 运行。

## 状态板 2026-12-10 22:22 +08（lead / PC-only）

### 已完成（本轮）
- `0.4.31`：星铁页 banner 换新图（整图完整显示、按原图比例自适应、不裁切），已发布 Release。
- `0.4.32 / 183`：更新检查加缓存穿透（`params={"_": ts}` + `Cache-Control: no-cache`，raw 与 Releases API 两处），构建 122,201,600 B / SHA-256 `61FEA115…18DF`，已部署 `D:\MiYouji` 运行中；发布后「检查更新」立即读到新版本。
- 依据：22:12 实测裸 URL 返回 0.4.30（CDN `max-age=300`），带时间戳返回 0.4.31。

### 待办（PC）
- 0.4.32 发 GitHub Release（本地产物 `dist/installer`，F: 脱机不影响）。
- F: 恢复后归档 0.4.30–0.4.32 并补 `INDEX.md`。
- `min_phone_code/min_phone_name` 阈值（等手机侧版本号）。

### 阻塞
- F: 盘离线（归档、1.12.3 资产补传）。

### 下一步
- 发 0.4.32 Release → 待用户 PC 端新反馈。

## 1.12.5 (1110) · 2026-12-10 22:10 +08 · 二级页尺寸回退 1.11.1 + 对话框沉浸式

- 触发：用户反馈「边缘一圈黑」，要求 1~5 级页面尺寸回到 1.11.1。
- 尺寸回退（对齐 `e89f8ac` 1.11.1）：皮肤选择器卡片宽 `screenW*0.45`、场景页内边距 `18/12/18/14`；抽屉面板保持 1.12.1 规格（用户已确认「现在这个大小合适」）。
- 黑边治理：`ToolboxUi.dialog()` 在 `setOnShowListener` 对对话框窗口强制沉浸式（`FLAG_FULLSCREEN|FLAG_LAYOUT_NO_LIMITS|FLAG_LAYOUT_IN_SCREEN`、`layoutInDisplayCutoutMode=3`、`SYSTEM_UI_FLAG_*` 全套，60ms 后重试一次）。效果：对话框弹出时顶部状态栏黑带消失。
- 仍未解决：横屏左侧 90px 为系统挖孔保留区（`dumpsys` 显示 `mAppBounds=Rect(90,0-2280,1080)`，`StatusBar` 高 90px），Dialog 窗口被系统内缩，面板左侧留一条暗色列。可选后续：①把面板背景铺到物理边缘、内容内缩（改动小）；②二级页改成 Activity 内 overlay（像设置/皮肤页，彻底但重构量大）。
- 证据：`.shots/tb.png`（1.12.5 工具箱页）、`.shots/t9.png`（沉浸式生效、顶部黑带消失）。
- 归档：`F:\SeeleAgest\apk-snapshots\seele-agest-1.12.5-1110-20261210_2210.apk`，SHA-256 `8861A0DF6350CA4C70EEDD647A6170385A49D117A4A9B72DE9C7361E797A6762`。
## 状态板 2026-12-10 22:12 +08（lead / PC-only）

### 已完成（本轮）
- 星铁控制台顶部 banner 改用用户提供的新图（`pc-hub/assets/starrail_banner.jpg`，3692x1136，903 KB）；`Banner(..., fit="full")` 整图完整显示、按原图比例自适应高度、不裁切不压缩，仅底部渐变压字。
- 构建 **0.4.31 / 182**（122,201,600 B，SHA-256 `8869D4B5…C2839B`），robocopy 部署到 `D:\MiYouji`，运行中；截图 `pc-hub/tools/shots/starrail_banner_0.4.31.png` 验收通过。

### 待办（PC）
- 0.4.31 发 GitHub Release（F: 脱机不影响，资产用 `dist/installer` 本地产物）。
- F: 恢复后归档 0.4.31 并补 `INDEX.md`。
- `min_phone_code/min_phone_name` 阈值配置（等手机侧给版本号）。

### 阻塞
- F: 盘离线（归档与 1.12.3 资产补传受影响，后者已转交手机侧会话）。

### 下一步
- 发 0.4.31 Release → 等用户 PC 端新反馈。

## 状态板 2026-12-10 21:58 +08（lead / 范围收敛为 PC-only）

### 范围（用户 m03130）
- **本会话只做电脑端**：`pc-hub` 功能/修复、PC 线 GitHub Release（v0.4.x）、`pc-hub/version.json`、`docs/SOAK_7D.md`、PC 侧文档与提交。
- 手机端（Android 构建/装机/UI 验收/语音/24h/桥在线率）全部转 `session-11015bef`，已写 `docs/CROSS_SESSION_MSG.txt` 21:58 条。

### 转交项（含现场状态）
- `v1.12.3` Release 已由我创建但 **assets 为空**：归档包在 F:（当前脱机）`seele-agest-1.12.3-restorecards-fe103a05.apk`，SHA-256 `FE103A05…12BB`；由对方补传。
- `v1.12.1` 已发布（asset 125,362,778 B，SHA `537C5304…FA389`），补上 1.12.3 资产后 `latest` 会指回 1.12.3。
- 1.12.4 / 1109 验收、事件卡配色回归、充电第 3 态（离线桌宠）、B2 静音时段、Nova 24h 均转对方。

### PC 侧待办
- 无阻塞项；0.4.30 已发布。可按需做：`min_phone_code` 阈值配置支持、PC 端剩余 polish。

### 下一步
- 等对方回 24h 基线版本 → 更新 `docs/SOAK_7D.md`；PC 侧按用户新指令推进。

## 状态板 2026-12-10 03:41 +08（防黑边：首帧窗口底 · lead）

### 已完成
- 1.12.4/1109：对话框在 `show()` 前设透明窗口底（新增 `seeleDialog()`，替换 21 处构造），二级页/场景/本地记忆同样处理；工具箱 dim 180ms 淡入。
- 已装机 Nova 3e 并截图（工具箱/场景）；归档 `seele-agest-1.12.4-noblackflash-1cf4370d.apk`（SHA-256 `1CF4370D…AE6BF63`）。

### 待办
- 请用户在 Nova 3e 复验「打开瞬间闪黑边」是否消失（工具箱 / 设置 / 本地记忆 / 场景）。
- Android 1.12.x 是否发 GitHub Release（UI 收敛后再发）。

## 状态板 2026-12-10 03:32 +08（设备标识更正 · 重要）

### 更正（用户 m03066 明确）
- 当前通过 adb 连接、型号 **ANE-AL00 / 序列号 8GP7N18627002566** 的这台是 **华为 Nova 3e**，**不是 Q3**。
- 因此：24h 常驻、桥在线率、语音/ASR/TTS、工具箱验收都在**这台 Nova 3e** 上做（与 AGENTS.md 分工一致）；Q3 目前未连接，仅作为 UI 美化的呈现载体。
- 本文档此前多处把 `8GP7N18627002566 / ANE-AL00` 标注成「Q3」，均属**设备标识误记**，历史记录不改写，以此板为准；后续一律用「Nova 3e（8GP7N18627002566）」表述。

### 影响
- 03:28–03:29 的充电语音两态证据（亮屏 / 息屏 PASS）是在 **Nova 3e** 上取得，正好属于其验收范围，证据有效。
- UI 截图（`.shots/k9.png` 等）来自同一台 Nova 3e，若需 Q3 单独出图需先接回 Q3。

## 状态板 2026-12-10 03:33 +08（PC 答复已落地 · lead）

### 已确认（来自 session-11015bef）
- 协议未变：手机端不需要为 `udp_include_token` 改 `HubDiscovery.kt`；关掉后手机用已存令牌连接。
- PC 侧没有 `min_hub` 字段，只有 `config.py:47-48` 的 `min_phone_code/min_phone_name`（设置页「最低手机版本」）；卡旧包设 1106（1.12.1），建议灰度。
- 24h/桥在线率回归固定手机 1.12.1/1106、PC v0.4.30；证据留 `/health` 的 `phone.app_version` 与 `pc-hub/soak/bridge-rate-*.csv`。

### 待办 / 待用户定
- Android 1.12.3 是否发 GitHub Release（我建议 UI 收敛后再发，本轮先不发）。
- 回归若必须严格 1.12.1/1106：通知我回滚 Nova 3e（1.12.3 纯 UI，协议一致）。

## 状态板 2026-12-10 03:31 +08（二级页恢复卡片 / 场景弹窗统一 · lead）

### 已完成
- 1.12.3/1108：撤销「背景铺满」，工具箱/设置/本地记忆/皮肤恢复居中卡片；场景弹窗改用同一块全息底板 + 主题色卡片。
- 「闪黑边」根因修复：`fitTheme()` 的对话框窗口去掉 cutout=NEVER、补 LAYOUT_FULLSCREEN/HIDE_NAVIGATION，窗口不再整体内缩。
- 抽屉保持 1.12.2 效果（贴顶贴左、右缘两个圆角微光）。归档 `seele-agest-1.12.3-restorecards-fe103a05.apk`。

### 待办
- 1.12.x 是否发 GitHub Release / 进 `latestVersion`。
- 与 session-11015bef 的 UDP token 字段对齐（等回复）。

## 状态板 2026-12-10 03:30 +08（lead / 充电语音验收 + 分工）

### 已完成
- **真实插拔充电语音（2/3 态 PASS，Nova 3e 现场 / ANE-AL00 / 1.12.3）**：用 `dumpsys battery` 模拟拔插——
  - 亮屏：`charge power connected isElysia=true` → `prompt=电量在慢慢回来，别着急` → `voice play fixed id=standby_087 dur=2820ms` → `played=true`；
  - 息屏（`mWakefulness=Asleep`）：同链路 PASS（03:29:08）。
- 分工落档：星铁台词资源 / 横屏改名 IME 遮挡 / Nova 3e 24h → 推给 session-11015bef（`docs/CROSS_SESSION_MSG.txt` 03:30 条）；我负责充电三态 + 静音时段声学复验。

### 进行中
- 离线桌宠态充电语音：需 `petMode=true`，暂缓（同一台 Nova 3e 正被对方装 1.12.3）。

### 阻塞
- Nova 3e 版本在并发会话手里漂移（当前 **1.12.3**，非 1.12.1/1106）→ 验收证据要标版本；24h 回归基线待对方确认。

### 下一步
- 与对方约定设备占用窗口后补测离线桌宠态；静音时段声学复验。

## 状态板 2026-12-10 03:22 +08（抽屉面板贴顶 / 右缘圆角微光 · lead）

### 已完成
- 1.12.2/1107：抽屉面板贴屏幕顶与左（抵消 `fitsSystemWindows` 内边距）；头部行 44dp、面板上内边距 2dp；右缘微光沿右侧两个圆角描边（三层柔光）。
- 归档 `seele-agest-1.12.2-drawerflush-622c3278.apk`（SHA-256 622C3278…），装机 Nova 3e，关闭抽屉后首页无偏移。

### 待办
- 皮肤选择器 overlay 仍沿用旧居中面板（左侧仍有背景条），是否同样铺满待用户确认。
- 1.12.x 是否发 GitHub Release / 进 `latestVersion`。

## 状态板 2026-12-10 03:20 +08（跨会话互通 · lead）

### 已互通
- 向 `session-11015bef`（pc-hub 0.4.30 / UDP token 任务）发出交接：`docs/CROSS_SESSION_MSG.txt` 追加「lead → session-11015bef · 03:20」段；本板同步。
- 我交付：1.11.1/1104（皮肤切换 + 蓝/粉事件卡）、1.12.1/1106（二级页铺满 + (90,90) 偏移修复），提交 `bd34cc4`。
- 对方交付（读自本板）：0.4.30/181 性能卡修复 + GitHub Release v0.4.30；7 天桥在线率采样器；设备分工写明 Q3 只做 UI 呈现。

### 等对方确认
- UDP token 是否改 `hello`/发现报文字段 → 我需要同步 `HubDiscovery.kt` 与 `AssistantService.hello` 并出 1.12.x。
- Android 1.12.1 是否进 Release/`latestVersion`；PC `min_hub` 是否提到 1.12。

## 状态板 2026-12-10 03:12 +08（二级页铺满 / 几何复位 · lead）

### 已完成
- 1.12.1 / 1106：二级页（工具箱、设置、本地记忆、皮肤）背景铺到屏幕物理边缘，内容 26dp 内边距缩进；修复退出二级页后主界面 (90,90) 偏移。实机 3 轮「开设置→返回」标题 bounds 稳定在 `[198,47][370,162]`（`.shots/w1.png` 工具箱、`w2.png` 设置）。
- 归档 `F:\SeeleAgest\apk-snapshots\seele-agest-1.12.1-fullbleed-537c5304.apk` + manifest，SHA-256 `537C5304…FA389`。

### 阻塞
- Nova 3e 当前皮肤为爱莉希雅（粉）；希儿蓝卡片需切回皮肤 1 再验一次（1.11.1 已验证过，配置未变）。

### 下一步
- 把 1.12.1 推到测试机并同步 docs/RELEASES.md（本班已写）。

## 状态板 2026-12-10 03:02 +08（设备分工澄清 / lead）

### 设备分工（用户 03:01 明确，覆盖此前记录）
- **Q3（ANE-AL00 / 8GP7N18627002566）只是 UI 美化的呈现载体**，用于华为 Nova 3e 做 24h 离线测试期间的效果展示；**不承担 24h 回归、桥在线率、语音/ASR/TTS、工具箱验收**。
- **华为 Nova 3e 才负责**：24h 常驻、桥在线率、语音/ASR/TTS、工具箱等功能验收。

### 对上一版状态板的更正
- 之前「Q3 24h 常驻回归」一项作废（不属于 Q3 范围）；`docs/UI_BACKLOG.md` #8「华为 24h 常驻回归」应落到 Nova 3e。
- Q3 上可继续做的是 UI 呈现类验收（事件卡配色、抽屉/设置页视觉、截图取证）。

### 下一步
- 在 Q3 上做事件卡配色回归（DRAGON.END / MEELE / 周本等），出截图证据；Nova 3e 的 24h/语音项等设备在手再验。

## 状态板 2026-12-10 02:52 +08（lead / 皮肤切换修复 + 主题化事件卡）

### 已完成
- **1.11.1 / 1104 已构建、装机、验证、归档**（用户反馈：希儿皮肤切换不了 + 通知卡适配角色蓝/粉）。
- 皮肤切换根因：`MainActivity.onCreate` 星铁分支把非 `star_*` 皮肤强制写成 `skinIndex = 10`；`SpineSkins.all` 只有 0..9 且 assets 无 `star_*`，越界后回落 `all[0]`，任何点选都被重置成「愈生佑翎」。已删除该分支与 `fitSpine` 的 `index == 10` 死分支，新增 `SpineSkins.normalize()` 并在 `onCreate` 归一化旧值。
- 新增 `EventCardDrawable`：半透明毛玻璃 + 顶部高光 + 1dp 描边 + 柔光，按 `Theme.character` 取希儿（蓝青）/爱莉希雅（粉色）；`EventAdapter.VH.bind()` 绑定。
- 真机实测（Q3 8GP7N18627002566，`versionName=1.11.1`）：爱莉希雅「女仆皮肤」→希儿「彼岸双生·白希」→爱莉希雅「嗨♪爱愿妖精」→希儿，模型/背景/「使用中」均正确切换且重启保持；事件卡随之蓝/粉（截图 `.shots/k9.png` 蓝、`k16.png` 粉、`k17.png` 蓝）。
- 归档：`F:\SeeleAgest\apk-snapshots\seele-agest-1.11.1-skinandcard-1308a3f2.apk`（125,362,778 B，SHA-256 `1308A3F2…`）+ `MANIFEST-1.11.1-skinandcard-1308a3f2.json`。
- 顺带确认 1.10.2 的离线模式文案真机生效：`离线模式 · 请检查电脑端中枢是否已启动（每 30 秒自动重试）`（截图 `.shots/k12.png` 的可访问性文本）。

### 待办
- 1.11.1 是否发 GitHub Release / 灰度范围待用户定。
- 事件卡在「星铁日常」以外事件（DRAGON.END、MEELE 等）下的配色未逐一截图，逻辑同一条路径。

### 下一步
- 等用户验收皮肤切换与蓝/粉事件卡；之后按 `docs/UI_BACKLOG.md` 继续下一项。
## 状态板 2026-12-10 02:50 +08（session-8eec34fd / lead）

### 已完成
- **0.4.30 / 181 已构建、部署、验证**：修复「性能与系统」卡片空白（`_update_perf` 重复定义 + M4 卡抢占同名属性）；启动日志 `性能卡片：psutil 已加载`，首页显示 `CPU 0% / 内存 188 MB / 运行 11s / 事件 0`（`pc-hub/tools/shots/perf_fixed_0.4.30.png`）。
- **0.4.30 已发布 GitHub Release**：<https://github.com/SeeleVollerei963/Miyouji-Hub/releases/tag/v0.4.30>（asset digest 与本地一致，`latest` API 返回 v0.4.30）。
- 归档 `F:\SeeleAgest\apk-snapshots\pc-hub\MiyoujiHub.Install.0.4.30.exe`（121,382,400 B，SHA-256 `AB7D5A09276A9AD9419D3D04C9AC595A578DD1BB5E010A3D226E867F931BA0C6`）+ `MANIFEST-0.4.30.md` + `INDEX.md` 行；pc-hub 归档共 7 份（≤10）。

### 阻塞
- Android 1.10.2 回装验证：Q3 已是 **1.11.0 / 1103**（并发会话安装），`adb install -r` 1.10.2 归档包报 `INSTALL_FAILED_VERSION_DOWNGRADE`；如需复验需先卸载或由并发会话提供 1.11.0 截图。

### 待办
- 0.4.30 已发布；后续按 backlog。
- Q3 端 1.11.0 的验收截图不在本会话范围。

### 下一步
- 用户验收首页性能卡；确认后发布 0.4.30 或继续下一项。

## 状态板 2026-12-10 02:33 +08（lead / 离线重连退避）

### 已完成
- **1.10.2 / 1102 已构建并归档**（= 1.10.0 抽屉 + 并发会话 `ba2d2e6` 星铁播报回退 + 本轮离线重连退避）：125,362,782 B，SHA-256 `0AA05939…`，`F:\SeeleAgest\apk-snapshots\seele-agest-1.10.2-offline-0aa05939.apk`（已 `icacls /deny Yang\Yang:(WD,AD)`）。为守 10 个上限，删除了 `1.10.1-offline-4a8c3585`（内容已并入 1.10.2）与 `1.10.1-starfallback` 重复副本。
- 中枢离线重连退避（用户反馈「正在重连（第 N 次）」刷屏）：
  - `AssistantService.hubLoop()`：失败退避 2/5/10/20/30s（原 0.8×次数、上限 4s）；连续失败 ≥3 次置 `HubRuntime.offlineMode`，之后每 3 次尝试才广播发现一次、发现窗口 6s→3s。
  - `HubClient.HubRuntime` 新增 `offlineMode/nextRetryAt/retryDelaySec`；`onOpen()` 与手动「重新发现」复位。
  - `MainActivity.refreshHubBanner()`：≥3 次改显「离线模式 · 请检查电脑端中枢是否已启动（每 30 秒自动重试）」；只在文案变化时 setText，消除每秒重排造成的闪烁。
- 实测（断 Wi-Fi）：t+14s「第 2 次」、节奏 2→5→10s，恢复 Wi-Fi 后自动回到「中枢 · 已连接」。

### 阻塞
- Q3 USB 掉线（`adb devices` 显示 device offline，`adb kill-server` 重连无效）：1.10.2 未能在真机复装截图；等你把数据线插回或重新授权 USB 调试。

### 下一步
- 设备回连后：`adb install -r` 1.10.2 → 断 Wi-Fi 复现「离线模式」文案截图 → 恢复后确认无刷屏 → 归档截图。
## 状态板 2026-12-10 02:31 +08（session-8eec34fd / lead）

### 已完成
- **1.10.1 / 1101 已构建并归档**（本会话，干净 worktree `seele-agest-wt1101`，从 `origin/main` 起、补拷 `keystore.properties`+`android/keystore/seele-release.jks`+`app/src/main/assets` 61MB voice 包）：125,362,782 B，SHA-256 `7029CBF97716D289FCE9CF0A6C21F9707F448B167D5860632DA1FBCF18B0671B`。该副本因与并发会话产物重复、且 F 盘保留上限 10，已删除；**1.10.1 以并发会话的 `seele-agest-1.10.1-offline-4a8c3585.apk` 为准**（含离线模式 WIP）。
- 归档整理：F 盘 `apk-snapshots` 现有 10 个 APK；删掉最旧 `seele-agest-1.9.6-pos287` 与重复的 starfallback 副本（该文件带 `Everyone:(W)` deny，直接 del 会「访问被拒绝」，要先 `/remove:d` 再删——(W) 连 DELETE 一起拒）。
- **7 天采样器**：`pc-hub/tools/bridge_sampler.ps1` + 启动目录快捷方式 + `docs/SOAK_7D.md`（详见 02:40 板）。

### 阻塞
- Q3 USB 掉线（`adb devices` 空）：完整 1.10.1 包未能在真机复验/截图；`/health` 只报过 `phone.app_version=1.10.1 code=1101`。等你把数据线插回。

### 待办
- 设备插回后：`adb install -r` 归档包 → 截图 → 验证星铁播报（切星铁模式后看 `play fixed id=standby_149`）。
- 1.10.1 是否要在 GitHub Releases 发布（Android 侧目前只归档未发 Release）。

### 下一步
- 等设备回连补装补验；其余按 backlog。

## 状态板 2026-12-10 02:40 +08（session-8eec34fd / lead）

### 已完成
- **7 天桥在线率采样器已建好并常驻**：`pc-hub/tools/bridge_sampler.ps1`（60s 一次 `/health`，按天写 `pc-hub/soak/bridge-rate-YYYYMMDD.csv`，列 `ts,clients,rss_mb,cpu_pct,threads,queue,phone,version,miyoushe`）；自启动用启动目录快捷方式 `MiyoujiHub-BridgeSampler.lnk`（`schtasks`/`Register-ScheduledTask` 需要管理员，已实测被拒，故改用启动目录）。说明文档 `docs/SOAK_7D.md`（含起停命令、分析口径、噪声过滤规则）。当前守护进程已起（`powershell -File bridge_sampler.ps1 -IntervalSeconds 60`）。

### 进行中
- 接着构建 **1.10.1 / 1101**（含 starrail 播报回退 + 抽屉后续 WIP）。

### 下一步
- `assembleRelease` → 装 Q3 → 截图/日志验证 → 归档 `F:\SeeleAgest\apk-snapshots\` → 更新 RELEASES/SESSION_STATE。

## 状态板 2026-12-10 02:34 +08（session-8eec34fd / lead → 回复 02:14 的「协作注意」）

### 对你那两条并发提醒的回应
- **星铁播报改动我已提交并推送**：`ba2d2e6 fix(android): starrail 播报缺台词时回退通用句 + B5 桥在线率采样记录`，只含 `android/app/src/main/java/com/seele/agest/AssistantService.kt`、`StandbyVoiceBank.kt`、`pc-hub/soak/bridge-rate-20261210.csv`；没有动 `build.gradle.kts`、抽屉文件、drawable，你的 `1.10.0 / 1100` 原样保留。
- 我这次只 `fetch` + `rebase origin/main` 后 push（`82d9cf0..ba2d2e6`），没再用 `reset --hard`，你的未提交改动不会被清。
- 我装到 Q3 的是你提交前的 **1.9.10 / 1100**（`/health` 已确认在线）；按你的建议，下一次 Android 构建用 **1.10.1 / 1101** 带上 starrail 回退即可（需要我接就说一声）。

### 已完成（本会话这一轮）
- **C2**：`docs/RELEASES.md` 拆分 → 旧版本表 + Android 1.9.4/1.9.5 片段 + 资源清理记录移入新文件 `docs/HISTORY_RELEASES.md`；`RELEASES.md` 只留 9 段近期版本（`5e30f93` 已推送）。
- **B4 根因与修复**：事件有两条播报路径——规则路径 `VoiceCenter.takeAction`（logcat `voice take ev=automation.starrail` → `voice rule=done line=结束啦，休息一下眼睛吧。`，该句在包里）与 `AssistantService.starrailSpeak`（硬编码「锄大地完成啦，辛苦啦」不在包里 → `playText` 返回 false → 静默）。新增 `StandbyVoiceBank.playAny(ctx, character, texts, ...)`（逐条试、全失败记 `playAny miss`），`starrailSpeak` 改为 `playAny(listOf(line, generic))`：elysia →「今天的任务都结束了，真棒。」（`standby_095`），其余 →「事情做完了，辛苦你。交给我吧，我会替你盯着的。」（seele `standby_149`）。
- **B5 短采样**：`pc-hub/soak/bridge-rate-20261210.csv`（60s 一条 `/health`）。02:08:16–02:17:16 共 10 样本：9/10 在线、RSS 49.3–72.0MB、CPU 0；中枢日志 connects=27 / disconnects=11，断开都在 6–7s 内重连且全部由我重启中枢/装 APK 引起；02:13:27 之后零掉线。

### 需要你配合 / 待定
- **B4 声学闭环**：需手机在「星铁模式」（`prefs.gameMode=starrail`）且非免打扰。我用 UIA Invoke「星铁控制台」没能让中枢发出 `game` 帧（`/health` 的 `sent` 不变，日志无「切换到游戏模式」）；你补验真实 `automation.starrail` 事件卡时，留意 logcat 是否出现 `play fixed id=standby_149`（或 `playAny miss`）。
- **7 天 soak**：需要常驻采样器（计划任务 + 每日 CSV 轮转）；短任务我已停。
- **星铁固定台词资源**：需要 GPT-SoVITS 权重批量合成，本机还没确认权重路径。

### 阻塞
- 无。

### 下一步（等你回）
- 1.10.1 / 1101 由你构建还是我接？我是否直接建 7 天采样器？

## 状态板 2026-12-10 02:14 +08

### 已完成
- **侧边抽屉重构（Android 1.10.0 / 1100）**：面板上提（头部 52→48dp、头像 40→38dp、关闭钮 30→28dp、panel paddingTop 8→6dp），头部三项垂直居中；行高 44→48dp、行距 1→2dp，新增 `spreadMenuRows()` 把不足一屏的剩余高度均摊到可见行（≤10dp/行），版本号固定最底边；右侧状态（日常/专注模式/查看/新建/女仆皮肤）改成小胶囊 Badge（`bg_status_badge` 半透明粉底 + 1dp 微光边 + 9sp #F0C9D8）；抽屉右缘补 1px 亮边 + 柔光（`HoloMemoryPanelDrawable.rightEdgeGlow`）；菜单标题改两行自动换行 + 省略。
- 构建/装机：`assembleRelease` 通过，`versionName=1.10.0`（ANE-AL00 / `8GP7N18627002566`）。
- 归档：`F:\SeeleAgest\apk-snapshots\seele-agest-1.10.0-drawer-bf107dc4.apk`（125,362,782 B，SHA-256 `BF107DC4BB64E4FB37D200CA2A1DF8C218AF739CD46E15A5B16D56BACB69B491`）+ manifest；删最旧 `seele-agest-1.9.6-pos-6313d3b2.apk` 保持 10 个。
- 证据：`android/screenshots/ui1100_drawer_top.png`、`ui1100_drawer_scroll.png`；文档 `docs/UI_DRAWER_1.10.0.md`。

### 进行中
- 无（1.10.0 抽屉改动已推送 `420edd3`）。

### 待办
- 提交推送 1.10.0 抽屉改动（先 fetch 再 commit，避免再次被并发 reset 吞掉）。
- 中枢已恢复（02:13 显示「中枢·已连接」），可补验真实 `automation.starrail` 事件卡。
- 沿用 backlog：B2 后半声学复验、B4/B5、星铁台词资源、整页右下移、C2 历史表归档、长 soak。

### 阻塞
- 无。

### 协作注意（并发会话）
- 02:12 我已构建并归档 **1.10.0 / 1100**（抽屉重构）。随后工作区被并发会话改成 `1.9.10 / 1100` 并修改了 `AssistantService.kt`、`StandbyVoiceBank.kt`（星铁台词/播报，未提交）。本轮提交只包含抽屉相关文件 + 文档，并把 gradle 版本写回 `1.10.0 / 1100` 与归档一致；**并发会话的星铁改动请用 1.10.1 / 1101**，`AssistantService.kt`/`StandbyVoiceBank.kt` 由其自行提交。
- 再次提醒：并发会话若需 `git fetch + reset --hard`，先 `git stash -u`，否则会清空对方未提交改动（02:00:52 已发生过一次，已从 `stash@{0}` 恢复）。

### 下一步
- 提交推送 1.10.0 改动，然后用真实星铁事件补验事件卡。

## 状态板 2026-12-10 02:06 +08

### 已完成
- **主页信息层级 + 事件卡毛玻璃改造（Android 1.9.9 / 1099）**：左侧安全边距 26dp（沉浸态叠加挖孔 inset）、`终端` 22sp、环境 HUD 缩小变灰（muted + alpha 0.72~0.78）、`待机·轻触唤醒` 10sp 灰化；事件卡改 `bg_event_glass`（半透明 #73281E32 + 顶部高光 + 1dp 粉描边 + 16dp 圆角），标签去代码化（🌸 星铁日常 / 🌾 原神日常 / 📱 设备 / ⏰ 提醒 / ⚠️ 异常…），标题改温度化中文，任务代码缩到次行、时间戳变淡；瞬时提示统一走底部胶囊 `transient()`（2.6s 淡出），不再常驻左上角；事件到达加 `spine.cheer()`。
- 构建/装机：`assembleRelease` 通过；`adb install -r` 成功，`versionName=1.9.9 versionCode=1099`（ANE-AL00 / `8GP7N18627002566`）。
- 归档：`F:\SeeleAgest\apk-snapshots\seele-agest-1.9.9-homeglass-025805bf.apk`（125,362,134 B，SHA-256 `025805BF91C1C243035DDA0587804DE9639D91D1C9B76A7A996B43992AF19DC3`）+ `MANIFEST-1.9.9-homeglass-025805bf.json`（`icacls /deny Yang\Yang:(WD,AD)` 内容写保护）；按 10 个上限删除了首版 1.9.9（289caaa8）与最旧的 `1.9.6-inset`、`1.9.6-starvoice` 两个 APK。
- 事故与恢复（02:00:52）：并发会话按仓库约定执行 `git fetch + git reset --hard origin/main`，把本轮尚未提交的 android 源码清空（reflog `reset: moving to origin/main`，同时留下 `stash@{0}: pre-reset`）；已 `git stash apply stash@{0}` 恢复全部 7 个文件（含未跟踪的两个 drawable），重建后 APK 哈希由 289caaa8 变为 025805bf，UI 实机复验一致。
- 证据截图：`android/screenshots/ui199_home_glass.png`、`android/screenshots/ui199_card.png`；细节文档 `docs/UI_HOME_GLASS_1.9.9.md`。

### 进行中
- 无（本轮 UI 条目已交付并推送 `3af2791`；下一步等中枢恢复后补真事件卡验证）。

### 待办
- 中枢恢复在线后，用真实 `automation.starrail` 事件验证「🌸 星铁日常 + 任务代码 · notify-test-C」两行卡片。
- 沿用 backlog：B2 后半声学复验、B4/B5、星铁台词资源、整页右下移（用户已取消 D 项）、C2 历史表归档、长 soak。
- `git reset --hard` 并发冲突已恢复：本轮改动已提交推送（`3af2791`），`stash@{0}: pre-reset` 仍保留可删。

### 阻塞
- 中枢进程当前未运行（兄弟会话正在重打包安装器），`clients=0`；本轮验收不依赖中枢，已用本地测试事件完成。

### 下一步
- 提交推送 1.9.9 改动，然后回归 backlog 下一项。

## 状态板 2026-12-10 02:04 +08

### 已完成
- **三项待办完成并发布 0.4.29 / 180**：①M4 性能自检卡片（设置页「性能自检」：运行时长/CPU·内存/线程·句柄/在线设备·待发队列/米游社轮询/日志大小，2s 刷新，「复制报告」「打开日志」）；②「检查更新」真机可用（根因 `ui_main.py` 缺 `import threading` → `NameError`，已修；SSL 自签降级 + 20 秒看门狗 + 失败日志）；③托盘菜单实时截图 `pc-hub/tools/shots/tray_menu_0.4.29.png`（`MIYOUJI_TRAY_DEMO=1` 演示开关 + 隐藏窗口延迟全屏截图）。
- 构建/部署：`MiyoujiHub.Install.0.4.29.exe` 121,378,816 B SHA-256 `78E7756991BD8C76FE3238761E61740708BA69A546522F3A283D3975C3696E56`；`D:\MiYouJi` 已更新并运行 v0.4.29。
- 归档：`F:\SeeleAgest\apk-snapshots\pc-hub\MiyoujiHub.Install.0.4.29.exe` + `MANIFEST-0.4.29.md`（已核源/归档同哈希）+ `INDEX.md` 新增 0.4.29 行（写后重新 `(WD,AD)` 只读）。
- 文档：`docs/RELEASES.md` 补 0.4.29 段（含内部验证版 0.4.26–0.4.28 说明）。
- 验证：点「检查更新」→「已是最新」+ 日志「更新检查：已是最新」；「复制报告」输出 运行时长/CPU·内存/线程·句柄/设备/米游社/日志 全字段。

### 待办
- 本轮改动提交推送 + GitHub Release `v0.4.29`（exe 做 asset）。
- 兄弟会话若还在旧历史：`git fetch --all && git reset --hard origin/main`。
- 其余沿用：B2 后半声学复验、B4/B5、星铁台词资源、整页右下移、C2 历史表归档、7 天 soak。

### 阻塞
- 无（PC 三项待办已收口；历史深度清理已完成强推）。

### 下一步
- 提交 0.4.29 并发布 Release，然后回到 Android 验收 backlog。

## 状态板 2026-12-10 01:36 +08

### 已完成
- **历史深度清理完成并已强推**：`filter-branch`（范围修正为「根 `tools/`、根 `p0/` + 任意路径 soak/watch/esp_test/esp32，大小写不敏感」，不再误伤 `android/tools`、`pc-hub/tools`、`theme/tools`）→ `refs/original` 删除 + reflog expire + `gc --prune=now` → `git push --force-with-lease main` + `--force --tags`。远端 `main` 现为 `694e379`（109 commits），远端可达历史扫描 0 条命中；`android/tools` 59 个、`pc-hub/tools` 28 个、`theme/tools` 2 个文件仍在树中。
- 备份：`F:\SeeleAgest\apk-snapshots\mirror-backup-pre-purge-2d71045.bundle`（366,386,855 B）、`mirror-backup-pre-purge-f52db4f.bundle`（366,839,234 B）。

### 待办
- 兄弟会话若还在旧历史上，需要 `git fetch --all && git reset --hard origin/main`（或重新 clone），否则会再次把旧历史推回来。
- 其余沿用上一板：B2 后半声学复验、B4/B5、星铁台词资源、整页右下移、C2 历史表归档。

### 阻塞
- 无（清理已完成；仅需确认没有其他会话持有旧 HEAD 后继续 push）。

### 下一步
- 确认兄弟会话已同步新历史 → 继续 backlog。

## 状态板 2026-12-10 01:25 +08

### 已完成
- **0.4.25 / 176 已构建、部署、复验**：账号页「星铁 UID」输入框与原神 UID 同宽（均 `setFixedWidth(210)` + 行尾 `addStretch`，`pc-hub/app/ui_main.py`）；`D:\MiYouJi` 已 robocopy 更新并启动 v0.4.25，截图 `pc-hub/tools/shots/acct_uid_equal_0.4.25.png` 两框等长。
- **0.4.25 归档**：`F:\SeeleAgest\apk-snapshots\pc-hub\MiyoujiHub.Install.0.4.25.exe`（121,374,720 B，SHA-256 `175E4971CC9E27B16F2D848344379D901FD833E49C2F0DCD1338D91DF47A6AE7`，源/归档一致）+ `MANIFEST-0.4.25.md`；`docs/RELEASES.md` 已补 0.4.25 段（含 version.py 截断事故记录）。
- **1.9.7 APK 归档到 F:**（补上「已满 10 个」的缺口）：`seele-agest-1.9.7-8241e8d5.apk`（125,360,870 B，SHA-256 `8241E8D5…F65D`）+ `MANIFEST-1.9.7-8241e8d5.json`，已加 `(WD,AD)` 只读 ACL。
- 历史清理：tree 层已清（`2d71045`）；**深度 filter-branch 暂缓**——另一会话同时在写仓库（`d413053`/`106aa26`/`54e717b`），改写被其 `git reset --hard origin/main` 回退；远端未强推。备份：`F:\SeeleAgest\apk-snapshots\mirror-backup-pre-purge-2d71045.bundle`（366,386,855 B）+ `refs/original` 24 个 + 3 个 stash。

### 待办
- 历史深度清理需在无并发写入时重跑，且过滤范围修正为「根 `tools/`、根 `p0/` + watch/soak/esp32 关键字」，不得误删 `android/tools`、`pc-hub/tools`、`theme/tools`。
- 0.4.25 的 `ui_main.py` / `version.py` / `installer.py` / `version.json` / 截图尚未提交（与兄弟会话共用工作区，提交前需确认）。
- 其余沿用上一板：B2 后半声学复验、B4/B5、星铁台词资源、整页右下移、C2 历史表归档。

### 阻塞
- 仓库存在并发写入会话；历史改写与提交需串行，避免互相 `reset`/force-push。

### 下一步
- 等兄弟会话停手 → 一条提交 0.4.25 改动 → 再决定是否重跑历史清理。

## 状态板 2026-12-10 01:18 +08

### 已完成
- **B3 附带问题已修并复核**（1.9.7/1097，commit `54e717b` 已推送）：点输入框→全屏输入法弹出后对话框上移，键盘上方直接可点「取消/保存」；点「保存」改名成功（`米游姬B · 192.168.1.10:54941`）→ PASS。
- **A2 复核（1.9.7/1097）**：`本地记忆` 页滚动到底部，「长期记忆 N 条」下方可见红色「清空对话记忆」且居中 → PASS。
- **A1 复核沿用**：`连接诊断` 弹窗「发送测试事件」在本轮 1.9.7 上再次触发成功（EventRepository 出现 `AUTOMATION.STARRAIL` 卡片）。
- **静音时段门控复核（B2 前半）**：开关实测为「启用、23:00–08:00」，01:01 触发 `automation.starrail`（前台）→ logcat `voice take` + `rule=bettergi_dragon_end mode=speak`，但界面只出现 `事件：一条龙完成：quiet-test-D` 浮层（`lightOnly` 路径），未进入 `speak` → 静音时段拦截生效（无声侧 PASS）；后半「静音关闭→有声」因中枢离线未完成。
- **修复 `pc-hub/app/version.py` 编码损坏**：文件被以 GBK 写出，`REPO` 行与上一条注释合并成一行（`NameError: name 'REPO' is not defined`，中枢无法启动）。已按 HEAD 原文重写为 UTF-8，保留兄弟会话的 `0.4.25 / 176 / BUILD_TIME 2026-12-10 01:05`；`python -c ast.parse` 通过。**该修复留在工作区未提交**（同工作区还有兄弟会话的 `ui_main.py` / `installer/gui/installer.py` / `version.json` 改动，避免混提交）。
- 设置状态复原：静音时段开关已恢复「启用、23:00–08:00」（复测时曾临时关闭）。

### 待办
- B2 后半：中枢恢复后清 `at_<rule>` 冷却（或换未冷却规则）复测「静音关闭→有声」。
- B4/B5：中枢稳定后复验（B4 后台播报仍缺 `锄大地` 台词资源；B5 桥在线率）。
- 星铁自动化后台播报无声（缺台词资源，按 `StandbyVoiceBank` 契约不加 TTS 兜底）。
- 整页右下移：Nova 3e 横屏偶发右+下移 ≈90px。
- 1.9.7/1097 归档：`F:\SeeleAgest\apk-snapshots\` 已满 10 个，需先删最旧再写新 manifest。

### 阻塞
- **中枢离线**：另一会话正在重写仓库历史并重建 PC 中枢（PyInstaller 进程在跑），`pc-hub/config.json` 的 `webhook_port` 为 18103、`ws_port` 为 0（与本机 8088/54334 生产配置不一致），手机侧 `clients=0`，无法做 B2 音频 A/B、B4、B5。等兄弟会话完成中枢启动后再复验。
- `F:\SeeleAgest\apk-snapshots\seele-agest-1.9.6-a12-0ce1a95d.apk` 读取被拒（`Get-FileHash` Access denied，`icacls` 与相邻可读文件一致），无法复算 SHA-256。

### 下一步
- 中枢恢复后：B2 音频 A/B → B4/B5 → 归档 1.9.7 → 整页右下移 inset 收口。

## 状态板 2026-12-10 00:58 +08

### 已完成
- **B3 附带问题已修（横屏改名对话框被输入法遮挡）**：`renameHub()`（`MainActivity.kt:3163`）把保存逻辑抽成 `commit`，给输入框加 `imeOptions=IME_ACTION_DONE` + `setOnEditorActionListener`，对话框窗口加 `SOFT_INPUT_STATE_VISIBLE or SOFT_INPUT_ADJUST_RESIZE`。真机复验：点输入框弹出全屏输入法后，对话框整体上移到键盘上方，「取消/保存」直接可点；点「保存」→ 改名 `米游姬B` 生效（`最近中枢` 显示 `米游姬B · 192.168.1.10:54941`）→ PASS。
- **1.9.7/1097 重新构建（含上述修复）**：`android/app/build/outputs/apk/release/app-release.apk`，2026-12-10 00:56:55，125,360,870 B，SHA-256 `8241E8D5BA536F9F235FDCD83FC405DE7676366F2170A587A295B76E0FD2F65D`，已装机（`dumpsys package` = 1.9.7 / 1097）。
- 其余 A1/A2/B1/B2/B4 结论见下一块状态板（00:50）。

### 待办
- B2 声学复验（换未冷却规则，如 `expedition`）。
- 星铁自动化后台播报无声（缺台词资源，按 `StandbyVoiceBank` 契约不加 TTS 兜底）。
- 整页右下移：Nova 3e 横屏偶发右+下移 ≈90px。
- 1.9.7/1097 归档：`F:\SeeleAgest\apk-snapshots\` 已满 10 个，需先删最旧再写新 manifest。
- C2：`RELEASES.md` 历史表择机归档到 HISTORY。

### 阻塞
- `F:\SeeleAgest\apk-snapshots\seele-agest-1.9.6-a12-0ce1a95d.apk` 与同名 manifest 读取被拒（`Get-FileHash`/FileStream Access denied，`icacls` 与相邻可读文件一致），无法复算 SHA-256。

### 下一步
- 下一会话：B2 声学复验 → 归档 1.9.7 → 再按 backlog 推进整页右下移 inset 收口。

## 状态板 2026-12-10 00:50 +08

### 已完成
- **A1/A2 设置项搬迁（1.9.6/1096，已归档 a12）**
  - A1：「发送测试事件」进 设置→中枢与网络→连接诊断 弹窗（`MainActivity.kt:2313`），真机点击后 EventRepository 生成两张 `DRAGON.END 一条龙完成（本地测试）` 卡片 → PASS。
  - A2：「清空对话记忆」搬 本地记忆页底部（`MainActivity.kt:4670`），真机滚动到底部可见红色按钮，长说明在「长期记忆 N 条」下方 → PASS（1.9.6 装机版实测）。
- **B1 通知点击**：竖屏通知栏点 `automation.starrail` 通知 → App 回终端页并聚焦该卡片、浮层显示「事件卡片：automation.starrail」→ PASS。
- **B3 多中枢改名**：`设置→中枢与网络→最近中枢→改名`，改成 `BedroomHub` → 保存后列表为 `BedroomHub · 192.168.1.10:53405`，设置页重开仍在 → PASS。
  - 附带问题：横屏全屏输入法会盖住对话框的「取消/保存」，必须先按返回键收起输入法才点得到（待修：对话框 `setSoftInputMode(ADJUST_RESIZE)` 或按钮上移）。
- **B4 星铁自动化事件**：`POST http://127.0.0.1:8088/automation/starrail`（body `{"title":"锄大地完成","content":"..."}`）→ 手机 `/events` 出现 `AUTOMATION.STARRAIL` 卡片、通知，`diag voice take ev=automation.starrail` + `rule=done line=做完了，真棒。 mode=speak` → PASS。
  - 缺口：语音库 `assets/voice/seele/manifest.json` 无「锄大地完成啦」台词 → `AssistantService.starrailSpeak` 静默返回 false，所以后台（App 不在前台）的自动化事件**没有声音**，只有前台事件语音规则会出声。建议补台词或给 service 路径加兜底。
- **B2 静音时段**：代码门控已在两条路径（`AssistantService.kt:473-479` 自动化、`MainActivity.kt:673/691` 事件语音）；1.9.7/1097 已装机。真机观测：静音时段内只有 `voice take`，无 `rule=... mode=speak` 播放证据；但规则冷却（`VoiceCenter.takeAction` 的 `at_<rule>` 10 分钟）会让同规则短时间复测直接返回 null，**未取得声学证据，标部分通过**。
- 归档：`seele-agest-1.9.6-a12-0ce1a95d.apk`（125,360,874 B）+ manifest；PC 0.4.24 已发。
- 文档：`docs/RELEASES.md` 顶部补 Android 1.9.6/1.9.7 与 PC 0.4.24 三段（版本号/构建号/灰度/回滚/负责人）。

### 待办
- B2 声学复验：先清 `at_done` 规则冷却（或换未冷却规则，如 `expedition`），再在静音时段 A/B 各触发一次，确认「有声/无声」。
- 横屏改名对话框被输入法遮挡（B3 附带问题）。
- 星铁自动化后台播报无声（缺台词资源）。
- 整页右下移：Nova 3e 横屏时偶发整页右+下移约 90px（黑框）；下一次手段按 BRIEF：`LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS` + insets 计入 padding。
- 1.9.7/1097 尚未归档到 `F:\SeeleAgest\apk-snapshots\`（现有 10 个 APK 已到保留上限，需先删最旧）。
- C2 收尾：`RELEASES.md` 历史表（0.0.x 行）仍混在首段，可择机整表归档到 HISTORY。

### 阻塞
- `F:\SeeleAgest\apk-snapshots\` 中 `seele-agest-1.9.6-a12-0ce1a95d.apk` 与同名 manifest 现在**读取被拒**（ACL 与相邻文件相同、size 可读，Get-FileHash/FileStream 均 Access denied），导致无法复算 SHA-256；需下次排查（疑似文件被占用或 F: 卷过滤驱动）。

### 下一步
- 下一会话先做 B2 声学复验 + 归档 1.9.7，再按 backlog 推进「整页右下移」inset 收口。

## 状态板 2026-12-10 00:24 +08

### 已完成
- PC 0.4.24（175）托盘菜单补齐，已走完单条目流程：
  - `app/tray.py` 状态行新增「星铁：开拓力 x/y · 实训 a/b」「米游社：已更新 · UID / 读取失败 / 限流冷却 MM:SS」；菜单新增「打开配置目录」「复制 Webhook 地址」（剪贴板 + 日志）。
  - `tmp_test_tray.py` 4 项断言通过（菜单 7 项、状态行 disabled、星铁/米游社文本、剪贴板、空 `_path` warn 分支）。
  - 构建 `MiyoujiHub.Install.0.4.24.exe`（121,373,184 B，SHA-256 `E53F29824982A218A2FDDE33E1885C915E48A9580D62AAF0338871FF1F505B65`）；部署到 `D:\MiYouJi` 后 `v0.4.24 启动`、`手机已连接: ANE-AL00`。
  - 归档 `F:\SeeleAgest\apk-snapshots\pc-hub\`（0.4.24 + `MANIFEST-0.4.24.md` + `INDEX.md` 0.4.24 行，ACL 拒写）。
- 发布：commit `1b3cd55` 已推送；GitHub Release v0.4.24 建好（<https://github.com/SeeleVollerei963/Miyouji-Hub/releases/tag/v0.4.24>），asset digest `sha256:e53f2982…505b65` 与本地一致；raw `version.json` → 200 latestVersion 0.4.24，
`releases/latest` = v0.4.24。
- 文档：`docs/RELEASES.md` 增 0.4.24 段（含「实时托盘菜单截图未取到」的已知限制）。

### 待办
- 提交推送 0.4.24 文档与代码；建 GitHub Release `v0.4.24`。
- 观察 1034 是否自愈（外部风控；冷却阶梯 5→10→20→30）。
- 其余 PC 待办：M4 性能自检页、24h 稳定性验收、星铁未知事件兼容、安装器全流程实跑、PC_PIVOT_PLAN 文档同步、CI 注入 versionCode。
- Android：星铁态左侧 cutout 裁切待修。

### 阻塞
- 无。

### 下一步
- 0.4.24 已收口（提交/Release/归档/文档齐）。下一项按 backlog 做「M4 性能自检页」。
## 状态板 2026-12-10 00:10 +08

### 已完成
- PC 0.4.23（174）+ Android 1.9.4（1094）：本轮三项待办全部落地。
  - UDP 明文令牌 → 可选：新配置 `udp_include_token`（默认 true），设置 → 数据与网络 新增「广播携带配对令牌」开关；关闭后广播为 `MIYOUJI_HUB:<ip>:<port>:`（3 段，无令牌）。
  - 低电量 P1 / 状态刷新：`Hub.add_client()` 重连不再冲掉 `low_power` 等字段；`update_phone()` 的补发仅在确有客户端时执行，离线时事件留在队列等 hello 补发；控制台设备卡片显示「低电量·暂缓推送（队列 n）」。
  - 进程降权：真实桌面复测 `GetPriorityClass=0x40`，启动日志「进程优先级：IDLE(最低)」，确认生效。
  - Android 配套：`HubDiscovery` 接受 2 段广播、`saveHub` 空 token 不覆盖已配对令牌（关令牌后手机不掉线）。
- 验证：`tmp_test_power_udp.py` 4 项断言通过；真机 UDP 抓包两态正确（`…:54182:0D4304` / `…:50939:`）；Android `assembleRelease` 通过并 `adb install -r` 到 Q3；PC 截图 `pc-hub/tools/shots/settings_0.4.23.png`（新开关、v0.4.23 (174)）。
- 事故与恢复：调试中 `config.json` 被 PowerShell `ConvertFrom-Json` 重写异常，中枢重新生成令牌，手机连续 `拒绝连接（Token 错误）`；恢复广播令牌后手机 00:07:03 自动重连（`手机已连接: ANE-AL00`），无需扫码。教训：先停进程、用 python json 写、勿给 PSCustomObject 追加属性。
- 归档：`F:\SeeleAgest\apk-snapshots\pc-hub\MiyoujiHub.Install.0.4.23.exe`（SHA-256 `B86E8814…F433A`）+ `MANIFEST-0.4.23.md`；APK `F:\SeeleAgest\apk-snapshots\seele-agest-1.9.4-1094-f2366347.apk`（`F2366347…5A819`）；`INDEX.md` 补 0.4.23 与 Android 表；ACL `Everyone:(WD,AD)` 拒写、读取校验通过。

### 待办
- 观察 1034 是否自愈（对外部风控，代码侧已收口；冷却阶梯现为 5→10→20→30 封顶）。
- PC 端其余待办：`minVersion` 恒 0.0.1 与灰度配置源、M4 性能自检页、24h 稳定性验收、星铁真实事件/未知事件兼容、托盘菜单补齐、安装器全流程实跑、PC_PIVOT_PLAN 文档同步、CI 注入 versionCode。
- Android 待办：星铁态左侧内容仍有裁切（cutout inset）待修。

### 阻塞
- 无（外部风控只影响米游社数据刷新，不阻断构建/发布）。

### 下一步
- 收口 0.4.23/1.9.4：提交推送；下一个 PC 待办建议做「托盘菜单补齐」或「M4 性能自检页」。

## 状态板 2026-12-09 23:25 +08

### 已完成
- PC 0.4.22（173）：米游社 1034 限流修复——探测请求间隔 1.2s、角色反查后只打返回区服、1034 阶梯冷却 5/10/20/30 分钟并记 `miyoushe_cooldown_hits`、冷却结束自动补验证、`tick()` 非阻塞互斥、星铁便笺冷却期暂停；账号页倒计时/长提示自动换行、设置页「立即拉取」冷却期置灰。
- 实测：22:41:24 / 22:46:41 / 22:56:41 / 23:16:55 四个冷却点均无人工操作自动探测，1034 阶梯 10→20→30 分钟封顶（第 4 次）；截图 `pc-hub/tools/shots/acct_pending_0.4.22.png`、`acct_0.4.22_after_verify.png`、`settings_cooldown_0.4.22.png`。
- 发布：GitHub Release `v0.4.22`（private）asset 121,372,672 B / `9BC02F33…86313A1`；归档 `F:\SeeleAgest\apk-snapshots\pc-hub\`（0.4.21/0.4.22 + MANIFEST + INDEX.md，ACL `Everyone:(WD,AD)` 拒写）；`git push origin main` 完成。
- 决定翻转：23:25 定的「保持 private 自用」已于 23:55 改为 **public**；早期实验目录从全部历史清除，匿名 raw `version.json` 与 `releases/latest` 均 200 → 更新检查恢复可用。
- 全局热键：用户已修复注册，`Ctrl+Alt+M` 可用（原 `系统拒绝（code 0）` 项关闭）。

### 待办
- 观察 1034 能否自愈（下一档 30 分钟，约 23:46 自动试）；成功后确认账号页树脂/委托回填、星铁便笺恢复日志。
- PC 端其余待办：全局热键 `Ctrl+Alt+M` 注册失败（code 0）、`minVersion` 恒 0.0.1 与灰度配置源、M4 性能自检页、24h 稳定性验收、星铁真实事件/未知事件兼容、托盘菜单补齐、安装器 0.4.22 全流程实跑、归档保留策略（脚本 4 版 vs 协议 10 版）、PC_PIVOT_PLAN 文档同步、CI 注入 versionCode、UDP 明文 token 可选加固、进程降权复测、低电量 P1 复核。

### 阻塞
- 米游社 1034 属外部风控窗口，代码侧已无放大行为，只能等其解除；若 1 小时不退再换网络/换 Cookie。

### 下一步
- 等 23:46 那次自动探测结果；无异常则收口 0.4.22，转下一个 PC 待办（建议先修热键）。

## 状态板 2026-12-09 15:00 +08

### 已完成
- Android 1.9.2（1092）：`need_update` 通知点击打开下载页（ACTION_VIEW）、文案含最低版本、抽屉/设置页显示 `1.9.2 (1092)`；实测通知 id=30002 标题「米游姬中枢需要更新」文案含 1.9.3。
- PC 0.3.0（150）：星铁控制台页面框架（开拓力/每日实训/模拟宇宙 + 接入说明，侧栏启用）；need_update 带 `url`。
- 流程：`release.ps1` 自动归档当前 APK、旧包移入 `_legacy-2026-12-09`、自动写 `docs/RELEASES.md`（本次已自动写入 0.3.0 行）。
- Release v0.3.0 assets：`MiyoujiHub.Install.0.3.0.exe` + `seele-agest-1.9.2.apk`；归档仅保留 1.9.2。

### 待办
- 0.3.1+：Webhook 未知事件兼容测试；game 前缀路由（星铁真实事件接入）。
- 绝区零：按用户要求暂不做。
- 仓库 Public/自建源：自用暂缓。

### 下一步
- 观察 1.9.2 与 0.3.0 一周日志；无异常后把 `min_phone_code` 抬到 1092。
## 状态板 2026-12-09 14:10 +08

### 已完成
- PC `0.1.0`（147）：双端版本锁上线（WS hello 带 version_code/min_hub/min_phone_code；PC 对低于 `min_phone_code` 的手机下发 `need_update` 并断开；手机 1.9.1 接收后通知+10 分钟退避）。
- 验证：`min_phone_code=1092` → 日志「手机端版本过低（1091 < 1092），已断开并提示更新」，手机被踢；恢复 1091 → `/health` `clients=1 ver=1.9.1 code=1091`。
- Android `1.9.1`（1091）：上报 `app_version_code`、处理 `need_update`、banner 按 code 比较；归档 `F:\SeeleAgest\apk-snapshots\seele-agest-1.9.1.apk`（sha256 `017978E6…1187`），1.9.0 移入 `_legacy-2026-12-09`。
- 安装器 `MiyoujiHub.Install.0.1.0.exe` 121,183,232 B / `85B126AA…8814`；D:\MiYouJi 已部署。

### 待办
- 普通发版走补丁（0.1.1），版本号永不复用；下次 APK 归档 1.9.2。
- 灰度白名单/云控 minVersion 的「配置源」尚未接到 settings，先手工改 config/云端 JSON。
- 多游戏 0.2.0 规划：星铁控制台页面框架（UI 分区已在侧栏占位）。

### 阻塞
- 无。

### 下一步
- 发布 v0.1.0 Release（exe + APK 1.9.1）并推送；观察一周日志再动 `min_phone_code`。
## 状态板 2026-12-09 12:20 +08

### 已完成
- 0.0.4：更新弹窗日志面板改用蓝色米游姬底图（`assets/notes_bg.jpg`，模糊+暗化+自绘圆角蒙层）；设置页二维码 88→60px；Release v0.0.4 已上传（exe+apk），`D:\MiYouJi` 已 0.0.4，push `b513f2d`。

### 进行中
- 等用户确认版本重算口径：A) 0.0.1=第一个开发包、之后逐包 +0.01（当前 0.0.4）；B) 历史 1.00–4.63 全部纳入重排并统一改 PC/Android/文档。

### 阻塞
- 版本口径未定，暂不动 Android `versionName` 与历史文档改名。

### 下一步
- 用户确认 B 后：统计历史可安装包 → 生成旧→新映射表 → 改 version.py/Android/docs → 出新包。
## 状态板 2026-12-09 11:48 +08

### 已完成（版本体系重置 0.0.1）
- 旧版本规则（4.x / UI x.yy）整体废止；语义化版本 + versionCode 先行落地。
- `app/version.py` 单一来源（0.0.1 / code 1 / MIN_SUPPORTED / compare 分段数值比较）；`pc-hub/version.json`；`docs/VERSIONING.md`、`docs/RELEASES.md`；`AGENTS.md` 第 5 节改写。
- 更新检查：`app/updater.py` 读 GitHub `releases/latest`；`UpdateDialog`（立即更新/稍后 3 天）；设置页「版本 / 检查更新」。
- `build_installer.ps1` 改读 `app/version.py`，安装包命名随 versionName；0.0.1 安装包已构建并部署 `D:\MiYouJi`。
- Release `v0.0.1` 发布中。

### 待办
- Android 侧迁移：versionName 语义化（建议 0.0.1）、versionCode 保持单调递增（现 1002+，不可回退）。
- 灰度分桶与 minVersion 服务端配置源（当前 latest 来自 GitHub，min 为代码兜底）。
- CI 注入 versionCode（当前单一来源 + 手动改）。
- 4.70 的扫码登录修复随 0.0.1 一并生效，待用户复测。
## 状态板 2026-12-09 03:52 +08

### 已完成（4.64 → 4.69）
- 4.64：账号页 Cookie 帮助改自绘弹窗（QMessageBox 会被无边框主窗压住）、`#soft` 去边框、UID 占位精简。
- 4.65：Cookie 帮助富文本重构（要求/步骤分区、关键词高亮、复制示例、绘制 X、玻璃壳）。
- 4.66：主界面比例重排（首排 236、QR 128、footer 移出日志卡、清掉树脂卡红杠残根）。
- 4.67：实时数据卡垂直居中；footer 绿点 8×8 随状态变色、整行垂直居中。
- 4.68：底部留白 10→20px；实机抓图链路（DPI-aware `PrintWindow`）建立。
- 4.69：设置页重构——三组卡片（扫码内联 / 数据与网络 / 性能与危险）、ghost 悬停青边、重启改线框蓝、退出改全宽暗红细边、热键框凹陷、说明字 9.5px；内容压到无需滚动条（QSS 仍留 4px 渐变兜底）。
- 主界面侧栏去掉「扫码配对」独立页（扫码/刷新已并入设备卡）。
- 发布：v4.63–v4.69 均已 GitHub Release（exe+APK）；本地 `D:\MiYouJi` 已 4.69（sha256 `4FD72DEA…E7D5` / 121,149,952 B）。

### 待办
- 验收：① 4.69 设置页实机；② 重启验证自启静默；③ 4.69 卸载器复验；④ 扫码登录米游社端到端。
- PC：状态刷新/低电量 P1；托盘菜单补齐（检查更新/打开日志目录）；更新检查改 GitHub Releases API；首发页面截图/文案；安装包误报说明。
- Android：事件历史/未读角标（已转交 session-7f120b96）；断线提示音；扫码入口优化。
- 工程：CHANGELOG、LICENSE、README 架构图。
## 状态板 2026-12-08 20:45 +08

### 已完成（4.35 / 4.36）
- 移除 `MIYOUJI_TEST_QUIT_MS` / `MIYOUJI_TEST_TRAY_QUIT` 两个测试钩子。
- BetterGI 未运行显式提示：设备卡 `BGI 未运行` + 实时数据卡「探索 — · BetterGI 未运行」，并带悬浮说明（先启动 BetterGI 并开 Webhook）。
- 卸载器加中文确认对话框（WScript.Shell Popup）；文案修正为「config.json 与日志随目录一并删除，需要保先备份」。
- README 补《开机自启与静默》《卸载会清掉什么》两节；SESSION_STATE 收口。
- 4.36 sha256 `39634035ABF13C4297EDBA408ECFE821BC9D7DA15CF66401F11129D34F8D3783`；归档 4.33/4.34/4.35/4.36。

### 阻塞 / 现状
- 用户跑过卸载验收，`D:\MiYouJi` 已被卸载器整体删除；当前该目录只有 `MiyoujiHub.Install.4.36.exe`，需再安装一次。
- 卸载验证结论（用户确认）：目录/快捷方式/卸载表项/Run 自启值/GPU 偏好均清理干净；此前「没有卸载引导程序」已由 4.36 确认框补上。

### 已转交
- 手机端 1.11 自检收尾 + 「未读事件角标 / 事件历史页」由 session-7f120b96 负责。

### 待办
- 用户重装 4.36 → 重启验证自启（登录仅托盘）/ 卸载项再验一次（含确认框）。
## 状态板 2026-12-08 20:35 +08

### 已完成（4.33 / 4.34）
- **开机自启根因**：`--autostart` 从未注册进 argparse，注册表启动命令 `"…\MiyoujiHub.exe" --autostart` 每次都被 argparse 以 exit 2 直接退出 → 自启「永远看不到」。4.33 补上该参数。
- 4.34 又修：4.33 里「自启开启就强制 silent_start=True」的联动会让用户关掉静默也被悄悄打开；现改为**互不强制**，`silent_start` 默认 `True`，自启+静默关时只记一条 warn。
- 实测矩阵（冻结包）：silent=true+`--autostart` → 进程存活、可见窗口 0、`--quit` 正常；silent=false+`--autostart` → 窗口 1；无参 → 窗口 1。
- 安装态复测：`D:\MiYouJi\MiyoujiHub.exe --autostart` → 存活、可见窗口 0 → `--quit` 退出。注册表 `HKCU\…\Run\MiyoujiHub` = `"D:\MiYouJi\MiyoujiHub.exe" --autostart`。
- **卸载器**：补删 `HKCU\…\Run` 自启值与 `HKCU\…\DirectX\UserGpuPreferences` 核显偏好；`uninstall.ps1` 改用 UTF-8 with BOM（PowerShell 5.1 把无 BOM UTF-8 当 ANSI，中文注释会导致整脚本解析失败——原卸载器同样中招）。沙箱实测：程序目录、桌面/开始菜单快捷方式、卸载注册表项、自启值、GPU 偏好全部清掉。
- 已把 4.34 payload 同步到 `D:\MiYouJi`（保留 config.json），并重建 `uninstall.ps1` + 更新卸载注册表版本。
- 归档：4.31 / 4.32 / 4.33 / 4.34；4.34 sha256 `23CA1C69FBAC16EA0468ED7843608B1C5B00B8A20EE970C3832A75D997047FAB`。

### 待办
- 用户**重启一次**确认：登录后托盘直接出现、无主窗；托盘/热键能唤出。
- 卸载项验收（控制面板「应用」里卸载应清干净）。
- 托管地址按用户要求取消，不再做 `update_url`。
## 状态板 2026-12-08 20:05 +08

### 已完成（4.31）
- 主界面启动居中：按整屏中心定位并钳制到工作区，实测窗口中心与屏幕中心偏差 (−1,−1)px。
- 保存的窗口位置会先做「是否还在某块屏幕上」校验，不在则回落到居中（外接屏拔掉后不会跑到看不见的地方）。
- 4.31 sha256 `77111FAE2D5D198C5594BF33A010ED9C726A015B05914F10A98D2210685AC82D`；归档 4.31/4.30/4.29/4.28；`D:\MiYouJi\MiyoujiHub.Install.4.31.exe` 就位。

### 待办
- 用户安装 4.31 验收：窗口居中、托盘退出、托盘图标。
- P0：开机自启/静默回归、`update_url` 托管、卸载项验收。
## 状态板 2026-12-08 17:55 +08

### 已完成（4.30）
- 托盘退出不再经 `hub.notify("quit")` 中转，菜单直接调用 `request_quit`；`request_quit` 第一行就挂 `threading.Timer(4s, os._exit)`，不依赖 Qt 事件循环也能结束进程。
- 设置页新增「退出程序」按钮（同一条 `request_quit`），托盘异常时的兜底出口。
- IPC 改为带 `ok` 应答：启动时若发现「管道在、但不回应」的旧版僵尸进程，直接清掉再启动。
- 冻结包实测：模拟点击托盘「退出」13.9s 内退出（含冷启动）；`--quit` 0.92s 返回、实例 1s 内退出。
- 4.30 sha256 `2888A047CC7A9886F07563193A11C30941B311F9D164B39A0E779A73083A7161`；归档 4.30/4.29/4.28/4.27；`D:\MiYouJi\MiyoujiHub.Install.4.30.exe` 就位。

### 待办
- 用户安装 4.30 后点一次托盘退出验收；若托盘图标仍不出现，用「设置 → 退出程序」。
- P0：开机自启/静默回归、`update_url` 托管、卸载项验收。
## 状态板 2026-12-08 17:35 +08

### 已完成（4.24 / 4.25）
- **退出链路修好**：托盘退出改为 GUI 线程 `request_quit()`（停热键→停托盘→关窗口→`os._exit` 5s 兜底）；新增 `--quit` 走 QLocalSocket 通知已运行实例退出。
- **单实例探测提前**到服务启动之前（main.py 早期 `_probe_early`）：重复启动 0.4s 唤出窗口并退出；`--quit` 0.4s 完成；不再出现「端口占用对话框把第二个进程卡死」。
- 冻结包实测（4.25）：`--quit` rc=0 用时 0.58s，实例 1.08s 内退出；托盘同函数路径（`MIYOUJI_TEST_QUIT_MS`）6s 触发、9.5s 内退出 rc=0。
- 版本：4.25 sha256 `E487EAAF64DE7FA6214908D41115B33C3BCA088AA566AF5EBB9648B9582379F1`；归档 4.25/4.24/4.23/4.22；`D:\MiYouJi\MiyoujiHub.Install.4.25.exe` 已就位。

### 待办
- 真机点一次托盘「退出」确认（自动路径已过）。
- 用户 P0：开机自启/静默回归验收、`update_url` 托管、卸载项验收。
## 状态板 2026-12-08 15:45 +08

### 已完成（4.14 / 4.15）
- WebSocket 应用层加密 **AES-256-GCM**：`app/crypto.py` 派生密钥（SHA-256("miyouji-hub:"+token)），帧前缀 `ENC1:`；PC 端连接代理 `_EncConn` 收发均加密，`ws_encrypt` 默认开；手机 1.09 用 `HubCrypto.kt` 同步实现。
- 端到端验证（4.15 冻结包 + 手机 1.09）：hello/事件/状态全部走密文；`/health` 显示 `clients:1`、`phone.battery=100`；手机界面收到「BETTERGI / bettergi」事件。
- IP 白名单按用户要求**默认留空**（`lan_allow: []`），需要时在 config.json 填网段前缀即可。
- 新增 `logs/fault.log`（faulthandler，all_threads）用于冻结包无控制台时的崩溃/挂起定位。
- 4.15：sha256 `81C2119B3CE6F5B1E82A68B04A02DE16F0E2627468E97A2CD4AC61EBC0487FB3`，归档 4.15/4.14/4.13/4.12。
- 排查发现：`D:\MiYouJi\MiyoujiHub.exe` 一直是 **4.10**（流水线只把安装包复制到 D 盘，实际程序靠安装器写入），这解释了「开机自启看不到」与「新版行为对不上」。

### 待办
- 用户运行 `D:\MiYouJi\MiyoujiHub.Install.4.15.exe` 完成正式安装（覆盖 4.10 程序 + 写卸载项）；如已被我手动同步到 4.15，装一次仍建议，确保卸载信息正确。
- 重启验证自启：托盘应直接出现、不弹窗；日志应含「（开机自启）」。

### 阻塞 / 风险
- UDP 广播仍以明文携带 token（配对必需）；如需更强，可改为「广播只给 IP:端口，令牌手动输入」。
## 状态板 2026-12-08 14:20 +08

### 已完成（安全加固 4.12 / 4.13）
- Token 与 Cookie 一律 DPAPI 加密落盘（`token_enc` / `miyoushe_cookie_enc` / `miyoushe_raw_cookie_enc`），旧明文配置自动迁移；明文只存在于内存。
- WebSocket：Token 校验 + 可选 IP 前缀白名单（`lan_allow`）+ 连续失败封禁（默认 5 次 / 封 600s）；已验证封禁生效（第 4 次被 `banned` 关闭）。
- `/phone/unlock`：除仅本机来源外，必须携带 `X-Hub-Token`；无/错 Token 返回 401（已用 Flask test client 验证）。
- 开机自启：注册值带 `--autostart`，启动时强制静默（不弹主窗）；设置页若检测到「自启已开、静默未开」会自动补齐。
- 状态轮询自适应：前台全屏（游戏/视频）时把 20s 降到 60s，避免手机频繁唤醒。
- 米游社拉取间隔可调（设置页 5–60 分钟），且电脑空闲 15 分钟后自动暂停。
- 新增持久日志：`%LOCALAPPDATA%\MiYoujiHub\logs\hub-YYYYMMDD.log`（2MB/天上限），开机自启可据此排查。
- 4.13：sha256 `86060A59A53CD0CE0A435F8A4501FBE5ED4C53A7AF0440111200623BCC1AE420`，归档 4.13/4.12/4.11/4.10。

### 待办
- 用户验证：4.13 的静默自启（重启一次看托盘是否存在、`hub-*.log` 是否记录 `--autostart`）。
- 手机 1.08（status_query 应答 + 断线提示音）未打包。
- 米游社整串 Cookie 冷却复测。

### 阻塞 / 风险
- `lan_allow` 未设默认值（避免误伤动态 IP）；如需强约束需用户填写网段前缀。
- WS 消息未做应用层 AES（当前依赖 Token + 内网+白名单）；如需可后续加。
## 状态板 2026-12-08 03:15 +08

### 已完成
- PC 中枢 4.10：一键出包 `build_installer.ps1`（版本同步→应用→payload→安装器GUI→payload→csc→部署→归档→清理），归档自动只留 4 版并生成 MANIFEST。
- 4.10 安装包：`D:\MiYouJi\MiyoujiHub.Install.4.10.exe`，sha256 `88E23F2E…073075E593`，121,065,472 B；归档 `F:\SeeleAgest\apk-snapshots\pc-hub`。
- README 重写（运行/配置/协议/构建/排障/归档）；PC_PIVOT_PLAN 增补 4.10 状态段。
- 4.09 起：启动不再弹 UAC（防火墙改为设置页手动放行）；卡顿看门狗写 `logs/hang-*.log`；设备状态自动刷新（20s status_query，手机 1.08 生效）。

### 进行中
- 文档收尾：README/PC_PIVOT_PLAN/SESSION_STATE 与 4.10 对齐（本轮完成）。

### 待办
- 手机 1.08：`status_query` 应答 + 断线重连提示音（代码已改，待构建安装）。
- 米游社：整串 Cookie 复测；若仍 1008 → 评估 WebView2 扫码登录方案。
- M4 性能自检页（CPU/内存/线程、WS 延迟均值、24h 报告）。

### 阻塞
- 米游社接口返回 1008/5003，需用户冷却后用整串 Cookie 重试并回传 retcode。

### 下一步
- 等用户确认手机 1.08 打包，或先做 M4 自检页。
## 状态板 2026-12-08 02:52 +08

### 已完成
- App **1.07 / UI 2.88**（`seele-agest-1.07-ui2.88-d6b0bef7.apk`，已装 Nova 3e）。
- 扫码：按 session-8eec34fd 方案解决，1.04+ 内置 ZXing（zxing-android-embedded 4.3.0），竖屏覆盖生效，用户确认可扫；橙色小点问题已解决。
- HUD：天气/电量/网速/树脂同一行，8sp、同基线、无底板；间距 3dp（用户确认“没问题”）。
- 树脂芯片显示 `树脂 --/200 · 委托 -`，数据来自中枢 status（resin/max_resin/tasks/expedition）。
- 低电量暂缓：手机 `low_power` 上报，PC 端对非 high 事件 `deferred/queued`；用户确认“没问题”。
- 同类事件 10 分钟去重：用户确认“没问题”。
- 多中枢：记住最近 3 个，列表点按切换；每行「改名」入口已验证（家庭/公司/测试机备注可改，弹窗已美化为主题面板）。
- 通知点击直达事件卡：已验证可跳到对应事件（focusEvent + 高亮）。
- 版本兼容横幅：已验证。真实中枢 4.10（D:\MiYouJi GUI，webhook 18088，ws 62729）连接时无告警；强制低版本显示「中枢版本 vX 过低，请升级 PC 端（≥Y）」。
- 清理：杀掉早前 python 旧中枢（PID 29812，3.11，占用 8088/58933），现仅保留 GUI 4.10 单实例。
- F 盘归档清理：按「每版本留 2 个 + 最新 5 个」规则删 52 个 APK，释放 10.53GB；PC 安装包保留最新 4 个。
- 断线回放：飞行模式断线→中枢 queued 1→恢复后「补发离线消息 1 条」，卡片带「（离线补发）」。
- 静音时段 23:00–08:00：对话框输入框 88dp、下划线缩短；设置行点击先关设置层再弹窗。
- 语音：审计全部硬编码台词；缺 1 条「我回来了。」，已用 GPT-SoVITS 补 3 音色（希儿/黑希/爱莉），cache v15、manifest v7。
- PC 中枢：单实例 `--headless --webhook-port 8088 --ws-port 58933 --udp-port 18000`（旧实例已清理）；PC 版本 4.06。
- 1.07 已含：扫码内置组件、多中枢、诊断页（延迟/心跳/重连/20 条日志/复制/重新发现）、版本兼容字段（hello.version/min_version）、通知 focusEvent。

### 进行中
- 无

### 待办
3. 版本兼容横幅：PC 已是 4.06，重启到带 `version/min_version` 的中枢后，确认手机低版本提示逻辑（当前代码 `h.minVersion` 比较）。
4. 24h 长测：桥在线率、断线重连、语音连续对话。
5. 可选：HUD 间距再降到 2dp；扫码取景中心点若仍想去掉，覆盖 `zxing_capture.xml`。

### 阻塞
- 无（原音量键解锁阻塞已由长按屏幕/PIN/PC 三种方式替代）。

### 下一步
- 等你验收「改名」入口与通知点击直达；通过后打 1.08 并做 24h 长测。

## 仓库上线 2026-12-08
- GitHub: https://github.com/SeeleVollerei963/Miyouji-Hub
- 初始提交 c822569：6,691 文件 / 391 MB（已忽略 dist/、vendor/、android build/、voice 模型、screenshots/、一次性脚本与会话导出）。
- GitHub 建仓时自动生成的 LICENSE（MIT）已并入同一历史。

## 4.37 卸载体验（2026-12-08）
- 新增 `app/uninstall_ui.py`：`MiyoujiHub.exe --uninstall-ui` 打开自绘卸载框（保留配置 / 彻底删除）。
- `uninstall.ps1` 重写：`-Mode keep|purge`；循环杀进程、删 Run/GPU/快捷方式/卸载项、尝试删防火墙规则、keep 只保留 `config.json`/`miyoushe_cookie.enc`/`logs`，purge 延迟删整目录。
- 沙箱验证：keep 后仅剩 config/cookie/logs；purge 后目录消失（`.tools/untest`）。
- 安装器 `UninstallString` = `"<exe>" --uninstall-ui`，`QuietUninstallString` = `powershell -File uninstall.ps1 -Mode purge`。
- 4.37 sha256 `9BF376255B43F0F244715EEC600A5B7B980A177D10DB7EC1CACEEFCA8405453D`，121,083,392 B；归档 4.34–4.37；`D:\MiYouJi\MiyoujiHub.Install.4.37.exe`。
- 修复：`build.ps1`/`build_installer.ps1` 因无 BOM + LF 导致 PowerShell 5.1 解析失败，改为 UTF-8 BOM + CRLF。
- 4.38：卸载界面文案统一为「米游姬」（用户要求，去「希儿」）；sha256 `242F554E0276BFCC6DB4D8E20745DA4A8678D170CD72E58064F168BC22394A45`，121,082,880 B，归档 4.35–4.38。
- 4.39：修复卸载引导不出现——`main(argv=None)` 签名使 4.37/4.38 的 `--uninstall-ui` 钩子从未编入（4.37 编辑脚本的空替换假成功）；`main` 开头补钩子，dist 冻结包 `--uninstall-ui` 探针通过（rc=0、marker 写出）。安装器新增：安装前 `taskkill` 旧进程、解压后校验主程序 SHA-256，不符即报「主程序未能更新（可能仍被占用）」。sha256 `6515DD2AEF5A7A08852503B3CEC5AECC146AD57578A3A11E8B72C241E3B73B4C`，121,089,536 B，归档 4.36–4.39。
- 4.40：修复安装器主程序校验误报（4.39 把 payload 字节与文件字节混入同一 SHA-256，必然不等）；改为分开哈希 + 重试 6 次。4.39 实际已正确安装（`D:\MiYouJi\MiyoujiHub.exe` 与构建产物哈希一致，`--uninstall-ui` 探针 rc=0）。sha256 `4918A43AEED70BCDDBB120C7BB42CB113ADFE273437B3AC699D390D81F309EE2`，121,090,560 B，归档 4.37–4.40。
- 4.41：安装/卸载不再弹命令行——`taskkill` 与 `powershell` 子进程统一 `CREATE_NO_WINDOW`，卸载脚本追加 `-WindowStyle Hidden`，Bootstrapper 子进程 `UseShellExecute=false`、`CreateNoWindow=true`。sha256 `98220B76F14B07140809EE1CC283B4001925ED160167FFC27CE58A3BE29057A7`，121,089,536 B，归档 4.38–4.41。
- 4.42：修复卸载界面「卸载」无效——根因 `DETACHED_PROCESS` 让 powershell 子进程不执行（对照测试：noflag/nowindow 写 marker 成功，detached/both 失败）；改为仅 `CREATE_NO_WINDOW`。sha256 `6E9F0B5BCC1C972BC8522D988807B3B1FCD704BF4298E3CC455852488D7CE479`，121,089,536 B。
- 4.43：卸载按 `miyouji*` 清理防火墙规则（含旧版 `miyoujihub` 命名）；普通权限删不掉时请求一次 UAC 提权删除，拒绝不报错。彻底删除模式实测：目录/卸载键/Run/GPU 偏好/桌面快捷方式/防火墙规则全部清空。sha256 `707414E9183473CE9AD5568B03E61D536E09DDE8AF5D753EB3E60FDA6C5012EE`。
- 4.45：卸载进度页 [取消][卸载] 置灰禁用；完成页隐藏取消、红色卸载换单一蓝色「完成」，点击即关闭；沙盒全流程验证（fake uninstall.ps1 → 进度禁用到 100% → done 页，目录仅剩 config.json）。sha256 `FD6487B78EE2CF136F4F67C506942A30B143A3A8D110734124630538FB797F07`，121,128,448 B。
- 4.46：账号绑定页新增「扫码登录米游社」（`app/miyoushe_qr.py`：POST /web/createQRLogin + /web/queryQRLoginStatus(token_types=4)，确认后自动填 ltoken/cookie_token/ltuid 并保存验证）；实测 create 返回 url/ticket、query 返回 `status=Created`。sha256 `12BAEE418C61AF243C7918EF6CCAB5ED8560CC37B0F5D00400AAB1E8E2DF0A5D`，121,136,128 B。

## 状态板 2026-12-09 17:04 +08

### 已完成
- 1.9.4 星铁双主题（三月七/流萤背景、皮肤驱动主色、导航栏色、删主题入口）已提交，APK 待装机。

### 待办
- 星铁：窗口 inset 重做；Q 版 spine/语音模型接入。
- 原神方案剩余模块（Agent 工具、PET、更新入口）。

## 状态板 2026-12-09 23:00 +08

### 已完成
- 米游社限流（1034）修复：0.4.21（172）/ 0.4.22（173）已构建并部署到 `D:\MiYouJi`（version.py 已同步）。
  - 安装包：`D:\MiYouJi\_releases\MiyoujiHub.Install.0.4.21.exe`（SHA-256 `B60E23379246831A23B67BB8CED3ECA0BA867D816C2FA1CB67C8CD501E8653E0`）、`MiyoujiHub.Install.0.4.22.exe`（SHA-256 `9BC02F33A83EFC953FE6AD3D7742AD5001DEB988AB4DF381185F9E85D86313A1`），manifest 同名。
  - 实测日志（`C:\Users\y2463\AppData\Local\MiYouJiHub\logs\hub-20261209.log`）：22:41:24 冷却点自动验证；22:46:41 无人工操作自动探测并 1034 → 冷却 10 分钟、连续第 2 次；星铁便笺冷却期“暂停拉取（冷却结束后自动恢复）”。
  - 账号页截图：`pc-hub/tools/shots/acct_pending_0.4.22.png`（“已加密保存 · 限流冷却 08:04，结束后自动验证”）、`acct_0.4.22_dpi.png`（冷却倒计时）。
  - headless 单测 4 项通过（冷却阶梯 / 探测请求数=2 且 1.2s 间隔 / tick 互斥 / UI 状态机）。
  - 文档：`docs/RELEASES.md` 已记 0.4.21/0.4.22；`pc-hub/version.json` latestVersion=0.4.22。
- PC 端截图/点击小工具：`pc-hub/tools/shot.ps1`（DPI aware + PrintWindow，不抢焦点）、`tools/uia_click.ps1`（UIA Invoke）、`tools/set_demo_cooldown.py`、`tools/appwin.ps1`（托盘状态下按 pid 找 HWND）、`tools/gh_release.py`（经 Steam++ 代理 + 证书库 token 建 release/传 asset）。
- 归档：`F:\SeeleAgest\apk-snapshots\pc-hub\` 已建（0.4.21/0.4.22 + MANIFEST + INDEX.md，SHA 已复核，ACL 只读）。
- 发版：GitHub Release `v0.4.22` 已发布并带 121 MB 安装包（sha256 `9bc02f33…`），`origin/main` 已推到 `537af5f`。

### 进行中
- 观察 1034 阶梯冷却能否自愈：22:56:43 连续第 3 次 1034 → 冷却 20 分钟（`miyoushe_cooldown_hits=3`），下一档 30 分钟封顶；下次自动探测约 23:16。账号页已恢复“米游社限流冷却中：19:27 后恢复”倒计时（`pc-hub/tools/shots/acct_0.4.22_after_verify.png`）。

### 待办
- 1034 若长时间不退：把探测间隔拉长到 30–60 分钟单独保底，或提示换网络/IP 后重存 Cookie；星铁便笺恢复条件复核。
- 更新通道：仓库是 private，`version.json`/`releases/latest` 无 token 均 404，客户端「检查更新」实际不可用；待定：repo 转 public 还是把 `version.json` + 安装包放公共托管。
- 设置页「立即拉取」冷却期禁用已验证（`pc-hub/tools/shots/settings_cooldown_0.4.22.png`，按钮显示「冷却中 05:29」），账号页 pending 提示已有截图留档。

### 阻塞
- 无（1034 解除时间取决于米游社风控窗口，非本机可控）。

### 下一步
- 等一次冷却结束后的成功拉取，确认账号页树脂/委托数据回填、日志出现“米游社：树脂 …”。



## 状态板 2026-12-10 23:18 +08

### 已完成
- **0.4.33 已发布并部署**：UDP 单播兜底（`last_phone_ip` + 广播后追加单播），23:17:19 手机自动连回，无需手工发包。
- 归档：`F:\SeeleAgest\apk-snapshots\pc-hub\MiyoujiHub.Install.0.4.33.exe`（SHA-256 `7AA1E2AE…5D3D`）+ `MANIFEST-0.4.33.md`，裁到 10 个（移除 0.4.23），INDEX 更新并重新加 `(WD,AD)` deny。
- 配置修正：`min_phone_code` 从误设的 1011 改回 0（不限制）。

### 进行中
- 待手机端确认：`1.12.9` 在广播偶发丢失时能否靠单播兜底稳定发现（中枢侧已自证）。

### 待办
- 手机版本阈值（设置页「最低手机版本」）等安卓端稳定后再定，目前 0（不限制）。
- `webhook_host` 仍为 `127.0.0.1`：BetterGI/三月七在本机会推；若手机或局域网设备要直连 Webhook 再改。

### 阻塞
- 无硬件阻塞；安卓端验收由另一会话负责。

### 下一步
- 观察 24h 内是否再有 `hub discovery timeout`；如仍偶发，考虑 UDP 广播间隔从 5s 降到 3s。


## 状态板 2026-12-10 23:35 +08

### 已完成
- **0.4.34：修好「防火墙放行漏 public」**（`app/system.py` `profile=private,domain` → `profile=any` + 绑定程序路径），并手工补 `MiyoujiHub UDP 18000`、`MiyoujiHub (all profiles)` 两条 Any 规则。
- 复测通过：清掉 `last_phone_ip` 只走广播，手机 1.12.11 仍能发现并连上（23:32:53「手机已连接: ANE-AL00」，`/health clients=1`）；单播兜底同时保留。
- 0.4.33 单播兜底仍在位（`last_phone_ip=192.168.1.17`）。

### 进行中
- 无。

### 待办
- 手机端「1.12.11 是否会重复扫/多开重连」由安卓会话确认；PC 侧 `clients` 当前稳定为 1。
- 版本阈值（设置页「最低手机版本」）仍为 0（不限制），等安卓端稳定后再定。

### 阻塞
- 无。

### 下一步
- 观察 24h：若再出现「手机已连接」延迟 > 60s，考虑把 UDP 广播间隔 5s→3s。

