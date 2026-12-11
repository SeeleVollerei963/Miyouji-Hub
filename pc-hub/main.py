"""米游姬入口：启动自检 → Webhook / WebSocket / UDP → 托盘 + 主界面。

用法：
    python main.py                # 正常启动（窗口 + 托盘）
    python main.py --headless     # 命令行验证模式（无窗口）
    python main.py --self-check   # 环境自检
"""
from __future__ import annotations

import argparse
import json
import os
import socket
import sys
import threading
import time
from pathlib import Path

HUB_DIR = Path(__file__).resolve().parent
for stream in (sys.stdout, sys.stderr):
    try:
        stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
sys.path.insert(0, str(HUB_DIR / "vendor"))

try:  # 用 Windows 证书库（系统代理/MITM 证书），否则 requests 会 SSL 失败
    import truststore

    truststore.inject_into_ssl()
except Exception:  # noqa: BLE001
    pass
sys.path.insert(0, str(HUB_DIR))

import app as app_pkg  # noqa: E402
from app import config as config_mod  # noqa: E402
from app.hub import Hub

if os.environ.get("MIYOUJI_SELF_CHECK_UI") == "1":
    import app.ui_main  # noqa: F401  自检时校验 UI 模块可导入  # noqa: E402
from app.server_webhook import create_app  # noqa: E402
from app.wsserver import WSServer  # noqa: E402
from app.modules.genshin import GenshinPoller  # noqa: E402
from app.modules.starrail import StarRailPoller  # noqa: E402
from app.udp_broadcast import Broadcaster, primary_ipv4  # noqa: E402


_LOG_DIR = None


def _emit(text: str) -> None:
    """windowed 打包后 sys.stdout 可能为 None，安全输出到可用流。"""
    for st in (sys.stdout, sys.stderr):
        if st is None:
            continue
        try:
            st.write(text + "\n")
            st.flush()
            return
        except Exception:  # noqa: BLE001
            continue



def _boot_log_dir():
    global _LOG_DIR
    if _LOG_DIR:
        return _LOG_DIR
    try:
        import os

        base = os.environ.get("LOCALAPPDATA") or str(Path.home())
        d = Path(base) / "MiYoujiHub" / "logs"
        d.mkdir(parents=True, exist_ok=True)
        _LOG_DIR = d
    except Exception:  # noqa: BLE001
        _LOG_DIR = Path(".")
    return _LOG_DIR


def _enable_fault_log() -> None:
    """冻结包无控制台时，把崩溃/挂起栈写到 logs/fault.log，便于定位。"""
    try:
        import faulthandler

        fh = open(_boot_log_dir() / "fault.log", "a", encoding="utf-8", buffering=1)
        faulthandler.enable(file=fh, all_threads=True)
    except Exception:  # noqa: BLE001
        pass


def apply_priority() -> str:
    """进程降权到 IDLE：psutil 失败时用 Win32 API 兜底。"""
    try:
        import psutil

        psutil.Process(os.getpid()).nice(psutil.IDLE_PRIORITY_CLASS)
        return "IDLE(最低)"
    except Exception:
        pass
    try:
        import ctypes

        k32 = ctypes.windll.kernel32
        if k32.SetPriorityClass(k32.GetCurrentProcess(), 0x00000040):
            return "IDLE(最低)"
        return "设置失败(权限不足)"
    except Exception as exc:
        return f"设置失败({exc})"


def apply_gpu_preference() -> str:
    """EXE 级显卡偏好：GpuPreference=1（节能 / 核显）。打包后才生效。"""
    if not getattr(sys, "frozen", False):
        return "跳过(开发模式)"
    try:
        import winreg

        exe = str(Path(sys.executable).resolve())
        key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\DirectX\UserGpuPreferences")
        winreg.SetValueEx(key, exe, 0, winreg.REG_SZ, "GpuPreference=1;")
        winreg.CloseKey(key)
        return "已设为核显优先"
    except Exception as exc:
        return f"设置失败({exc})"


