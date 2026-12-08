# MANIFEST 1.08 — 米游姬中枢安装包

- 文件：MiyoujiHub.Install.1.08.exe
- 大小：70,768,976 B
- SHA-256：204E2A38AD7BA422E15CCA7E77FD7F3635EC47AD47126C60A83BFD58E746688F
- 内嵌 CONFIG：576 B（UTF-8 无 BOM，补齐 ignoreFolderPath/extraUninstallPath/userDataPath/source 数组）
- 主程序：D:\MiYouJi\MiyoujiHub.exe（8,983,129 B，2026-12-07 13:36）
- 主题图：installer\left.webp（360×1120）
- 保留版本：1.05 / 1.06 / 1.07 / 1.08（旧 Inno 1.04 已删除）

## 本次修复
1. kachina.config.json 由 ANSI 乱码重写为 UTF-8；补齐 Kachina 前端必需字段（ignoreFolderPath、extraUninstallPath、userDataPath、source 数组）。
2. 版本 1.08；onedir 主程序重建并部署到 D:\MiYouJi。

## 验证方式
双击运行后如仍提示 `Initialization failed due to webview2 fault`，请回传 `%TEMP%\KachinaInstaller.log`（Kachina 会把前端初始化异常统一报成 webview2 fault）。
