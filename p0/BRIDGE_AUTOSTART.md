# 桥接与语音开机自启

不再依赖 DSH 的后台任务。登录 Windows 后自动启动：

- 电脑桥 8088
- Seele TTS 9880

## 文件

- `p0/bridge_watchdog.ps1`：检查端口，缺失才启动，避免重复进程
- `p0/start_services.vbs`：隐藏窗口启动 watchdog
- 启动文件夹快捷方式：`SeeleBridge.lnk`

## 手动启动

双击：

```text
seele-agest\p0\start_services.vbs
```

或：

```powershell
wscript.exe seele-agest\p0\start_services.vbs
```

## 停止

```powershell
Get-NetTCPConnection -LocalPort 8088,9880 -State Listen |
  ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
```

## 取消开机自启

删除启动文件夹里的 `SeeleBridge.lnk`：

```text
C:\Users\y2463\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup
```

DSH 关闭后，`pythonw.exe` 进程仍然独立运行。