def port_in_use(host: str, port: int) -> bool:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(0.4)
    try:
        return s.connect_ex((host, port)) == 0
    finally:
        s.close()


def self_check() -> int:
    from app.icon import ensure_icon

    info = {"version": app_pkg.__version__, "python": sys.version.split()[0], "ok": True}
    for mod in ("flask", "websockets", "psutil", "pystray", "qrcode", "PySide6"):
        try:
            __import__(mod)
            info[mod] = "ok"
        except Exception as exc:
            info[mod] = f"FAIL: {exc}"
            info["ok"] = False
    info["webhook_port_8088_free"] = not port_in_use("127.0.0.1", 8088)
    info["icon"] = str(ensure_icon() or "缺失")
    _emit(json.dumps(info, ensure_ascii=False))
    return 0 if info["ok"] else 1


def _install_fault_dump() -> None:
    """MIYOUJI_FAULT=1 时定时把全部线程栈落盘（排查启动卡死用）。"""
    try:
        if os.environ.get("MIYOUJI_FAULT") != "1":
            return
        import faulthandler
        from pathlib import Path as _P

        base = _P(sys.executable).parent if getattr(sys, "frozen", False) else _P(__file__).resolve().parent
        logs = base / "logs"
        logs.mkdir(parents=True, exist_ok=True)
        fh = open(logs / f"fault-{os.getpid()}.log", "w", encoding="utf-8")
        faulthandler.dump_traceback_later(12, repeat=True, file=fh)
    except Exception:  # noqa: BLE001
        pass


