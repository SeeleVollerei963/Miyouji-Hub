# 主页信息层级 + 事件卡「毛玻璃」改造（Android 1.9.9 / 1099）

日期：2026-12-10 02:0x +08
负责人：lead
状态：已构建、已装机、已归档

## 用户诉求（原文要点）

1. 主页左侧安全区：所有左侧元素 margin-left ≥24dp，不能贴屏幕物理边缘（避让挖孔/手机壳）。
2. 顶部 HUD 降噪：`终端` 作为主标题加粗放大；`天水市 晴 -3℃ 99% …` 环境数据缩小、调暗（半透明灰），放主标题右侧或下方，不要挤在一起。
3. 状态指示器：`待机 · 轻触唤醒` 进一步缩小并灰化，作为辅助说明。
4. 报错/即时提示降级：`没有听到声音，已结束。` 不要常驻左上角，改成屏幕下方几秒自动消失的 Toast，或缩小变灰。
5. 事件卡片重做（核心重灾区「黑膏药」）：
   - 材质：半透明毛玻璃 rgba(40,30,50,0.6) + 高斯模糊观感；
   - 边框：1px 半透明粉/青发光边框，呼应粉色花海；
   - 文案去代码化：去掉大写英文，改带图标的标签与有温度的提示（如「星铁日常/任务已经完成啦！」）；
   - `quiet-test-D` 这类任务代码缩小放下一行，时间戳变淡放右上角；
   - 圆角放大到 16dp，更柔和。
6. 情绪价值：收到通知卡片时角色做「睁眼/微笑」Spine 动作配合语音播报。

## 实现

- 安全区：`MainActivity.kt:applyContentInsets()` 沉浸态下 `contentPanel` 左内边距改为 `maxOf(cutout.left, 26dp)`，非沉浸态叠加顶部状态栏与挖孔 inset；`layout-land/activity_main.xml` 的 `contentPanel` 静态 `paddingStart` 同步为 26dp、`paddingTop` 10dp。
- HUD 层级：`tvTitle` 20→22sp（bold 保留）；天气/电量/网速/提醒/树脂行 `textColor=@color/muted` + `alpha 0.72~0.78`；`tvStatus` 11sp alpha 0.85；`tvBase` 10sp alpha 0.6；`tvMode`（待机·轻触唤醒）12→10sp、muted、alpha 0.78；`tvDialog` 11sp muted alpha 0.88、`maxLines=2`。
- 瞬时提示：新增 `MainActivity.transient(text, ms)`，在 `binding.root` 底部居中创建胶囊 TextView（`bg_transient_caption.xml`：`#B3281E32` 底 + 1dp `#59FFB8D2` 描边 + 14dp 圆角），160ms 淡入、默认 2.6s 后 240ms 淡出并移除；同一时刻只保留一个。`lightOnly()`、"没有听到声音，已结束。"、事件到达提示全部改走该胶囊，不再写左上角 `tvDialog`。
- 事件卡：新增 `bg_event_glass.xml`（`#73281E32` 半透明薰衣草底 + 顶部白色高光渐变 + 1dp `#6BFFB8D2` 粉色描边 + 16dp 圆角，layer-list 叠出玻璃质感）。`item_event.xml` 重排为：芯片行（图标+中文标签 / 右侧淡色时间）→ 15sp 加粗的中文播报标题 → 10sp 灰色任务代码行 → 截图（可选）。API 26–28 无 `RenderEffect` 真模糊，用半透明+高光+描边近似毛玻璃（真机观感见截图）。
- 文案去代码化：`EventAdapter.kt` 新增 `gameOf()`（starrail/dragon→🌸 星铁日常，genshin→🌾 原神日常，device→📱 设备，reminder→⏰ 提醒，mihoyo→🎫 米游社，kiosk→🔒 锁屏，error/stuck/fail→⚠️ 异常）、`splitMessage()`（按「：」切标题/细节）、`friendlyHeadline()`（一条龙/锄地/每日实训/模拟宇宙/清体力/委托/遗器/失败等关键词映射温度化文案，并按原神/星铁区分「一条龙」措辞）、`codeOf()`（像 `quiet-test-D` 的才显示为「任务代码 · …」）。
- 动态反馈：事件到达时除原有 `setMood("SPEAK")` 与语音外，新增 `Gdx.app.postRunnable { spine.cheer() }`（`SpineBundle.cheer()` 播放 `4_Cheer`，缺动画时回退 `4_wavehands`/`1_idle`）。

## 变更文件

- `android/app/src/main/java/com/seele/agest/MainActivity.kt`（applyContentInsets、transient、lightOnly、事件到达、空对话提示）
- `android/app/src/main/java/com/seele/agest/EventAdapter.kt`（整卡绑定逻辑重写）
- `android/app/src/main/res/layout/item_event.xml`（卡片结构）
- `android/app/src/main/res/layout-land/activity_main.xml`（安全边距与字号/透明度层级）
- `android/app/src/main/res/drawable/bg_event_glass.xml`（新增）
- `android/app/src/main/res/drawable/bg_transient_caption.xml`（新增）
- `android/app/build.gradle.kts`（1.9.8/1098 → 1.9.9/1099）

## 构建与验证

- 构建：`JAVA_HOME=D:\android\androidsteudio\jbr` + `seele-agest\.tools\gradle-8.7\bin\gradle.bat assembleRelease` → BUILD SUCCESSFUL。
- APK：`app-release.apk` 125,362,134 B，SHA-256 `025805BF91C1C243035DDA0587804DE9639D91D1C9B76A7A996B43992AF19DC3`；归档 `F:\SeeleAgest\apk-snapshots\seele-agest-1.9.9-homeglass-025805bf.apk`（首版 289caaa8 在 02:00:52 的 `git reset --hard` 中丢失源码，已从 `stash@{0}` 恢复并重建，UI 一致）。
- 装机：`adb install -r` 成功；`dumpsys package` → `versionName=1.9.9 versionCode=1099`（ANE-AL00 / `8GP7N18627002566`）。
- 证据：`android/screenshots/ui199_home_glass.png`（主界面：26dp 安全边距、22sp 标题、灰化 HUD、玻璃卡片、底部胶囊提示）、`android/screenshots/ui199_card.png`（卡片细节：🌸星铁日常芯片 / 淡色时间 / 中文播报）。
- 触发方式：`adb shell am start -n com.seele.agest/.MainActivity --ez testEvent true`（1.8s 后注入本地测试事件，无需中枢在线）。

## 遗留 / 风险

- 真高斯模糊不可用（minSdk 26 / targetSdk 28，无 `RenderEffect`）；若日后升到 API 31+，可换真实 `RenderEffect` 模糊。
- 事件卡「任务代码」行只在消息含「：」且右侧像代码时出现；本地测试事件（`一条龙完成（本地测试）`）无代码行属预期。
- 星铁后台播报缺台词资源（B4 遗留）未在本轮处理；真机声学复验仍需前台/亮屏条件。
- 中枢当前未运行（兄弟会话在重打包安装器），`clients=0`，本次验收用本地测试事件，不依赖中枢。
