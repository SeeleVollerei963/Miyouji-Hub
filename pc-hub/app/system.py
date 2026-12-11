"""Windows 集成：开机自启（注册表）、防火墙放行（UAC 提权 netsh）、启动图。"""
from __future__ import annotations

import ctypes
import ctypes.wintypes as wintypes
import os
import sys
from pathlib import Path

RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
GPU_KEY = r"Software\Microsoft\DirectX\UserGpuPreferences"
APP_VALUE = "米游姬"
# 旧显示名留下的 Run 值：读到就迁到新名下，避免开机自启重复/失效
LEGACY_VALUES = ("MiyoujiHub", "米游姬中枢")


def autostart_command() -> str:
    """冻结包写 EXE 路径；开发模式写 pythonw main.py。"""
    if getattr(sys, "frozen", False):
        return f'"{Path(sys.executable).resolve()}" --autostart'
    exe = Path(sys.executable)
    pythonw = exe.with_name("pythonw.exe")
    launcher = pythonw if pythonw.exists() else exe
    main_py = Path(__file__).resolve().parent.parent / "main.py"
    return f'"{launcher}" "{main_py}"'


def autostart_enabled() -> bool:
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            try:
                value, _ = winreg.QueryValueEx(key, APP_VALUE)
                if value:
                    return True
            except FileNotFoundError:
                pass
        return _migrate_autostart()
    except Exception:
        return False


def _migrate_autostart() -> bool:
    """旧值（MiyoujiHub / 米游姬中枢）存在时迁到新名并返回 True。"""
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_ALL_ACCESS) as key:
            hit = ""
            for name in LEGACY_VALUES:
                try:
                    value, _ = winreg.QueryValueEx(key, name)
                except FileNotFoundError:
                    continue
                if value:
                    hit = value
                    break
            if not hit:
                return False
            winreg.SetValueEx(key, APP_VALUE, 0, winreg.REG_SZ, hit)
            for name in LEGACY_VALUES:
                try:
                    winreg.DeleteValue(key, name)
                except FileNotFoundError:
                    pass
        return True
    except Exception:
        return False


def set_autostart(enabled: bool) -> tuple[bool, str]:
    try:
        import winreg

        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            if enabled:
                cmd = autostart_command()
                winreg.SetValueEx(key, APP_VALUE, 0, winreg.REG_SZ, cmd)
                for name in LEGACY_VALUES:
                    try:
                        winreg.DeleteValue(key, name)
                    except FileNotFoundError:
                        pass
                return True, "已加入开机自启"
            for name in (APP_VALUE,) + LEGACY_VALUES:
                try:
                    winreg.DeleteValue(key, name)
                except FileNotFoundError:
                    pass
            return True, "已取消开机自启"
    except Exception as exc:
        return False, f"开机自启设置失败：{exc}"


def _runas(cmd: str) -> bool:
    """ShellExecuteW(runas) 触发 UAC；用户取消返回 False。"""
    try:
        rc = ctypes.windll.shell32.ShellExecuteW(None, "runas", "cmd.exe", f"/c {cmd}", None, 0)
        return int(rc) > 32
    except Exception:
        return False


def allow_firewall(webhook_port: int, udp_port: int = 18000) -> bool:
    """放行入站：TCP webhook + UDP 发现广播。

    必须包含 public —— 家庭/手机热点常被 Windows 判定为「公用网络」，
    旧版只写 private,domain 时规则对当前网卡不生效，表现为手机永远发现不了中枢。
    """
    prog = str(sys.executable)
    rules = [
        'netsh advfirewall firewall delete rule name="MiyoujiHub-Webhook" >nul 2>nul',
        'netsh advfirewall firewall delete rule name="MiyoujiHub-UDP" >nul 2>nul',
        f'netsh advfirewall firewall add rule name="MiyoujiHub-Webhook" dir=in action=allow program="{prog}" protocol=TCP localport={webhook_port} profile=any',
        f'netsh advfirewall firewall add rule name="MiyoujiHub-UDP" dir=in action=allow program="{prog}" protocol=UDP localport={udp_port} profile=any',
    ]
    return _runas(" & ".join(rules))


def open_path(path: str | Path) -> None:
    try:
        os.startfile(str(path))  # type: ignore[attr-defined]
    except Exception:
        pass


def close_pyi_splash() -> None:
    """PyInstaller 原生启动图存在时关闭；开发模式直接返回。"""
    try:
        import pyi_splash  # type: ignore

        pyi_splash.close()
    except Exception:
        pass


def gpu_low_power_enabled() -> bool:
    """Windows「图形设置」里是否已把本程序设为节能（核显）。"""
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, GPU_KEY) as key:
            value, _ = winreg.QueryValueEx(key, str(Path(sys.executable).resolve()))
        return "GpuPreference=1;" in str(value)
    except Exception:  # noqa: BLE001
        return False


