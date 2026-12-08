# 手机工具箱（0.5.89 / 197）

入口：主菜单 → 工具箱。所有数据默认只在本机处理，不上传；AI 问答仅在已配置 DeepSeek Key 时联网。

## 已接入

| 功能 | 状态 | 说明 |
| --- | --- | --- |
| 今日原神驾驶舱 | 已验证 | 米游社便笺（树脂/委托/探索/洞天宝钱）+ 桥接事件 + 下一条提醒；未登录时提示去连接设置扫码 |
| PC 桥管家 | 已验证 | 探测 8088/9880/9881 `/health`，显示延迟与最近错误；实测 8088 在线、9880/9881 离线 |
| 语音待办 | UI 已验证 | 支持“N 分钟后 / N 小时后 / 今天 18:30 / 明天 8 点”，写入 `ReminderCenter` |
| 每周终端周报 | 已验证 | 近 7 天启动、桥接在线/离线、alarm、语音、提醒、异常统计；只读本机 `SoakLog` |
| 语音剧场·好感度 | 已验证 | 按当前角色/黑希选择 300 条语音包；随机待机台词 + 送花 +3，好感度存本地 |
| 圣遗物截图评分器 | 已验证（OCR） | ML Kit 中文 OCR；按暴击/爆伤/攻击/精通/充能/生命/防御加权，35 分起算，最高 100 |
| 截图问答 | UI 已验证 | 选图 → OCR → 把文字和问题交给 DeepSeek Agent；无 Key 时只显示 OCR 文本 |
| 配装分享卡 | 分享链路已验证 | 输入角色/武器/圣遗物/面板，Canvas 生成 1080×1440 PNG，FileProvider + ACTION_SEND |

## 关键实现

- `ToolboxUi.kt`：所有弹窗和列表；`toolboxDialog` 单例避免叠加。
- `MainActivity.onActivityResult`：`requestCode == 2010` 时回调 `ToolboxUi.onImagePicked(uri)`。
- `AndroidManifest.xml`：`androidx.core.content.FileProvider`，authority `${applicationId}.fileprovider`。
- `res/xml/file_paths.xml`：`cache-path name="share" path="share/"`。
- 依赖：`com.google.mlkit:text-recognition-chinese:16.0.1`。

## 已知限制

- 圣遗物评分是本地规则估算，不是实战收益计算器；截图需包含清晰词条。
- OCR 在无 Google Play 的华为设备上会打一条 `GooglePlayServicesUtil` 警告，但 bundled 模型仍能工作；实测 `OCR process succeeded via visionkit pipeline`。
- 截图问答的 DeepSeek 调用尚未做端到端截图验证；无 Key 时会明确提示。
- 配装卡当前为手动输入，不自动读取米游社角色面板；分享面板已实测弹出。
- 语音待办的自然语言时间解析只覆盖上述四种格式。

## 构建

```powershell
$env:JAVA_HOME='D:\android\androidsteudio\jbr'
$env:ANDROID_HOME='C:\Users\y2463\AppData\Local\Android\Sdk'
seele-agest\.tools\gradle-8.7\bin\gradle.bat assembleRelease
```

- APK：`android/app/build/outputs/apk/release/app-release.apk`
- 0.5.89：187,046,837 B，SHA-256 `13C8A90C7558FFB4F810FE2689671ECFD6181800A9C7ECE33650FB2108E7D821`
- F 盘快照：`F:\SeeleAgest\apk-snapshots\seele-agest-0.5.89-13c8a90c.apk`

## 手表 BLE 说明

- Android 9（targetSdk 28）扫描 BLE 需要 `ACCESS_FINE_LOCATION`；旧代码只在 API 31+ 申请 `BLUETOOTH_SCAN/CONNECT`，在 Nova 3e 上永远不会弹权限，表现为“未识别到”。
- 现在非 API 31 设备会申请定位权限，并检查定位开关；扫描不再强制过滤 `SERVICE` UUID，先尝试已配对的 `Seele-Watch`。
- 若仍停在“连接中/未连接”，说明手表端未上电、未广播或 GATT 服务未启动，属于手表固件侧。

