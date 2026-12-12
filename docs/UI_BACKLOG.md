# UI 与验收待办（UI 1.28 后）

> 1.11.1（2026-12-10）：修复星铁模式下皮肤点选被重置成索引 0 的 bug；事件卡改为随角色皮肤的毛玻璃卡片（希儿蓝青 / 爱莉希雅粉色）。验收截图 `.shots/k9.png`（蓝）、`k16.png`（粉）、`k17.png`（切回希儿）。

> 1.12.1（2026-12-10）：二级页背景铺满屏宽（去左侧黑边）+ 修复退出二级页后主界面向右下偏移 90px。证据 `.shots/w1.png`/`w2.png`；根因是沉浸式 flags 缺少 LAYOUT_FULLSCREEN/LAYOUT_HIDE_NAVIGATION。

## UI 美化（剩 0 项）

1. [DONE] 事件卡真实截图：桥 `/events` 恢复后补一张带图事件，确认 12dp 圆角与裁切。
2. [DONE] 场景弹窗四图标：日/工作/游戏/睡眠，统一圆角科技底座；`ui131_scene3.png` 实机验证（UI1.31）。
3. ~~侧边菜单长列表分组折叠~~ ✅ UI1.29 已完成：5 组可折叠并记住状态。
4. ~~工具箱二级弹窗图标统一~~ ✅ UI1.27 已完成。
5. ~~设置页分组卡片化：连接 / DeepSeek / 语音 / 对话 / 米游社 / 关于~~ ✅ UI1.30 已完成（关于空卡隐藏）。
6. [DONE] 低电量与断桥状态微动效：状态变化时 420ms 呼吸一次，不常驻（UI1.32）；`ui132_pulse.png` 捕获到“连接中”alpha 0.35 起始帧。
7. ~~配装分享卡模板 v2~~ ✅ UI1.28 已完成。

## 验收与稳定性（剩 3 项）

8. 1.00 华为 24h 常驻回归 PASS（当前受夜间断电影响）。
9. 真实插拔充电：亮屏/息屏/离线桌宠三种状态各验证一次充电语音包。
10. 按完整工具清单逐项实机验收，全部通过后才算最终阶段完成。

## 2026-12-10 A/B 组验收（1.9.6/1096、1.9.7/1097）

- [PASS] A1 测试事件入连接诊断弹窗；A2 清空对话记忆入本地记忆页底部。
- [PASS] B1 通知点击聚焦事件卡；B3 中枢改名持久化；B4 自动化事件出声（前台）。
- [PARTIAL] B2 静音时段：代码门控已接两条路径，真机声学证据被规则冷却挡住，待复验（见 SESSION_STATE 00:50 状态板）。
- [CLOSED] 输入法全屏输入左侧留白：属 IME 全屏窗口按挖孔安全区内缩，应用侧 `NO_EXTRACT_UI`/`NO_FULLSCREEN` 均无效；用户 2026-12-12 确认可接受，不再处理。
- [PASS] Nova 3e 横屏整页右下移：1.12.80 复测，待机与聆听态「终端」bounds 均为 `[198,47][370,162]`，无位移（旧现象由 root 重置/内边距修复）。
- [CLOSED 2026-12-12 1.12.81] 事件句跨角色补齐：完成 18 句（每角色 6 句，gen_410–415 / gen_420–425），静态覆盖 18/18；原记录：`eventSpeakLine()` 的模板句在个别语音包缺失，命中缺失会退回系统 TTS。缺句清单：爱莉希雅缺「一条龙跑完了，辛苦啦。」「今天的委托都清完了。」「钓鱼结束了，收获怎么样？」「脚本卡住了，要去看一眼吗？」；希儿缺「体力满啦…」「一条龙完成啦…」「委托都清完啦…」「钓鱼结束啦…」「脚本卡住了哦…」「探索派遣完成啦…」；黑希缺上述两侧共 10 句。修法：用 `voice/tools/regen_care_sovits.py --lines-file` 逐角色补录（事件句 priority 70、trigger `bettergi`）。

