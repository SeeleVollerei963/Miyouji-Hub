# 历史发布记录（归档）

本文件由 C2 归档任务于 2026-12-10 从 `docs/RELEASES.md` 拆出：旧版本表与 Android 1.9.4/1.9.5 迭代片段。


## Android 1.9.4 / 1.9.5 迭代记录（2026-12-09）

## 1.9.4 / 1094（2026-12-09）
- 任务 A：game=starrail 切主题（tianqiong 背景、金色主色、爱莉希雅人物、主界面开拓力大卡/HUD 开拓力）；两条固定语音（体力溢出/模拟宇宙刷新）已入 seele+elysia 包。
- APK：seele-agest-1.9.4-1094-8d2aabae.apk
- 已知：星铁态左侧内容仍有裁切（cutout inset 问题未清），待下轮修。

### 1.9.4 星铁双主题（2026-12-09）
- 新背景：star_march（三月七粉）/star_firefly（流萤绿），主色粉 #FF9ECF / 绿 #7DE3A0；设置→对话与系统新增「星铁主题：三月七·粉/流萤·绿」切换。
- 主界面删除开拓力大字卡；星铁态隐藏原神树脂/委托条（HUD 只留天气/电量/网速）。
- APK：seele-agest-1.9.4-star2-3ad0a5f2.apk（1094）。
- 待：窗口 inset 单独立项；Q版 spine/语音等 D:\\BaiduNetdiskDownload 模型就位。

- 星铁背景/主题色改为跟 Q 版 spine 皮肤走：ssetBase 以 march/
irefly 开头时分别切 star_march/star_firefly 与粉/绿；导航栏色随 Theme.accentDeep。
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


## 旧版本表（versionCode 1–174 历史行，2026-12-09）

| 0.0.146 | 146 | 2026-12-09 | 全量 | 历史前插重排（1.00–4.62 估算 133 包）+ 设置页 QR 46px | 配置回滚：latestVersion=0.0.145（旧 v0.0.4） |
| 0.0.13 | 13 | 2026-12-09 | 全量 | 版本重排：可考证历史 12 个发布映射为 0.0.1–0.0.12，本包接续为 0.0.13 | 配置回滚：latestVersion=0.0.12（对应旧 v0.0.4） |
| 0.1.0 | 147 | 2026-12-09 | 全量 | 双端版本锁（hello.version_code/min_phone_code、need_update）；设置页版本展示；更新弹窗蓝色面板 | 云控 latestVersion=0.0.146 |
| 0.0.4 | 4 | 2026-12-09 | 全量 | 更新弹窗蓝色米游姬面板；设置页二维码 60px | 配置回滚：latestVersion=0.0.3 |
| 0.0.2 | 2 | 2026-12-09 | 全量 | 设置页扫码块 88px 内联 + 更新弹窗重做 + 应用内下载 | 配置回滚：latestVersion=0.0.1 |
| 0.0.3 | 3 | 2026-12-09 | 全量 | 更新弹窗自适应高度、进度条速度显示、设置页无滚动条 | 配置回滚：latestVersion=0.0.2 |
| 0.3.0 | 150 | 2026-12-09 | 全量 | 星铁控制台页面框架（开拓力/每日实训/模拟宇宙 + 接入说明） | 云控 latestVersion=0.3.0 |
| 0.4.0 | 151 | 2026-12-09 | 全量 | 星铁控制台 v2：金粉环形开拓力、绑定 CTA、自动化状态卡、三月七助手下载引导 | 云控 latestVersion=0.4.0 |
| 0.4.3 | 154 | 2026-12-09 | 全量 | 星铁页：小卡垂直居中 + 底部小字、帕姆/骰子图标、插件卡左右分栏、自动化绿灯 | 云控 latestVersion=0.4.3 |
| 0.4.17 | 168 | 2026-12-09 | 全量 | 星铁页：顶部 Banner v2（更强左侧暗化）、环形内开拓力闪电图标、数据卡拉高到 300 | 云控 latestVersion=0.4.17 |
| 0.4.18 | 169 | 2026-12-09 | 全量 | 星铁顶栏换用新绘 Banner（左暗化渐变） | 云控 latestVersion=0.4.18 |
| 0.4.19 | 170 | 2026-12-09 | 全量 | 星铁顶部 Banner 与主页同一 Banner 组件（84px、同字体/暗化/描边参数） | 云控 latestVersion=0.4.19 |
| 0.4.20 | 171 | 2026-12-09 | 全量 | 性能面板新增「更新 HH:MM:SS」与秒级运行时长 | 云控 latestVersion=0.4.20 |
| 0.4.21 | 172 | 2026-12-09 | 全量 | 米游社限流（1034）修复：冷却阶梯 5/10/20/30 分钟、探测 1.2s 间隔且不再扫多区服、冷却结束自动验证、账号页倒计时、星铁便笺冷却期暂停 | 配置回滚：latestVersion=0.4.20 |
| 0.4.22 | 173 | 2026-12-09 | 全量 | 0.4.21 的 UI 收尾：账号页长提示自动换行，不再把卡片顶出窗口 | 配置回滚：latestVersion=0.4.20 |
| 0.4.23 | 174 | 2026-12-10 | 全量 | UDP 广播可选不携带配对令牌（设置页开关）；低电量暂缓事件离线保留、重连补发；断线重连不再冲掉 low_power 状态 | 配置回滚：latestVersion=0.4.22 |

## 其他历史条目

- 资源清理：删除星铁/三月七/流萤/昔涟相关 spine 与背景（star_march、star_firefly、1310、loading_Mar_7th、UI_Spine_PlayerReturnRecall*、bg/tianqiong、bg/cocoon），SpineSkins 仅保留 0–9（希儿 4 + 爱莉 6）；APK：seele-agest-1.9.5-leeonly-8d9475a7.apk。
