"""系统托盘（Qt 原生 QSystemTrayIcon）。

早期用 pystray：在独立线程跑 Windows 消息循环时，图标经常注册不上
（run() 卡住、setup 回调不触发），表现为「系统托盘里没有图标」。
QSystemTrayIcon 由 Qt 自己在 GUI 线程管理，和窗口共享事件循环，稳定得多，
也不再需要第二套消息循环。
"""
from __future__ import annotations

import time

from app import version

from PySide6.QtCore import QObject, QTimer
from PySide6.QtGui import QAction, QColor, QIcon, QImage, QPainter, QPixmap
from PySide6.QtWidgets import QMenu, QSystemTrayIcon

from app import system as sysmod
from app.qr import pairing_text


_DOT_COLORS = {"ok": QColor(34, 197, 94), "cool": QColor(245, 158, 11), "wait": QColor(148, 163, 184)}


def _circle_icon(base: QIcon, state: str = "wait") -> QIcon:
    """把原图标缩到 48 再画右上角状态点：绿=手机在线，黄=米游社冷却，灰=等待连接。"""
    pm = base.pixmap(48, 48)
    if pm.isNull():
        pm = QPixmap(48, 48)
        pm.fill(QColor(0, 0, 0, 0))
    out = QPixmap(48, 48)
    out.fill(QColor(0, 0, 0, 0))
    p = QPainter(out)
    p.setRenderHint(QPainter.SmoothPixmapTransform, True)
    p.drawPixmap(0, 0, pm.scaled(48, 48))
    p.setBrush(_DOT_COLORS.get(state, _DOT_COLORS["wait"]))
    p.setPen(QColor(0, 0, 0))
    p.drawEllipse(34, 34, 14, 14)
    p.end()
    return QIcon(out)