## 2026-12-10 主页信息层级 + 毛玻璃事件卡（1.9.9/1099）

- [PASS] 左侧安全边距 26dp（沉浸态叠加挖孔 inset）；`终端` 22sp；环境 HUD 缩小变灰；`待机·轻触唤醒` 10sp 灰化。
- [PASS] 事件卡毛玻璃（半透明底 + 顶部高光 + 1dp 粉描边 + 16dp 圆角）、标签去代码化（🌸 星铁日常）、中文温度化标题、任务代码次行、时间戳变淡。
- [PASS] 瞬时提示迁到底部胶囊（2.6s 淡出），`没有听到声音，已结束。` 不再常驻左上角。
- [PASS] 事件到达 `spine.cheer()` 动作。
- [PASS 2026-12-12] 真实 `automation.starrail` 事件卡：经中枢 POST 后 2 秒内出现在顶部（🌸芯片 + 任务代码行），见 `.shots/m6.png`。
- 证据：`android/screenshots/ui199_home_glass.png`、`android/screenshots/ui199_card.png`；细节见 `docs/UI_HOME_GLASS_1.9.9.md`。

## 2026-12-10 侧边抽屉重构（1.10.0/1100）

- [PASS] 面板上提：头部 52→48dp、头像 40→38dp、关闭钮 30→28dp、panel paddingTop 8→6dp；头像/名字/✕ 垂直居中。
- [PASS] 底部留白：行高 44→48dp、行距 1→2dp，`spreadMenuRows()` 按可见行均摊剩余高度（≤10dp/行），版本号贴最底边。
- [PASS] 右侧状态改小胶囊 Badge（半透明粉底 + 1dp 微光边，9sp），不再与主标题抢亮度。
- [PASS] 面板右缘 1px 亮边 + 柔光（`HoloMemoryPanelDrawable.rightEdgeGlow`）。
- [PASS] 菜单标题 `maxLines=2 + ellipsize=end`，窄面板长标题自动换行/省略。
- 证据：`android/screenshots/ui1100_drawer_top.png`、`ui1100_drawer_scroll.png`；细节 `docs/UI_DRAWER_1.10.0.md`。

## 规则

- 每次只做一项，构建、安装、截图、归档后才进入下一项。
- 同一张截图最多读取 2 次；确认结果后立即继续，禁止重复读取同一文件。
- 构建失败先看第一条 error，不做无关改动。

- 事件卡实图验证：`android/screenshots/ui131_event_clean3.png`（UI1.30，PASS）

- 场景四图标验证：`android/screenshots/ui131_scene3.png`（UI1.31，PASS）
- 状态呼吸验证：`android/screenshots/ui132_main.png`（UI1.32 主界面；瞬时动画未静态定格）

## 2026-12-10 二级页 overlay 化（1.12.6/1111）
- [PASS] 工具箱/今日陪伴/子页改为 Activity 内 overlay（`ToolboxUi.PageOverlay`），不再经过 Dialog 窗口；左侧挖孔列被遮罩覆盖，无黑边/亮条（`.shots/ov6.png`、`.shots/ov7.png`）。
- [PASS] 返回键按层级回退：子页 → 工具箱 → 主界面（`.shots/pa.png`）。
- [PASS] 皮肤选择页整体上移（topMargin 12dp、高度 92%）（`.shots/sk3.png`）。
- [PASS 2026-12-12] 场景/专注/本地记忆/静音时段均已迁 `PageShell` overlay（`.shots/q5.png`、`.shots/sc2.png`、`.shots/sc3.png`、`.shots/sc9.png`、`.shots/fx6.png`）。
## 2026-12-10 主页离线提示删除（1.12.7/1112）
- [PASS] 主页不再显示「离线模式/正在重连」常驻提示；仅保留中枢版本过低提醒（`.shots/off1.png`、`.shots/off2.png`）。