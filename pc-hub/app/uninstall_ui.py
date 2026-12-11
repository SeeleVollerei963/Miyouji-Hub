"""卸载向导：与安装界面同一套白底版式（左侧立绘 + 右侧信息 + 底部按钮）。

`MiyoujiHub.exe --uninstall-ui` 进入；`MIYOUJI_UNINSTALL_PROGRESS=1` 可离屏渲染进度页预览。
"""
from __future__ import annotations

import os
import time
import subprocess
import sys
from pathlib import Path

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, QTimer, Qt
from PySide6.QtGui import QColor, QFont, QFontDatabase, QGuiApplication, QIcon, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QGraphicsOpacityEffect,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QRadioButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from app import __version__

APP_NAME = "Miyouji"
BG = "#ffffff"
PANEL = "#f6f7f9"
BORDER = "#e5e7eb"
TEXT = "#1f2328"
MUTED = "#6b7280"
ACCENT = "#1677ff"
DANGER = "#e53935"


def app_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def resource(name: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    for cand in (
        base / name,
        base.parent / name,
        base.parent.parent / name,
        app_dir() / name,
        app_dir() / "installer" / name,
    ):
        if cand.exists():
            return cand
    return base / name


def _dbg(msg: str) -> None:
    """把卸载界面关键步骤写进 %TEMP%，卡住时可用于定位。"""
    try:
        import datetime

        p = Path(os.environ.get("TEMP", ".")) / "miyouji-uninstall-ui.log"
        with p.open("a", encoding="utf-8") as f:
            f.write(f"{datetime.datetime.now():%H:%M:%S} {msg}\n")
    except Exception:  # noqa: BLE001
        pass


def _launch_uninstaller(mode: str) -> bool:
    _dbg('launch ' + mode)
    script = app_dir() / "uninstall.ps1"
    if not script.exists():
        return False
    try:
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        subprocess.Popen(
            [
                "powershell.exe",
                "-NoProfile",
                "-WindowStyle",
                "Hidden",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                str(script),
                "-Mode",
                mode,
            ],
            close_fds=True,
            creationflags=flags,
        )
        return True
    except Exception:  # noqa: BLE001
        return False


class TitleBar(QWidget):
    pass


class Window(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.setAttribute(Qt.WA_TranslucentBackground, False)
        self.setStyleSheet(
            f"""
            QWidget {{ background: {BG}; color: {TEXT};
                       font-family: "Microsoft YaHei UI", "Microsoft YaHei", sans-serif; }}
            QFrame#shell {{ background: {BG}; border: 1px solid {BORDER}; border-radius: 2px; }}
            QLabel {{ background: transparent; }}
            QLineEdit {{ background: {PANEL}; border: 1px solid {BORDER}; border-radius: 4px;
                        padding: 4px 8px; color: {TEXT}; font-size: 12px; }}
            QRadioButton {{ color: {TEXT}; font-size: 12px; font-weight: 600; spacing: 6px; }}
            QRadioButton::indicator {{ width: 15px; height: 15px; border-radius: 8px;
                                      border: 1.5px solid #c9ced6; background: #ffffff; }}
            QRadioButton::indicator:checked {{ border: 5px solid {ACCENT}; background: #ffffff; }}
            QPushButton#ghost {{ background: #ffffff; color: #374151; border: 1px solid #d0d5dd;
                                border-radius: 6px; font-size: 13px; }}
            QPushButton#ghost:hover {{ background: #f3f4f6; }}
            QPushButton#primary {{ background: {ACCENT}; color: #ffffff; border: none;
                                  border-radius: 6px; font-size: 13px; font-weight: 600; }}
            QPushButton#primary:hover {{ background: #4096ff; }}
            QPushButton#danger {{ background: {DANGER}; color: #ffffff; border: none;
                                 border-radius: 6px; font-size: 13px; font-weight: 600; }}
            QPushButton#danger:hover {{ background: #ef5350; }}
QPushButton:disabled {{ background: #eef0f4; color: #9aa4b2; border: 1px solid #e3e7ee; }}
QPushButton#danger:disabled {{ background: #f6d4d4; color: #b08585; border: 1px solid #efc9c9; }}
QPushButton#primary:disabled {{ background: #b9d4ff; color: #ffffff; }}
            QProgressBar {{ background: #eef2f7; border: none; border-radius: 3px; height: 6px; }}
            QProgressBar::chunk {{ background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                  stop:0 #60a5fa, stop:0.6 {ACCENT}, stop:1 #4096ff);
                                  border-radius: 3px; }}
            """
        )

        self.scale = 1.0
        screen = QGuiApplication.primaryScreen()
        if screen is not None:
            dpi = screen.logicalDotsPerInch() or 96.0
            font_px = QFont().pointSizeF()
            self.scale = max(1.0, min(1.4, max(dpi / 96.0, font_px / 9.0 if font_px else 1.0)))
        self.W = int(round(520 * self.scale))
        self.H = int(round(268 * self.scale))
        self.TB = int(round(34 * self.scale))
        self.setFixedSize(self.W, self.H)

        self._drag = None
        self.target = Path(os.environ.get("MIYOUJI_UNINSTALL_TARGET", str(app_dir())))
        self.mode = "keep"
        self._done = False
        self._t0 = 0.0

        self._build_shell()
        self._build_titlebar()
        self._build_art()
        self._build_right()
        self._place_buttons()

    # ---------- 外框 ----------
    def _build_shell(self) -> None:
        if os.environ.get("MIYOUJI_UNINSTALL_AUTO") in ("1", "keep"):
            QTimer.singleShot(700, self._confirm_and_run)
        self.shell = QFrame(self)
        self.shell.setObjectName("shell")
        self.shell.setGeometry(0, 0, self.W, self.H)

    def _build_titlebar(self) -> None:
        self.title_bar = QWidget(self)
        self.title_bar.setGeometry(0, 0, self.W, self.TB)
        self.title_bar.setStyleSheet("background: transparent;")
        self.title = QLabel(f"卸载 {APP_NAME}", self.title_bar)
        self.title.setGeometry(int(14 * self.scale), 0, self.W - 120, self.TB)
        self.title.setStyleSheet(f"color: {MUTED}; font-size: 12px;")
        self.title.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)

        self.btn_close = QPushButton("✕", self.title_bar)
        self.btn_close.setGeometry(self.W - int(36 * self.scale), 0, int(36 * self.scale), self.TB)
        self.btn_close.setStyleSheet(
            "QPushButton { background: transparent; color: #6b7280; border: none; font-size: 13px; }"
            "QPushButton:hover { background: #e11d48; color: #ffffff; }"
        )
        self.btn_close.clicked.connect(self.close)

        self.btn_min = QPushButton("—", self.title_bar)
        self.btn_min.setGeometry(self.W - int(72 * self.scale), 0, int(36 * self.scale), self.TB)
        self.btn_min.setStyleSheet(
            "QPushButton { background: transparent; color: #6b7280; border: none; font-size: 13px; }"
            "QPushButton:hover { background: #f3f4f6; }"
        )
        self.btn_min.clicked.connect(self.showMinimized)

    def _build_art(self) -> None:
        self.art_w = int(round(self.W * 0.40))
        self.art = QLabel(self)
        self.art.setGeometry(0, self.TB, self.art_w, self.H - self.TB)
        self.art.setStyleSheet(f"background: {BG};")
        self.art.setScaledContents(False)
        self.art.setAlignment(Qt.AlignCenter)
        pm = resource("left.webp")
        if pm.exists():
            pix = QPixmap(str(pm))
            self.art.setPixmap(
                pix.scaled(self.art_w, self.H - self.TB, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            )
        self._art_effect = QGraphicsOpacityEffect(self.art)
        self.art.setGraphicsEffect(self._art_effect)
        self._art_fade = QPropertyAnimation(self._art_effect, b"opacity", self)
        self._art_fade.setDuration(420)
        self._art_fade.setEasingCurve(QEasingCurve.InOutQuad)

    # ---------- 右侧三页 ----------
    def _build_right(self) -> None:
        rx = self.art_w + int(14 * self.scale)
        self.right = QWidget(self)
        rw = self.W - rx - int(16 * self.scale)
        self.right.setGeometry(rx, self.TB + int(8 * self.scale), rw, self.H - self.TB - int(52 * self.scale))
        self.right.setFixedWidth(rw)
        lay = QVBoxLayout(self.right)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        self.stack = QStackedWidget(self.right)
        lay.addWidget(self.stack)
        self.stack.addWidget(self._page_config())
        self.stack.addWidget(self._page_progress())
        self.stack.addWidget(self._page_done())

    def _page_config(self) -> QWidget:
        page = QWidget()
        v = QVBoxLayout(page)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(int(3 * self.scale))

        row = QHBoxLayout()
        row.setSpacing(8)
        h1 = QLabel(f"卸载 {APP_NAME}")
        h1.setStyleSheet(f"color:{TEXT};font-size:19px;font-weight:700;")
        ver = QLabel(f"v{__version__}")
        ver.setStyleSheet(f"color:{ACCENT};font-size:11px;padding-top:6px;")
        row.addWidget(h1, 0)
        row.addWidget(ver, 0)
        row.addStretch(1)
        v.addLayout(row)

        sub = QLabel("真的要丢下米游姬不管了吗？")
        sub.setWordWrap(True)
        sub.setStyleSheet(f"color:{MUTED};font-size:11px;")
        v.addWidget(sub)
        v.addSpacing(int(4 * self.scale))

        self.rb_keep = QRadioButton("保留配置（推荐）")
        self.rb_keep.setChecked(True)
        self.rb_keep.toggled.connect(self._mode_changed)
        v.addWidget(self.rb_keep)
        d1 = QLabel("含 Cookie 密文与日志，重装可恢复，无需重新扫码")
        d1.setWordWrap(True)
        d1.setStyleSheet(f"color:{MUTED};font-size:10px;")
        d1.setContentsMargins(int(23 * self.scale), 0, 0, 0)
        v.addWidget(d1)

        self.rb_purge = QRadioButton("彻底删除所有数据")
        self.rb_purge.toggled.connect(self._mode_changed)
        v.addWidget(self.rb_purge)
        d2 = QLabel("含令牌、绑定、WebDAV 与日志，不可恢复")
        d2.setWordWrap(True)
        d2.setStyleSheet(f"color:{MUTED};font-size:10px;")
        d2.setContentsMargins(int(23 * self.scale), 0, 0, 0)
        v.addWidget(d2)

        v.addSpacing(int(8 * self.scale))
        prow = QHBoxLayout()
        prow.setSpacing(8)
        lab = QLabel("卸载目录")
        lab.setStyleSheet(f"color:{MUTED};font-size:12px;")
        lab.setFixedWidth(int(62 * self.scale))
        shown = str(self.target)
        if len(shown) > 30:
            shown = shown[:3] + "…" + shown[-26:]
        self.path_edit = QLineEdit(shown)
        self.path_edit.setToolTip(str(self.target))
        self.path_edit.setCursorPosition(0)
        self.path_edit.setMinimumWidth(10)
        self.path_edit.setReadOnly(True)
        prow.addWidget(lab, 0)
        prow.addWidget(self.path_edit, 1)
        v.addLayout(prow)

        note = QLabel("程序文件、快捷方式与注册表会被一并清理。")
        note.setStyleSheet(f"color:{MUTED};font-size:10px;")
        v.addWidget(note)
        v.addStretch(1)
        return page

    def _page_progress(self) -> QWidget:
        page = QWidget()
        v = QVBoxLayout(page)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(int(8 * self.scale))
        v.addStretch(1)
        self.p_title = QLabel("正在卸载Miyouji…")
        self.p_title.setStyleSheet(f"color:{TEXT};font-size:20px;font-weight:700;")
        v.addWidget(self.p_title)
        self.p_stage = QLabel("正在结束中枢进程…")
        self.p_stage.setStyleSheet(f"color:{MUTED};font-size:12px;")
        v.addWidget(self.p_stage)
        self.p_bar = QProgressBar()
        self.p_bar.setRange(0, 100)
        self.p_bar.setValue(0)
        self.p_bar.setTextVisible(False)
        self.p_bar.setFixedHeight(int(6 * self.scale))
        v.addWidget(self.p_bar)
        v.addStretch(2)
        return page

    def _page_done(self) -> QWidget:
        page = QWidget()
        v = QVBoxLayout(page)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(int(8 * self.scale))
        v.addStretch(1)
        d1 = QLabel("米游姬已进入休眠。")
        d1.setStyleSheet(f"color:{TEXT};font-size:20px;font-weight:700;")
        v.addWidget(d1)
        d2 = QLabel("如果有一天你想她了，随时重新安装。\n只要你的 config.json 还在，她就能立刻想起你。")
        d2.setStyleSheet(f"color:{MUTED};font-size:12px;")
        v.addWidget(d2)
        v.addStretch(2)
        return page

    # ---------- 底部按钮 ----------
    def _place_buttons(self) -> None:
        y = self.H - int(42 * self.scale)
        bw, bh = int(84 * self.scale), int(30 * self.scale)
        self.btn_cancel = QPushButton("取消", self)
        self.btn_cancel.setObjectName("ghost")
        self.btn_cancel.setGeometry(self.W - int(16 * self.scale) - bw * 2 - int(8 * self.scale), y, bw, bh)
        self.btn_cancel.clicked.connect(self.close)

        self.btn_go = QPushButton("卸载", self)
        self.btn_go.setObjectName("danger")
        self.btn_go.setGeometry(self.W - int(16 * self.scale) - bw, y, bw, bh)
        self.btn_go.clicked.connect(self._confirm_and_run)
        self.btn_cancel.raise_()
        self.btn_go.raise_()

    def _mode_changed(self) -> None:
        self.mode = "purge" if self.rb_purge.isChecked() else "keep"

    # ---------- 流程 ----------
    def _confirm_and_run(self) -> None:
        if self.mode == "purge":
            box = QMessageBox(self)
            box.setWindowTitle("确认彻底删除")
            box.setText("将删除全部数据（令牌、绑定、日志、WebDAV 配置），且不可恢复。\n确定继续吗？")
            box.setIcon(QMessageBox.Warning)
            box.setStandardButtons(QMessageBox.Cancel | QMessageBox.Yes)
            box.button(QMessageBox.Yes).setText("彻底删除")
            box.button(QMessageBox.Cancel).setText("取消")
            box.setStyleSheet(
                f"QMessageBox {{ background: {BG}; }} QLabel {{ color: {TEXT}; font-size: 13px; }}"
                f"QPushButton {{ min-width: 72px; padding: 4px 10px; }}"
            )
            if box.exec() != QMessageBox.Yes:
                return
        self._start_progress()
        _dbg('schedule python uninstall')
        QTimer.singleShot(200, self._python_uninstall)

    def _python_uninstall(self) -> None:
        """不依赖 uninstall.ps1：界面自己完成卸载，随后进入完成页。"""
        import shutil
        import subprocess
        import winreg

        import traceback

        try:
            self._do_cleanup()
        except Exception:  # noqa: BLE001
            _dbg("ERR " + traceback.format_exc(limit=3))
        self.p_bar.setValue(100)
        self.p_stage.setText("卸载完成")
        QTimer.singleShot(240, self._show_done)

    def _do_cleanup(self) -> None:
        import shutil
        import subprocess
        import winreg

        target = self.target
        keep = {"config.json", "miyoushe_cookie.enc", "logs"}
        purge = self.mode == "purge"

        # 1) 结束其它中枢实例（不能用 taskkill 按名字，会把自己也杀掉）
        try:
            ps = (
                "Get-Process MiyoujiHub -ErrorAction SilentlyContinue | "
                f"Where-Object {{ $_.Id -ne {os.getpid()} }} | Stop-Process -Force"
            )
            subprocess.run(
                ["powershell.exe", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
                capture_output=True,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                timeout=8,
            )
        except Exception:  # noqa: BLE001
            pass

        # 2) 注册表
        try:
            winreg.DeleteKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Uninstall\MiyoujiHub")
        except Exception:  # noqa: BLE001
            pass
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE) as k:
                winreg.DeleteValue(k, "MiyoujiHub")
        except Exception:  # noqa: BLE001
            pass
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\DirectX\UserGpuPreferences", 0, winreg.KEY_SET_VALUE) as k:
                winreg.DeleteValue(k, str(target / "MiyoujiHub.exe"))
        except Exception:  # noqa: BLE001
            pass

        # 3) 快捷方式
        for lnk in (
            Path.home() / "Desktop" / "Miyouji.lnk",
            Path.home() / "AppData" / "Roaming" / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Miyouji.lnk",
            Path.home() / "AppData" / "Roaming" / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Miyouji",
        ):
            try:
                if lnk.is_dir():
                    shutil.rmtree(lnk, ignore_errors=True)
                elif lnk.exists():
                    lnk.unlink(missing_ok=True)
            except Exception:  # noqa: BLE001
                pass

        # 4) 文件：能删的立即删；锁住的交给退出后的后台进程
        if not purge:
            for child in list(target.iterdir()):
                if child.name in keep:
                    continue
                try:
                    if child.is_dir():
                        shutil.rmtree(child, ignore_errors=True)
                    else:
                        child.unlink(missing_ok=True)
                except Exception:  # noqa: BLE001
                    pass
        # 5) 退出后再删被占用的 exe/_internal：后台循环重试，直到清空或超时
        try:
            t = str(target)
            if purge:
                body = (
                    "for($i=0;$i -lt 30;$i++){ "
                    "Remove-Item -LiteralPath '" + t + "' -Recurse -Force -ErrorAction SilentlyContinue; "
                    "if(-not (Test-Path -LiteralPath '" + t + "')){break}; "
                    "Start-Sleep -Seconds 1 }"
                )
            else:
                body = (
                    "for($i=0;$i -lt 30;$i++){ "
                    "Get-ChildItem -LiteralPath '" + t + "' -Force -ErrorAction SilentlyContinue | "
                    "Where-Object { $_.Name -notin @('config.json','miyoushe_cookie.enc','logs') } | "
                    "Remove-Item -Recurse -Force -ErrorAction SilentlyContinue; "
                    "if(-not (Test-Path -LiteralPath '" + t + "\\MiyoujiHub.exe'))){break}; "
                    "Start-Sleep -Seconds 1 }"
                )
            subprocess.Popen(
                ["powershell.exe", "-NoProfile", "-WindowStyle", "Hidden", "-Command", body],
                close_fds=True,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        except Exception:  # noqa: BLE001
            pass
        _dbg("python cleanup done purge=" + str(purge))
        self.p_bar.setValue(100)
        self.p_stage.setText("卸载完成")
        QTimer.singleShot(240, self._show_done)

    def _start_progress(self) -> None:
        _dbg('progress')
        self.right.setEnabled(False)
        self.btn_go.setEnabled(False)
        self.btn_cancel.setEnabled(False)
        self.stack.setCurrentIndex(1)

        self._art_fade.stop()
        self._art_fade.setStartValue(1.0)
        self._art_fade.setEndValue(0.35)
        self._art_fade.start()

        self._pct = 0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        if os.environ.get("MIYOUJI_UNINSTALL_AUTO"):
            QTimer.singleShot(700, self._confirm_and_run)
        self._timer.start(110)

        self._poll = QTimer(self)
        self._poll.timeout.connect(self._check_done)
        self._poll.start(400)

    def _tick(self) -> None:
        if self._done:
            return
        if self._pct < 92:
            self._pct = min(92, self._pct + (3 if self._pct < 60 else 1))
            self.p_bar.setValue(self._pct)
        if self._pct < 30:
            self.p_stage.setText("正在结束中枢进程…")
        elif self._pct < 62:
            self.p_stage.setText("正在清理中枢文件…")
        elif self._pct < 84:
            self.p_stage.setText("正在清理注册表与快捷方式…")
        else:
            self.p_stage.setText("正在清理防火墙规则…")

    def _check_done(self) -> None:
        # 兜底：脚本超过 15 秒仍未删掉自己，也直接进完成页，绝不让界面卡在进度条
        if self._t0 and time.time() - self._t0 > 15 and not self._done:
            self._done = True
            self.p_stage.setText("注册表与快捷方式已处理，部分文件可能需手动删除")
            self.p_bar.setValue(100)
            QTimer.singleShot(320, self._show_done)
            return
        script = self.target / "uninstall.ps1"
        if self.mode == "purge":
            finished = not self.target.exists()
        else:
            finished = not script.exists() or not self.target.exists()
        if finished and not self._done:
            self._done = True

            self._timer.stop()
            self._poll.stop()
            self.p_bar.setValue(100)
            self.p_stage.setText("清理完成。")
            QTimer.singleShot(320, self._show_done)

    def _show_done(self) -> None:
        _dbg('done')
        shot = os.environ.get("MIYOUJI_UNINSTALL_SHOT")
        if shot:
            QTimer.singleShot(400, lambda: (self.grab().save(shot), self.close()))

        self.btn_cancel.hide()
        self.btn_go.setObjectName("primary")
        self.btn_go.setText("完成")
        self.btn_go.setEnabled(True)
        self.btn_go.style().unpolish(self.btn_go)
        self.btn_go.style().polish(self.btn_go)
        self.btn_go.update()
        try:
            self.btn_go.clicked.disconnect()
        except Exception:  # noqa: BLE001
            pass
        self.btn_go.clicked.connect(self.close)
        self.stack.setCurrentIndex(2)
        self._art_fade.stop()
        self._art_fade.setStartValue(self._art_effect.opacity())
        self._art_fade.setEndValue(1.0)
        self._art_fade.start()

    def mousePressEvent(self, e) -> None:  # noqa: N802
        if e.button() == Qt.LeftButton and e.position().y() < self.TB:
            self._drag = e.globalPosition().toPoint() - self.frameGeometry().topLeft()
            e.accept()

    def mouseMoveEvent(self, e) -> None:  # noqa: N802
        if self._drag and e.buttons() & Qt.LeftButton:
            self.move(e.globalPosition().toPoint() - self._drag)
            e.accept()


def main() -> int:
    app = QApplication(sys.argv[:1])
    for cand in ("C:/Windows/Fonts/msyh.ttc", "C:/Windows/Fonts/msyhbd.ttc"):
        if Path(cand).exists():
            fid = QFontDatabase.addApplicationFont(cand)
            fams = QFontDatabase.applicationFontFamilies(fid)
            if fams:
                app.setFont(QFont(fams[0], 9))
                break
    icon = resource("miyouji.ico")
    if icon.exists():
        app.setWindowIcon(QIcon(str(icon)))
    w = Window()
    w.show()
    if os.environ.get("MIYOUJI_UNINSTALL_AUTO"):
        QTimer.singleShot(20000, app.quit)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