class Tray(QObject):
    def __init__(self, hub, cfg, ico_path, on_show, win=None, on_quit=None) -> None:
        super().__init__()
        self.hub = hub
        self.cfg = cfg
        self.on_show = on_show
        self.win = win
        self.on_quit = on_quit
        self.icon = QSystemTrayIcon()
        self._base = QIcon(str(ico_path)) if ico_path else QIcon()
        self._online = False
        self._timer: QTimer | None = None
        self._alive = False

    # ---------- 菜单 ----------
    def _build_menu(self) -> QMenu:
        hub = self.hub
        m = QMenu()

        self.act_phone = QAction("手机：未连接", m)
        self.act_phone.setEnabled(False)
        self.act_resin = QAction("树脂：—", m)
        self.act_resin.setEnabled(False)
        self.act_bgi = QAction("BetterGI：—", m)
        self.act_bgi.setEnabled(False)
        self.act_star = QAction("星铁：—", m)
        self.act_star.setEnabled(False)
        self.act_myy = QAction("米游社：—", m)
        self.act_myy.setEnabled(False)
        for a in (self.act_phone, self.act_resin, self.act_bgi, self.act_star, self.act_myy):
            m.addAction(a)

        m.addSeparator()
        a_show = QAction("显示主界面", m)
        a_show.triggered.connect(lambda: self._call(self.on_show))
        m.addAction(a_show)

        a_copy = QAction("复制配对信息", m)
        a_copy.triggered.connect(self._copy_pairing)
        m.addAction(a_copy)

        a_check = QAction("检查更新", m)
        a_check.triggered.connect(lambda: hub.notify("update-check"))
        m.addAction(a_check)

        a_logs = QAction("打开日志目录", m)
        a_logs.triggered.connect(self._open_logs)
        m.addAction(a_logs)

        a_cfg = QAction("打开配置目录", m)
        a_cfg.triggered.connect(self._open_cfg)
        m.addAction(a_cfg)

        a_wh = QAction("复制 Webhook 地址", m)
        a_wh.triggered.connect(self._copy_webhook)
        m.addAction(a_wh)

        m.addSeparator()
        a_quit = QAction("退出", m)
        self.act_quit = a_quit
        if self.on_quit is not None:
            a_quit.triggered.connect(lambda: self._call(self.on_quit))
        else:
            a_quit.triggered.connect(lambda: hub.notify("quit"))
        m.addAction(a_quit)
        return m

    # ---------- 动作 ----------
    def _call(self, fn, *args) -> None:
        try:
            fn(*args)
        except Exception:  # noqa: BLE001
            pass

    def _copy_pairing(self) -> None:
        s = self.hub.snapshot()
        text = pairing_text(s["local_ip"], s["ws_port"], self.cfg.get("token", ""))
        try:
            from PySide6.QtWidgets import QApplication

            QApplication.clipboard().setText(text)
            self.hub.log("托盘：配对串已复制", "info")
        except Exception:  # noqa: BLE001
            self.hub.log("托盘：复制失败", "warn")

    def _open_logs(self) -> None:
        try:
            d = sysmod.log_dir()
            import os

            os.startfile(str(d))
        except Exception:  # noqa: BLE001
            self.hub.log("托盘：打开日志目录失败", "warn")

    def _open_cfg(self) -> None:
        try:
            import os

            path = str(self.cfg.get("_path", ""))
            d = os.path.dirname(path) if path else ""
            if not d or not os.path.isdir(d):
                self.hub.log("托盘：找不到配置文件目录", "warn")
                return
            os.startfile(d)
        except Exception:  # noqa: BLE001
            self.hub.log("托盘：打开配置目录失败", "warn")

    def _copy_webhook(self) -> None:
        url = f"http://127.0.0.1:{int(self.cfg.get('webhook_port', 8088) or 8088)}/bettergi"
        try:
            from PySide6.QtWidgets import QApplication

            QApplication.clipboard().setText(url)
            self.hub.log(f"托盘：Webhook 地址已复制 {url}", "info")
        except Exception:  # noqa: BLE001
            self.hub.log("托盘：复制 Webhook 地址失败", "warn")

    # ---------- 生命周期 ----------
    def start(self) -> None:
        if self._base.isNull():
            self.hub.log("托盘图标缺失，跳过托盘（请检查 assets/miyouji.ico）", "warn")
            return
        self.icon.setIcon(_circle_icon(self._base, "wait"))
        self.icon.setContextMenu(self._build_menu())
        self.icon.setToolTip("米游姬 · 等待连接")
        self.icon.activated.connect(self._on_activated)
        self.icon.show()
        self._alive = self.icon.isVisible()
        self.hub.log(f"系统托盘已显示：{self._alive}")
        self._timer = QTimer(self)
        self._timer.timeout.connect(self.refresh)
        self._timer.start(3000)
        self.refresh()
        import os

        if os.environ.get("MIYOUJI_TRAY_DEMO"):
            QTimer.singleShot(3000, self._demo_menu)

    def _demo_menu(self) -> None:
        """仅调试：把托盘菜单直接弹出来，便于截图取证。"""
        try:
            from PySide6.QtGui import QCursor

            self.hub.log("托盘：演示模式弹出菜单", "info")
            self.icon.contextMenu().popup(QCursor.pos())
        except Exception:  # noqa: BLE001
            pass

    def stop(self) -> None:
        self._alive = False
        try:
            if self._timer:
                self._timer.stop()
            self.icon.hide()
        except Exception:  # noqa: BLE001
            pass

    def _on_activated(self, reason) -> None:
        if reason in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick):
            self._call(self.on_show)

    def refresh(self) -> None:
        try:
            s = self.hub.snapshot()
            online = bool(s["clients"])
            cd_left0 = int(float(self.cfg.get("miyoushe_cooldown_until") or 0) - time.time())
            state = "ok" if online else ("cool" if cd_left0 > 0 else "wait")
            if state != getattr(self, "_state", None):
                self._state = state
                self._online = online
                self.icon.setIcon(_circle_icon(self._base, state))
            phone = s["clients"][0] if s["clients"] else "未连接"
            up = int(max(0, time.time() - getattr(self, "_t0", time.time())))
            hh, rem = divmod(up, 3600)
            mm, ss = divmod(rem, 60)
            ok_at = (s["stats"].get("miyoushe") or {}).get("ok_at")
            sr0 = s["stats"].get("starrail") or {}
            star_line = (f"星铁：开拓力 {sr0.get('power')}/{sr0.get('max_power') or 240}"
                         if sr0.get("power") is not None else "星铁：—")
            self.icon.setToolTip(
                "米游姬 v" + version.VERSION_NAME + "\n"
                + ("手机：已连接" if online else "手机：等待连接") + f"（{phone}）\n"
                + ("米游社：已更新" if ok_at else "米游社：待更新") + "\n"
                + star_line + f"\n运行 {hh:02d}:{mm:02d}:{ss:02d}"
                + (f"\n米游社冷却中：{cd_left0 // 60:02d}:{cd_left0 % 60:02d} 后重试" if cd_left0 > 0 else "")
            )
            self.act_phone.setText(f"手机：{phone}")
            resin = s["stats"].get("resin")
            self.act_resin.setText(f"树脂：{resin}" if resin not in (None, "") else "树脂：—")
            bgi = s["stats"].get("bgi")
            if bgi in (None, "", "null", "None"):
                bgi = "—"
            self.act_bgi.setText(f"BetterGI：{bgi}")
            sr = s["stats"].get("starrail") or {}
            if sr.get("power") is None:
                self.act_star.setText("星铁：—")
            else:
                star_txt = f"星铁：开拓力 {sr.get('power')}/{sr.get('max_power') or 240}"
                if sr.get("daily_total"):
                    star_txt += f" · 实训 {sr.get('daily_done') or 0}/{sr.get('daily_total')}"
                self.act_star.setText(star_txt)
            my = s["stats"].get("miyoushe") or {}
            cd_left = int(float(self.cfg.get("miyoushe_cooldown_until") or 0) - time.time())
            if cd_left > 0:
                self.act_myy.setText(f"米游社：限流冷却 {cd_left // 60:02d}:{cd_left % 60:02d}")
            elif not my:
                self.act_myy.setText("米游社：—")
            elif my.get("ok"):
                uid = str(my.get("uid") or self.cfg.get("miyoushe_uid") or "")
                self.act_myy.setText("米游社：已更新" + (f" · UID {uid}" if uid else ""))
            else:
                self.act_myy.setText("米游社：读取失败")
            if not self.icon.isVisible():
                self.icon.show()
        except Exception:  # noqa: BLE001
            pass

    def notify(self, title: str = "米游姬", message: str = "") -> None:
        try:
            self.icon.showMessage(title, message, QSystemTrayIcon.Information, 4000)
        except Exception:  # noqa: BLE001
            pass
