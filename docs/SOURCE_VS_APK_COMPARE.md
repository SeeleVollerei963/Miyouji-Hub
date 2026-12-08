# 源码版 release 对比与归档

## 构建

- `:app:assembleRelease`：**BUILD SUCCESSFUL**
- 日志：`docs/gradle-source-release.log`
- 产物：`android/dist/seele-agest-source-release.apk`
- 大小：69,865,220 bytes
- SHA-256：`7997033768211D4674005A51EA342733BC33E8F7F6D05B9A934EAEFDED60B8E1`
- 版本：`0.5.0` / 108
- 签名：release，证书 SHA-256 `611f33a44f35e25cb75df7172b437959dc2fea2eb137e0d353c417e4e32f1083`

## 同机对比

已卸载 debug 包并安装该 release 包，重新授权麦克风后实机运行。

对比截图：

- 源码 release：`android/screenshots/release_ok.png`
- 源码 debug：`android/screenshots/source_debug3.png`
- F: 快照基线：`android/screenshots/restored_baseline.png`

一致的可见项：

- 顶部 HUD：天气图标 + 兰州 + 实时温度
- 电池、网速同排间距
- 无提醒时下方播报行隐藏
- 天气实时刷新
- 状态行、桥连接状态、皮肤/桌宠文案
- 5 号皮肤 `fitFactor = 0.88`

## 已知数据影响

release 与 debug 签名不同，安装 release 前必须卸载 debug 包，因此本地设置、Key、Cookie、皮肤选择被清空。这是签名切换的正常结果，不是构建问题。

## 归档

已新建并锁定：

`F:\SeeleAgest\apk-snapshots\seele-agest-0.5.0-weatherrow-source-79970337.apk`

SHA-256：`7997033768211D4674005A51EA342733BC33E8F7F6D05B9A934EAEFDED60B8E1`

只读、拒绝当前用户写入。旁边的 manifest：

`MANIFEST-0.5.0-weatherrow-source-79970337.json`

## 结论

源码 release 与 F: 快照的可见 HUD 一致，对比通过，已归档。  
24h 压测仍未恢复；下一步可在确认设置重新配置后启动。
