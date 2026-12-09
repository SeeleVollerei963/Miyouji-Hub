# 发布记录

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
| 0.0.146 | 146 | 2026-12-09 | 全量 | 历史前插重排（1.00–4.62 估算 133 包）+ 设置页 QR 46px | 配置回滚：latestVersion=0.0.145（旧 v0.0.4） |
| 0.0.13 | 13 | 2026-12-09 | 全量 | 版本重排：可考证历史 12 个发布映射为 0.0.1–0.0.12，本包接续为 0.0.13 | 配置回滚：latestVersion=0.0.12（对应旧 v0.0.4） |
| 0.1.0 | 147 | 2026-12-09 | 全量 | 双端版本锁（hello.version_code/min_phone_code、need_update）；设置页版本展示；更新弹窗蓝色面板 | 云控 latestVersion=0.0.146 |
| 0.0.4 | 4 | 2026-12-09 | 全量 | 更新弹窗蓝色米游姬面板；设置页二维码 60px | 配置回滚：latestVersion=0.0.3 |
| 0.0.2 | 2 | 2026-12-09 | 全量 | 设置页扫码块 88px 内联 + 更新弹窗重做 + 应用内下载 | 配置回滚：latestVersion=0.0.1 |
| 0.0.3 | 3 | 2026-12-09 | 全量 | 更新弹窗自适应高度、进度条速度显示、设置页无滚动条 | 配置回滚：latestVersion=0.0.2 |
| 0.3.0 | 150 | 2026-12-09 | 全量 | 星铁控制台页面框架（开拓力/每日实训/模拟宇宙 + 接入说明） | 云控 latestVersion=0.3.0 |
| 0.4.0 | 151 | 2026-12-09 | 全量 | 星铁控制台 v2：金粉环形开拓力、绑定 CTA、自动化状态卡、三月七助手下载引导 | 云控 latestVersion=0.4.0 |
| 0.4.3 | 154 | 2026-12-09 | 全量 | 星铁页：小卡垂直居中 + 底部小字、帕姆/骰子图标、插件卡左右分栏、自动化绿灯 | 云控 latestVersion=0.4.3 |

## 1.9.4 / 1094（2026-12-09）
- 任务 A：game=starrail 切主题（tianqiong 背景、金色主色、爱莉希雅人物、主界面开拓力大卡/HUD 开拓力）；两条固定语音（体力溢出/模拟宇宙刷新）已入 seele+elysia 包。
- APK：seele-agest-1.9.4-1094-8d2aabae.apk
- 已知：星铁态左侧内容仍有裁切（cutout inset 问题未清），待下轮修。

### 1.9.4 星铁双主题（2026-12-09）
- 新背景：star_march（三月七粉）/star_firefly（流萤绿），主色粉 #FF9ECF / 绿 #7DE3A0；设置→对话与系统新增「星铁主题：三月七·粉/流萤·绿」切换。
- 主界面删除开拓力大字卡；星铁态隐藏原神树脂/委托条（HUD 只留天气/电量/网速）。
- APK：seele-agest-1.9.4-star2-3ad0a5f2.apk（1094）。
- 待：窗口 inset 单独立项；Q版 spine/语音等 D:\\BaiduNetdiskDownload 模型就位。

- 星铁背景/主题色改为跟 Q 版 spine 皮肤走：ssetBase 以 march/irefly 开头时分别切 star_march/star_firefly 与粉/绿；导航栏色随 Theme.accentDeep。
- APK：seele-agest-1.9.4-skin-theme-eded8513.apk（1094）。

- 删除 设置→对话与系统 的「星铁主题」切换入口；星铁背景/主色仅由 Q 版皮肤 assetBase（march/firefly）决定。
- APK：seele-agest-1.9.4-nostaropt-aa3c3ddb.apk。

- 星铁 HUD：恢复资源条「开拓力 x/240 · 实训 d/t」，数据来自 HubRuntime.starPower/starDaily*；原神仍树脂/委托。
- APK：seele-agest-1.9.4-starhud-0f0cbe14.apk。

