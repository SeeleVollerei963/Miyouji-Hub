# 侧边抽屉：上提 + 撑满 + 胶囊状态 + 右缘微光（Android 1.10.0 / 1100）

日期：2026-12-10 02:1x +08 · 负责人：lead · 状态：已构建、已装机、已归档

## 用户诉求

1. 面板整体上提：减少面板到屏幕上缘的 margin，顶部头像/标题的 padding-top 收紧。
2. 底部留白过大：从「专注模式」到「v1.9.x · 查看更新」之间是一大块空白，像半成品。
3. 菜单项垂直分布：不要全挤在上半屏，用弹性间距撑满；版本号继续贴最底边。
4. 头部（头像 / 希儿 / ✕）垂直居中对齐，不在一条水平线的问题要修。
5. 右侧状态文字（日常 / 专注模式）改成小胶囊 Badge 或半透明底，不要和主标题一样亮。
6. 面板右缘（贴立绘那侧）加 1px 亮边，区分 UI 层和背景。
7. 窄面板下长菜单项要自动换行，防止溢出。

## 实现

- 上提：`drawer_menu.xml` 头部行 52dp→48dp、`paddingStart` 14→12dp、头像 40→38dp、关闭钮 30→28dp、头像/名字列 `gravity=center_vertical`、`tvMenuName` 17→16sp、`tvHomepage` marginTop 1→0dp；`MainActivity.showTopMenu()` 面板 padding 顶 8dp→6dp、右 12→10dp、底 6→4dp，分隔线 marginTop 6→4dp。
- 撑满：行高 44dp→48dp（`SeeleMenuRow` 改 `wrap_content + minHeight 48dp`）、行间距 1dp→2dp；新增 `MainActivity.spreadMenuRows()`：菜单弹出后 `drawerScroll.post{}` 比较 `drawerScroll` 视口高度与 `drawerContent` 内容高度，若内容不足则把剩余高度按可见行数均摊进 `topMargin`（上限 10dp/行），版本号仍是固定最底边。
- 状态胶囊：新 `res/drawable/bg_status_badge.xml`（`#1FFFC7E0` 底 + 1dp `#33FFB8D2` 描边 + 999dp 圆角）；`SeeleMenuRowStatus` 改为 20dp 高、左右 7dp 内边距、9sp、文字色 `#F0C9D8`、`gravity=center`，不再用高亮 cyan。
- 右缘微光：`HoloMemoryPanelDrawable` 新增 `var rightEdgeGlow`，抽屉面板启用后画右侧 1px `haloBorder@120` 亮线 + 3.5dp `@26` 柔光；桌面/弹窗复用该 drawable 时保持关闭。
- 长标题：`SeeleMenuRowTitle` 由 `singleLine` 改 `maxLines=2 + ellipsize=end`，行高随内容增长。

## 变更文件

- `android/app/src/main/res/layout/drawer_menu.xml`（头部、`drawerContent` id、内边距）
- `android/app/src/main/res/values/themes.xml`（SeeleMenuRow / Title / Status 三套样式）
- `android/app/src/main/res/drawable/bg_status_badge.xml`（新增）
- `android/app/src/main/java/com/seele/agest/MainActivity.kt`（面板 padding、`spreadMenuRows()`、背景右缘开关）
- `android/app/src/main/java/com/seele/agest/HoloMemoryPanelDrawable.kt`（`rightEdgeGlow`）
- `android/app/build.gradle.kts`（1.9.9/1099 → 1.10.0/1100，功能新增按次版本号递增）

## 验证

- 构建：`assembleRelease` 通过；APK 125,362,782 B，SHA-256 `BF107DC4BB64E4FB37D200CA2A1DF8C218AF739CD46E15A5B16D56BACB69B491`；归档 `F:\SeeleAgest\apk-snapshots\seele-agest-1.10.0-drawer-bf107dc4.apk` + `MANIFEST-1.10.0-drawer-bf107dc4.json`（`icacls /deny Yang\Yang:(WD,AD)`）。
- 装机：ANE-AL00 / `8GP7N18627002566`，`versionName=1.10.0`。
- 截图：`android/screenshots/ui1100_drawer_top.png`（顶部：头像上提、状态胶囊、右缘亮边）、`ui1100_drawer_scroll.png`（下滑：分组头、新建/查看/女仆皮肤胶囊、版本号贴底）。
- 备注：抽屉头部 48dp 内头像、名字列、关闭钮均 `center_vertical`；折叠分组多时列表可滚动，`spreadMenuRows` 仅在内容不足一屏时生效。

## 风险

- 行高改 `wrap_content` 后，若某行两行标题会略高于 48dp，属预期（防溢出优先）。
- 右缘亮边在所有复用 `HoloMemoryPanelDrawable` 的弹窗中保持关闭，仅抽屉开启。