def main(argv=None) -> int:
    if "--uninstall-ui" in (argv if argv is not None else sys.argv):
        from app import uninstall_ui

        return uninstall_ui.main()
    ap = argparse.ArgumentParser(prog="MiyoujiHub")
    ap.add_argument("--headless", action="store_true", help="无界面（命令行验证）")
    ap.add_argument("--webhook-port", type=int)
    ap.add_argument("--ws-port", type=int)
    ap.add_argument("--udp-port", type=int)
    ap.add_argument("--no-udp", action="store_true")
    ap.add_argument("--no-poll", action="store_true", help="不启动米游社/星铁轮询（采样器用，避免撞主实例的冷却与日志）")
    ap.add_argument("--no-tray", action="store_true")
    ap.add_argument("--autostart", action="store_true", help="由开机自启拉起（配合 silent_start 决定是否显示主窗）")
    ap.add_argument("--silent", action="store_true", help="静默启动：不显示窗口，仅驻留托盘")
    ap.add_argument("--self-check", action="store_true")
    ap.add_argument("--quit", action="store_true", help="让已在运行的实例退出")
    ap.add_argument("--simulate-update", action="store_true", help="联调：启动后直接弹出更新弹窗")
    args = ap.parse_args(argv)

    if args.self_check:
        return self_check()

    # 单实例探测必须早于任何服务启动：重复启动 / --quit 要秒回。
    # 否则端口冲突对话框会先弹出来，把第二个进程卡在对话框里。
    _qt_app = None
    splash = None  # GUI 段与 headless 段共用；提前占位避免作用域漏定义
    if not args.headless:
        from PySide6.QtWidgets import QApplication as _QApp
        from PySide6.QtNetwork import QLocalSocket as _QLS

        _qt_app = _QApp.instance() or _QApp(sys.argv[:1])
        _srv_early = f"MiyoujiHub-{os.environ.get('USERNAME', 'user')}"
        _probe_early = _QLS()
        _probe_early.connectToServer(_srv_early)
        if _probe_early.waitForConnected(150):
            _probe_early.write(b"quit" if args.quit else b"show")
            _probe_early.flush()
            _probe_early.waitForBytesWritten(300)
            _acked = _probe_early.waitForReadyRead(800) and b"ok" in bytes(_probe_early.readAll())
            _probe_early.disconnectFromServer()
            if _acked:
                os._exit(0)
            # 有残留进程但不响应（旧版僵尸）：清掉它，继续正常启动
            try:
                import psutil as _ps

                _me = os.getpid()
                for _p in _ps.process_iter(["pid", "name"]):
                    if str(_p.info.get("name", "")).lower() == "miyoujihub.exe" and _p.info["pid"] != _me:
                        _p.kill()
            except Exception:  # noqa: BLE001
                pass
    if args.quit:
        os._exit(0)

    _install_fault_dump()
    cfg = config_mod.load()
    if args.webhook_port is not None:
        cfg["webhook_port"] = args.webhook_port
    if args.ws_port is not None:
        cfg["ws_port"] = args.ws_port
    if args.udp_port is not None:
        cfg["udp_port"] = args.udp_port
    elif args.headless:
        # 采样器常见用法：headless 再起一个进程探 /health。
        # 它若沿用 18000 会跟主实例抢广播端口，导致手机发现忽好忽坏，
        # 所以 headless 默认关掉 UDP 广播（需要时显式 --udp-port 18000）。
        cfg["udp_port"] = 0

    # 成为唯一实例后，清掉旧路径残留的同名进程（更新后常见的「僵尸托盘」）
    if not args.headless:
        try:
            import psutil

            me = os.getpid()
            for _p in psutil.process_iter(["pid", "name"]):
                if str(_p.info.get("name", "")).lower() == "miyoujihub.exe" and _p.info["pid"] != me:
                    _p.kill()
        except Exception:  # noqa: BLE001
            pass

    hub = Hub(cfg)

    # 关键：把所有「主线程稍后才 import」的模块提前加载完。
    # PyInstaller 的导入器在「已有多个后台线程 + 主线程新 import」时会卡在 enum.py/importlib 锁上，
    # 表现为启动随机卡死（boot-hang 栈停在 app\tray.py:19 或 pyimod02_importers）。
    _warm = {}
    if not args.headless:
        try:
            from app.tray import Tray as _Tray
            from app.ui_main import HubWindow as _HubWindow
            from app import system as _sysmod

            _warm = {"Tray": _Tray, "HubWindow": _HubWindow, "sys": _sysmod}
            _Tray  # noqa: B018
        except Exception as exc:  # noqa: BLE001
            hub.log(f"界面模块预加载失败：{exc}", "warn")

    # 启动期看门狗：主线程在窗口构建阶段卡死时（此时正式 watchdog 还没启动）也能留下线程栈
    _boot = [time.time()]
    _boot_state = {"done": False}

    def _startup_watch() -> None:
        import traceback

        while not _boot_state["done"]:
            time.sleep(2.0)
            if _boot_state["done"]:
                return
            if time.time() - _boot[0] <= 8.0:
                continue
            try:
                base = (
                    Path(sys.executable).parent if getattr(sys, "frozen", False)
                    else Path(__file__).resolve().parent
                )
                logs = base / "logs"
                logs.mkdir(parents=True, exist_ok=True)
                stamp = time.strftime("%Y%m%d-%H%M%S")
                frames = sys._current_frames()
                names = {t.ident: t.name for t in threading.enumerate()}
                with open(logs / f"boot-hang-{stamp}.log", "w", encoding="utf-8") as f:
                    f.write(f"# 启动阶段主线程 >8s 无进展 @ {time.strftime('%F %T')}\n")
                    for ident, frame in frames.items():
                        f.write(f"\n===== thread {names.get(ident, ident)} =====\n")
                        f.write("".join(traceback.format_stack(frame)))
                return
            except Exception:  # noqa: BLE001
                return

    threading.Thread(target=_startup_watch, daemon=True, name="hub-boot-watch").start()
    ico = None
    if not args.headless:
        from app.icon import ensure_icon

        ico = ensure_icon()

    boot_note = "（开机自启）" if "--autostart" in sys.argv else ""
    hub.log(f"米游姬 v{app_pkg.__version__} 启动（Python {sys.version.split()[0]}）{boot_note}")
    hub.log(f"进程优先级：{apply_priority()} · GPU 调度：{apply_gpu_preference()}")
    hub.local_ip = primary_ipv4()
    hub.log(f"局域网地址：{hub.local_ip or '未获取'}")

    web_port = int(cfg.get("webhook_port", 8088))
    host = cfg.get("webhook_host", "127.0.0.1")
    if port_in_use(host, web_port):
        # 更新/重启时旧实例可能还没释放端口，先等最多 6 秒
        for _ in range(12):
            time.sleep(0.5)
            if not port_in_use(host, web_port):
                break
    if port_in_use(host, web_port) and _probe_running_hub(web_port):
        # 端口被另一个「已是中枢」的进程占用（例如另一会话的无头实例）：
        # 这不是错误，安静退出即可，避免弹模态框吓人。
        hub.log(
            f"已有中枢在运行（端口 {web_port} 占用中，健康检查通过），本次启动直接退出；"
            f"可访问 http://127.0.0.1:{web_port}/health 查看",
            "warn",
        )
        return 0
    if port_in_use(host, web_port):
        hub.fatal = f"Webhook 端口 {web_port} 已被占用（可能已有中枢在运行）"
        hub.log(hub.fatal, "error")
        # 半残实例会让手机连上一个没有 Webhook 的僵尸端，直接退出
        if not args.headless:
            try:
                import ctypes

                # 15 秒自动关闭：无人值守时不能把进程永久卡在对话框上
                ctypes.windll.user32.MessageBoxTimeoutW(0, hub.fatal, "米游姬", 0x10, 0, 15000)
            except Exception:  # noqa: BLE001
                pass
        return 1
    else:
        flask_app = create_app(hub, cfg)

        def run_flask():
            try:
                flask_app.run(host=host, port=web_port, threaded=True, use_reloader=False)
            except Exception as exc:
                hub.fatal = f"Webhook 启动失败：{exc}"
                hub.log(hub.fatal, "error")

        threading.Thread(target=run_flask, name="hub-webhook", daemon=True).start()
        hub.log(f"Webhook 已启动：http://127.0.0.1:{web_port}/bettergi")

    ws = WSServer(hub, cfg)
    if not ws.start(8.0):
        hub.fatal = hub.fatal or "WebSocket 端口绑定失败，请查看日志"
        hub.log("WebSocket 未能就绪", "error")

    # 天气改由手机端本地获取（用户 2026-12-11 决定）：PC 不再拉取/下发天气，
    # 避免两端数据源和时间不一致，也省掉启动时的外网阻塞。
    hub.log("天气：由手机端本地获取（PC 端不拉取）", "info")

    bcast = None
    if not args.no_udp and hub.ws_port and int(cfg.get("udp_port") or 0) > 0:
        bcast = Broadcaster(hub, cfg)
        bcast.start()
    elif int(cfg.get("udp_port") or 0) <= 0:
        hub.log("UDP 广播已关闭（headless 采样模式，避免与主实例抢端口）")
    elif not hub.ws_port:
        hub.log("WebSocket 未就绪，UDP 广播跳过", "warn")

    # 远端最低手机版本：放到后台线程（GitHub 慢时曾把启动卡住 10s+）
    def _remote_min_phone_bg() -> None:
        try:
            from app import updater as _upd

            if _upd.apply_remote_min_phone(cfg):
                config_mod.save(cfg)
                hub.log(
                    "最低手机版本已按远端配置更新：%s"
                    % (cfg.get("min_phone_name") or cfg.get("min_phone_code")),
                    "info",
                )
        except Exception as exc:  # noqa: BLE001
            hub.log("读取远端最低手机版本失败：%s" % exc, "warn")

    threading.Thread(target=_remote_min_phone_bg, name="hub-minphone", daemon=True).start()

    def _start_pollers_and_gpu() -> None:
        """轮询线程与 GPU 偏好放到首屏可见之后再起：省 1-3 秒启动时间。"""
        poller = GenshinPoller(hub, cfg)

        def _notify_phone_expired() -> None:
            hub.log("米游社 Cookie 已失效，已通过 WebSocket 通知手机端重新绑定", "warn")
            hub.broadcast({"type": "miyoushe_expired", "ts": time.time()})

        poller.on_expired = _notify_phone_expired
        if getattr(args, "no_poll", False):
            # 采样器只读 /health；再跑一套轮询会重复打接口、并在共享日志里刷「未填写 Cookie」
            hub.log("轮询已关闭（--no-poll：采样/验证模式）")
            hub.poller = poller
        else:
            poller.start()
            hub.poller = poller
        sr = StarRailPoller(hub, cfg)
        if getattr(args, "no_poll", False):
            hub.starrail_poller = sr
        else:
            sr.start()
            hub.starrail_poller = sr

        # 系统级：把本程序登记为「节能（核显）」，避免占用独显
        try:
            from app import system as _sys

            ok_gpu, msg_gpu = _sys.set_gpu_low_power(True)
            hub.log("已注册 GPU 偏好：节能核显" if ok_gpu else f"GPU 偏好未设置：{msg_gpu}", "info" if ok_gpu else "warn")
        except Exception as exc:  # noqa: BLE001
            hub.log(f"GPU 偏好设置异常：{exc}", "warn")

        def monitor_network() -> None:
            from app.udp_broadcast import primary_ipv4

            while True:
                time.sleep(20)
                try:
                    ip = primary_ipv4()
                except Exception:  # noqa: BLE001
                    continue
                if ip and ip != hub.local_ip:
                    old, hub.local_ip = hub.local_ip, ip
                    hub.log(f"网络变化：局域网地址 {old or '—'} → {ip}，广播与配对码已刷新", "warn")

        threading.Thread(target=monitor_network, name="hub-netmon", daemon=True).start()

        if args.headless:
            def stdout_listener(kind, payload):
                if kind == "log":
                    print(f"[{time.strftime('%H:%M:%S')}] {payload['msg']}", flush=True)

            hub.subscribe(stdout_listener)
            for ln in list(hub.logs):
                stdout_listener("log", ln)
            print(f"[hub] READY webhook={web_port} ws={hub.ws_port} ip={hub.local_ip}", flush=True)
            try:
                while True:
                    time.sleep(0.5)
            except KeyboardInterrupt:
                pass
            return 0

        from PySide6.QtWidgets import QApplication
        from PySide6.QtCore import QLibraryInfo, QLocale, QRect, QTranslator

        app = _qt_app if _qt_app is not None else QApplication(sys.argv[:1])
        # 中文：加载 Qt 自带 qtbase_zh_CN，右键菜单/对话框全部汉化
        try:
            QLocale.setDefault(QLocale(QLocale.Chinese, QLocale.China))
            _tr = QTranslator(app)
            _tdir = QLibraryInfo.path(QLibraryInfo.TranslationsPath)
            if _tr.load("qtbase_zh_CN", _tdir) or _tr.load("qt_zh_CN", _tdir):
                app.installTranslator(_tr)
            _tr2 = QTranslator(app)
            if _tr2.load("qt_zh_CN", _tdir):
                app.installTranslator(_tr2)
        except Exception:  # noqa: BLE001
            pass
        from PySide6.QtGui import QIcon

        app.setWindowIcon(QIcon(str(ico)) if ico else QIcon())
        # 任务栏图标：不显式设 AppUserModelID。
        # 自定义 AUMID 若没有同名快捷方式注册，Windows 会回退成通用图标；
        # 保持默认（= exe 路径）时任务栏直接取 exe 内嵌图标（已确认为米游姬）。
        splash = None
        try:
            from PySide6.QtWidgets import QSplashScreen
            from PySide6.QtGui import QPixmap

            _sp = Path(__file__).resolve().parent / "assets" / "splash.png"
            if _sp.exists():
                splash = QSplashScreen(QPixmap(str(_sp)))
                splash.show()
                app.processEvents()
        except Exception:  # noqa: BLE001
            splash = None

        from PySide6.QtNetwork import QLocalServer

        _srv_name = f"MiyoujiHub-{os.environ.get('USERNAME', 'user')}"


    app = _qt_app if _qt_app is not None else QApplication(sys.argv[:1])
    Tray = _warm.get("Tray")
    if Tray is None:
        from app.tray import Tray  # noqa: PLC0415
    _boot[0] = time.time()
    hub.log("界面构建：开始（HubWindow）", "info")
    HubWindow = _warm.get("HubWindow")
    if HubWindow is None:
        from app.ui_main import HubWindow  # noqa: PLC0415
    from app import system as sysmod
    from PySide6.QtWidgets import QMessageBox
    from PySide6.QtCore import QTimer as _QTimer

    win = HubWindow(hub, cfg, ico)
    _boot[0] = time.time()
    hub.log("界面构建：完成", "info")
    app.aboutToQuit.connect(win.save_geometry)
    win.setWindowIcon(app.windowIcon())
    # 任务栏图标兜底：直接把 exe 内嵌图标 SetIcon 到窗口
    try:
        from app.system import force_window_icon

        from PySide6.QtCore import QTimer

        _hwnd = int(win.winId())
        for _delay in (0, 400, 1500, 4000):
            QTimer.singleShot(_delay, lambda: force_window_icon(_hwnd))
    except Exception:  # noqa: BLE001
        pass
    # 只有「开机自启」才受 silent_start 影响；手动双击/快捷方式永远显示主界面
    autostart_run = bool(getattr(args, "autostart", False) or "--autostart" in sys.argv)
    silent = bool(args.silent or (autostart_run and cfg.get("silent_start")))
    _boot[0] = time.time()
    hub.log(f"主窗口 show()（silent={silent}）", "info")
    win.show()
    app.processEvents()
    _boot_state["done"] = True
    if not silent:
        hub.log("主界面已启动；关闭窗口将收起到系统托盘", "info")
    try:
        win._mark_boot_done()
    except Exception:  # noqa: BLE001
        pass
    if splash is not None:
        splash.finish(win if not silent else None)
    sysmod.close_pyi_splash()
    tray = None
    hotkey = None

    _quitting = {"done": False}

    def request_quit() -> None:
        """只允许在 GUI 线程执行：关窗口 → 退事件循环 → 强制兜底。"""
        if _quitting["done"]:
            return
        _quitting["done"] = True
        # 双保险：线程定时器不依赖 Qt 事件循环，4s 后无条件结束进程
        threading.Timer(4.0, lambda: os._exit(0)).start()
        # 先排兜底计时器：后面任何一步卡住，5s 后也必须结束进程
        _QTimer.singleShot(5000, lambda: os._exit(0))
        try:
            if hotkey is not None:
                hotkey.unregister()
        except Exception:  # noqa: BLE001
            pass
        try:
            if tray is not None:
                # QSystemTrayIcon 必须在 GUI 线程操作；hide() 很轻，不会阻塞
                tray.stop()
        except Exception:  # noqa: BLE001
            pass
        hub.log("正在退出…", "info")
        try:
            win.allow_close()
        except Exception:  # noqa: BLE001
            pass
        app.quit()
        # 再补一层：事件循环退出后 2s 仍未结束就硬退
        _QTimer.singleShot(2000, lambda: os._exit(0))

    win.on_quit_cb = request_quit

    def on_kind(kind, payload):
        if kind == "quit":
            # notify 可能来自托盘线程，必须切回 GUI 线程再碰 Qt 对象
            _QTimer.singleShot(0, request_quit)
        elif kind == "update-check":
            # 托盘「检查更新」：先亮出主界面，再在 GUI 线程触发检查，
            # 否则窗口在托盘里时点了没有任何反馈（旧版本 bug）
            def _do_check():
                try:
                    win.show_front()
                except Exception:  # noqa: BLE001
                    pass
                try:
                    win._check_update(manual=True)
                except Exception as exc:  # noqa: BLE001
                    try:
                        hub.log(f"更新检查失败：{exc}", "warn")
                    except Exception:  # noqa: BLE001
                        pass
            _QTimer.singleShot(0, _do_check)

    hub.subscribe(on_kind)
    tray = None
    hotkey = None

    def _start_side_services() -> None:
        """托盘 + 全局热键：放在首屏 show 之后执行，避免拖慢可见时间。"""
        nonlocal tray, hotkey
        t0 = time.time()
        if not args.no_tray:
            tray = Tray(hub, cfg, ico, win.show_front, win=win, on_quit=request_quit)
            win.tray = tray
            tray.start()
            app._tray = tray
        hotkey = None
        try:
            from app.hotkey import GlobalHotkey

            def _hotkey_action():
                # 热键除了显隐窗口，也顺手打断手机端正在播报的语音
                try:
                    hub.broadcast({"type": "voice_stop", "reason": "hotkey"})
                    hub.log("语音打断：热键触发，已通知手机停止播报", "info")
                except Exception:  # noqa: BLE001
                    pass
                win.toggle_front()

            hotkey = GlobalHotkey(_hotkey_action, app, hwnd_provider=lambda: int(win.winId()))
            win.hotkey_ctl = hotkey
            if bool(cfg.get("hotkey_enabled", True)):
                preferred = str(cfg.get("hotkey") or "Ctrl+Alt+M")
                candidates = [preferred] + [
                    k for k in ("Ctrl+Alt+H", "Ctrl+Alt+F9", "Ctrl+Shift+H", "Ctrl+Alt+F8")
                    if k != preferred
                ]
                registered = ""
                last_msg = ""
                for idx, spec in enumerate(candidates):
                    ok, msg = hotkey.register(spec)
                    last_msg = msg
                    if not ok:
                        continue
                    registered = spec
                    if idx > 0:
                        cfg["hotkey"] = spec
                        cfg.pop("hotkey_failed", None)
                        hub.log(
                            f"全局热键 {preferred} 被占用（{msg}），已自动改用备用键 {spec}；设置页可重新录制",
                            "warn",
                        )
                        try:
                            config_mod.save(cfg)
                        except Exception:  # noqa: BLE001
                            pass
                        if tray is not None:
                            tray.notify("全局热键已换用备用键", f"{preferred} 被占用，已改用 {spec}")
                    else:
                        hub.log("全局热键：" + msg, "info")
                    break
                if not registered:
                    cfg["hotkey_failed"] = preferred
                    hub.log(
                        f"全局热键不可用：{last_msg}；请到 设置 → 全局热键 换一个组合键，或双击托盘图标唤出窗口",
                        "error",
                    )
                    try:
                        config_mod.save(cfg)
                    except Exception:  # noqa: BLE001
                        pass
                    if tray is not None:
                        tray.notify(
                            "全局热键不可用",
                            f"{preferred} 注册失败（可能被其它程序占用）。请到 设置 → 全局热键 换一个，"
                            "或双击托盘图标打开窗口。",
                        )
            else:
                hub.log("全局热键已关闭（设置里可开启）", "info")
        except Exception as exc:  # noqa: BLE001
            hub.log(f"热键注册失败：{exc}", "error")
        hub.log(f"侧载服务（托盘/热键）就绪 {int((time.time() - t0) * 1000)}ms", "info")
        try:
            _start_pollers_and_gpu()
        except Exception as exc:  # noqa: BLE001
            hub.log(f"轮询/GPU 初始化失败：{exc}", "warn")

    # 首屏 show 之后再拉起托盘/热键（120ms，让首帧先画出来）
    _QTimer.singleShot(120, _start_side_services)

    try:
        from PySide6.QtNetwork import QLocalServer

        app._local_srv = QLocalServer()
        QLocalServer.removeServer(_srv_name)
        if app._local_srv.listen(_srv_name):
            def _on_new_conn():
                while app._local_srv.hasPendingConnections():
                    c = app._local_srv.nextPendingConnection()
                    if c is not None:
                        def _activate(_c=c):
                            payload = bytes(_c.readAll())
                            if b"quit" in payload:
                                _QTimer.singleShot(0, request_quit)
                                _c.write(b"ok")
                                _c.flush()
                                return
                            win.show_front()
                            _c.write(b"ok")
                            _c.flush()
                            try:
                                if getattr(app, "_tray", None) is not None:
                                    app._tray.notify("米游姬", "已在运行，已为你唤出窗口")
                            except Exception:  # noqa: BLE001
                                pass

                        c.readyRead.connect(_activate)
                        c.disconnected.connect(c.deleteLater)

            app._local_srv.newConnection.connect(_on_new_conn)
    except Exception:  # noqa: BLE001
        pass

    if silent:
        hub.log("静默启动：已驻留托盘，Ctrl+Alt+M 或托盘菜单可唤出窗口", "info")

    # 防火墙不再在启动时弹 UAC（会阻塞主线程、让 Windows 判定“未响应”），
    # 改为提示 + 设置页手动放行。
    if not cfg.get("firewall_prompted"):
        cfg["firewall_prompted"] = True
        config_mod.save(cfg)
        hub.log("提示：若手机发现不了中枢，请到 设置 → Windows 防火墙放行 点一次放行", "warn")

    # 主线程心跳 + 看门狗：真的卡住时把线程栈写进 logs/hang-*.log
    pulse = [time.time()]

    def _pulse() -> None:
        pulse[0] = time.time()

    hb = _QTimer()
    hb.setInterval(500)
    hb.timeout.connect(_pulse)
    hb.start()
    win._heartbeat = pulse  # 便于其他模块感知

    def _watchdog() -> None:
        dumped = 0.0
        miss = 0
        # 阈值 5s 且连续两次确认：避免整机高负载（构建/杀毒扫描）把 2s 定时器拖延成误报
        while True:
            time.sleep(2.0)
            if time.time() - pulse[0] <= 5.0:
                miss = 0
                continue
            time.sleep(1.5)
            if time.time() - pulse[0] <= 5.0:
                miss = 0
                continue
            miss += 1
            if miss < 2:
                continue
            if time.time() - dumped < 30:
                continue
            dumped = time.time()
            try:
                import traceback

                base = (
                    Path(sys.executable).parent if getattr(sys, "frozen", False)
                    else Path(__file__).resolve().parent
                )
                logs = base / "logs"
                logs.mkdir(parents=True, exist_ok=True)
                stamp = time.strftime("%Y%m%d-%H%M%S")
                frames = sys._current_frames()
                names = {t.ident: t.name for t in threading.enumerate()}
                with open(logs / f"hang-{stamp}.log", "w", encoding="utf-8") as f:
                    f.write(f"# 主线程无响应 >5s @ {time.strftime('%F %T')}\n")
                    for ident, frame in frames.items():
                        f.write(f"\n===== thread {names.get(ident, ident)} =====\n")
                        f.write("".join(traceback.format_stack(frame)))
                        if names.get(ident) == "MainThread" and len(traceback.extract_stack(frame)) <= 2:
                            f.write("  # 主线程停在 Qt 事件循环的 C++ 层（app.exec）：\n"
                                    "  # 多见于原生重绘（PrintWindow/WM_PRINT）、模态对话框或系统调用，\n"
                                    "  # 与真正的 Python 死锁不同，一般会自行恢复。\n")
                # 用带超时的线程写日志：主线程若正持有 hub 锁，这里不能把 watchdog 也拖死
                def _notify(_name=f"logs/hang-{stamp}.log") -> None:
                    try:
                        hub.log(f"检测到界面卡顿，已记录 {_name}", "error")
                    except Exception:  # noqa: BLE001
                        pass

                nt = threading.Thread(target=_notify, daemon=True)
                nt.start()
                nt.join(2.0)
            except Exception:  # noqa: BLE001
                pass

    threading.Thread(target=_watchdog, daemon=True, name="hub-watchdog").start()

    code = app.exec()
    if tray is not None:
        tray.stop()
    if bcast is not None:
        bcast.stop_now()
    return int(code)


if __name__ == "__main__":
    raise SystemExit(main())