- 米游社：手机端不再登录/保存 Cookie，账号绑定页只读；PC 中枢配置已 DPAPI 加密保存 Cookie 并提供扫码登录，status 新增 miyoushe{uid,server,ok,error} 下发，手机只展示。
- APK：seele-agest-1.9.4-cookiepc-12e5038a.apk。

- 星铁 Q 版：新增 Spine JSON 加载回退（SpineBundle 3 参构造）、皮肤 10/11（star_march/star_firefly），资产来自 BaiduNetdisk；fitByBounds 用 SkeletonData 尺寸缩放，**尺寸/锚点仍需按实测校准**。APK：seele-agest-1.9.5-starspine-1b76d8f7.apk。
- 米游社 Cookie：PC 保存/扫码，手机账号页只读；status 下发 miyoushe{uid,server,ok,error}。

- 星铁背景纠正：三月七=列车星空、流萤=匹诺康尼；prefs.starTheme 随皮肤切换并 recreate；原神背景按角色恢复（希儿=sea，爱莉=hall）。APK：seele-agest-1.9.5-bgswap-c1fdd44b.apk。已知：星铁 Q 版缩放仍偏小，下一步按 slot 包围盒修。

- 皮肤切换：选中任意皮肤后无条件 recreate，确保角色背景（希儿=sea / 爱莉=hall / 星铁=march|firefly）立即切换。APK：seele-agest-1.9.5-bgfix-b773314e.apk。

- 修复：所有 Dialog window 透明（去二级卡片黑框，fitTheme(Window) 重载）；Spine 构建失败自动回退爱莉皮肤，不再 GLThread 闪退；星铁动画 idle 回退到第一个动画。APK：seele-agest-1.9.5-fix-6f274236.apk。待办：星铁 Q 版包围盒定标。

- 星铁 Q 版按当前动画姿态的 slot 包围盒定标（getBounds(Vector2,Vector2,FloatArray)），未重置 setup pose；二级卡片 window 透明+decorView padding=0+cutout ALWAYS。APK：seele-agest-1.9.5-bbox-a28d92ed.apk（待装机验证）。
| 0.4.17 | 168 | 2026-12-09 | 全量 | 星铁页：顶部 Banner v2（更强左侧暗化）、环形内开拓力闪电图标、数据卡拉高到 300 | 云控 latestVersion=0.4.17 |
| 0.4.18 | 169 | 2026-12-09 | 全量 | 星铁顶栏换用新绘 Banner（左暗化渐变） | 云控 latestVersion=0.4.18 |
| 0.4.19 | 170 | 2026-12-09 | 全量 | 星铁顶部 Banner 与主页同一 Banner 组件（84px、同字体/暗化/描边参数） | 云控 latestVersion=0.4.19 |
| 0.4.20 | 171 | 2026-12-09 | 全量 | 性能面板新增「更新 HH:MM:SS」与秒级运行时长 | 云控 latestVersion=0.4.20 |
| 0.4.21 | 172 | 2026-12-09 | 全量 | 米游社限流（1034）修复：冷却阶梯 5/10/20/30 分钟、探测 1.2s 间隔且不再扫多区服、冷却结束自动验证、账号页倒计时、星铁便笺冷却期暂停 | 配置回滚：latestVersion=0.4.20 |
| 0.4.22 | 173 | 2026-12-09 | 全量 | 0.4.21 的 UI 收尾：账号页长提示自动换行，不再把卡片顶出窗口 | 配置回滚：latestVersion=0.4.20 |
| 0.4.23 | 174 | 2026-12-10 | 全量 | UDP 广播可选不携带配对令牌（设置页开关）；低电量暂缓事件离线保留、重连补发；断线重连不再冲掉 low_power 状态 | 配置回滚：latestVersion=0.4.22 |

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

- 资源清理：删除星铁/三月七/流萤/昔涟相关 spine 与背景（star_march、star_firefly、1310、loading_Mar_7th、UI_Spine_PlayerReturnRecall*、bg/tianqiong、bg/cocoon），SpineSkins 仅保留 0–9（希儿 4 + 爱莉 6）；APK：seele-agest-1.9.5-leeonly-8d9475a7.apk。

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