def set_gpu_low_power(enabled: bool = True) -> tuple[bool, str]:
    """写 HKCU 的 UserGpuPreferences：GpuPreference=1 为节能核显，2 为高性能独显。"""
    exe = str(Path(sys.executable).resolve())
    try:
        import winreg

        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, GPU_KEY) as key:
            if enabled:
                winreg.SetValueEx(key, exe, 0, winreg.REG_SZ, "GpuPreference=1;")
            else:
                try:
                    winreg.DeleteValue(key, exe)
                except FileNotFoundError:
                    pass
        return True, "已设为节能（核显）" if enabled else "已恢复系统默认"
    except Exception as exc:  # noqa: BLE001
        return False, f"写入 GPU 偏好失败：{exc}"


def relaunch() -> bool:
    """拉起新实例后由调用方退出旧实例；新进程会等待旧进程释放端口。"""
    try:
        import subprocess

        env = dict(os.environ)
        env["MIYOUJI_HANDOVER"] = "1"
        if getattr(sys, "frozen", False):
            cmd = [sys.executable]
            cwd = str(Path(sys.executable).parent)
        else:
            main_py = Path(__file__).resolve().parent.parent / "main.py"
            cmd = [sys.executable, str(main_py)]
            cwd = str(main_py.parent)
        subprocess.Popen(
            cmd,
            cwd=cwd,
            env=env,
            close_fds=True,
            creationflags=getattr(subprocess, "DETACHED_PROCESS", 0),
        )
        return True
    except Exception:  # noqa: BLE001
        return False


def force_window_icon(hwnd: int) -> bool:
    """用 Win32 直接把 exe 内嵌图标挂到窗口上（绕过 Qt/QSS，任务栏必现）。"""
    if sys.platform != "win32" or not hwnd:
        return False
    try:
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.windll.user32
        shell32 = ctypes.windll.shell32
        WM_SETICON = 0x0080
        ICON_BIG, ICON_SMALL = 1, 0
        LR_LOADFROMFILE = 0x0010

        big = wintypes.HICON()
        small = wintypes.HICON()
        count = shell32.ExtractIconExW(sys.executable, 0, ctypes.byref(big), ctypes.byref(small), 1)
        if not count:
            return False
        if big.value:
            user32.SendMessageW(hwnd, WM_SETICON, ICON_BIG, big)
        if small.value:
            user32.SendMessageW(hwnd, WM_SETICON, ICON_SMALL, small)
        # 窗口类图标一并设置，任务栏在部分 DPI 下取类图标
        try:
            GCLP_HICON = -14
            GCLP_HICONSM = -34
            user32.SetClassLongPtrW(hwnd, GCLP_HICON, big)
            user32.SetClassLongPtrW(hwnd, GCLP_HICONSM, small)
        except Exception:  # noqa: BLE001
            pass
        return True
    except Exception:  # noqa: BLE001
        return False


def foreground_is_fullscreen() -> bool:
    """前台窗口是否覆盖整个屏幕（近似判断：全屏游戏/视频）。"""
    try:
        user32 = ctypes.windll.user32
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return False
        rect = wintypes.RECT()
        user32.GetWindowRect(hwnd, ctypes.byref(rect))
        return (rect.right - rect.left) >= user32.GetSystemMetrics(0) * 0.98 and (
            rect.bottom - rect.top
        ) >= user32.GetSystemMetrics(1) * 0.98
    except Exception:  # noqa: BLE001
        return False


def system_idle_seconds() -> float:
    """距上次键鼠输入的秒数（用于暂停后台拉取）。"""
    try:
        class LASTINPUTINFO(ctypes.Structure):
            _fields_ = [("cbSize", wintypes.UINT), ("dwTime", wintypes.DWORD)]

        info = LASTINPUTINFO()
        info.cbSize = ctypes.sizeof(info)
        if not ctypes.windll.user32.GetLastInputInfo(ctypes.byref(info)):
            return 0.0
        millis = ctypes.windll.kernel32.GetTickCount() - info.dwTime
        return max(0.0, millis / 1000.0)
    except Exception:  # noqa: BLE001
        return 0.0

def log_dir():
    r"""日志目录：%LOCALAPPDATA%/MiYouJiHub/logs，托盘「打开日志目录」用。"""
    import os
    from pathlib import Path as _P

    base = os.environ.get("LOCALAPPDATA") or str(_P.home())
    d = _P(base) / "MiYouJiHub" / "logs"
    try:
        d.mkdir(parents=True, exist_ok=True)
    except Exception:  # noqa: BLE001
        pass
    return d
