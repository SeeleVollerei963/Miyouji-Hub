# MainActivity 源码恢复结果

## 完成

- 字符串 mojibake 扫描：**0**
- `"..."` 占位：**0**
- `assembleDebug`：**BUILD SUCCESSFUL**
- 编译告警：**0**
- 完整日志：`docs/gradle-source.log`
- 恢复后的源码副本：`docs/source-candidates/MainActivity.restored.kt`

## 本轮修复内容

- 皮肤选择器标题与切换 Toast
- `petLines` 19 条
- 事件播报 `eventAnnouncement`
- “说话中…”动态状态
- 桥连接状态 / PET 离线状态
- 桌宠、待机、唤醒、专注、天气、提醒、本地记忆、米游社、设置页可见字符串

## 废弃 API 与告警

- 未使用变量已删除或抑制（`remembered`、`num`、`reason`、`b`）
- `speed` 修复为真正使用
- 状态栏/导航栏改为 `WindowCompat` + `WindowInsetsControllerCompat`
- Insets 改为 `WindowInsetsCompat.Type`
- 音频焦点改为 `AudioFocusRequest`（旧系统保留兼容分支）
- 返回键保留系统回调并加兼容抑制

## APK 对照归档

`F:\SeeleAgest\apk-snapshots\seele-agest-0.5.0-weatherrow-331fa4a6.apk`

SHA-256：`331FA4A60B961EFF6E7F456D754BF9E6C1C7C08FD377C9B778593D3AF6BA864B`

只读、拒绝覆盖；以后每版继续先归档。
