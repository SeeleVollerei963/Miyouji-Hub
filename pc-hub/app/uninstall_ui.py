"""卸载确认界面：PySide6 自绘，避免系统灰色弹窗。

由 `MiyoujiHub.exe --uninstall-ui` 启动；选择「保留配置」或「彻底删除」后，
调用安装目录里的 uninstall.ps1 -Mode keep|purge 完成实际清理。
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QColor, QFont, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QRadioButton,
    QVBoxLayout,
)

APP_NAME = "米游姬中枢"
BG = "#12151d"
CARD = "rgba(24, 29, 43, 0.95)"
TEXT = "#ffffff"
SUB = "#b0c4de"
ACCENT = "#5db8ff"
RED = "#ff8f9a"


def app_dir() -> Path:
    return Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent.parent


class UninstallDialog(QDialog):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(f"卸载 {APP_NAME}")
        self.setFixedSize(600, 350)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self._drag = None
        self.keep_config = True

        shell = QFrame(self)
        shell.setGeometry(0, 0, 600, 350)
        shell.setObjectName("shell")
        shell.setStyleSheet(
            f"""
            QFrame#shell {{ background: {BG}; border: 1px solid rgba(255,255,255,0.12); border-radius: 14px; }}
            QLabel {{ color: {TEXT}; }}
            QRadioButton {{ color: {TEXT}; font-size: 12px; spacing: 8px; }}
            QRadioButton::indicator {{ width: 16px; height: 16px; border-radius: 8px;
                border: 2px solid rgba(255,255,255,0.35); background: transparent; }}
            QRadioButton::indicator:checked {{ border: 5px solid {ACCENT}; background: {BG}; }}
            QPushButton {{ background: rgba(255,255,255,0.08); color: {TEXT};
                border: 1px solid rgba(255,255,255,0.18); border-radius: 9px;
                padding: 8px 16px; font-size: 13px; }}
            QPushButton:hover {{ background: rgba(255,255,255,0.14); }}
            QPushButton#primary {{ background: rgba(93,184,255,0.28); color: #eaf6ff;
                border: 1px solid rgba(93,184,255,0.9); font-weight: 600; }}
            QPushButton#primary:hover {{ background: rgba(93,184,255,0.45); }}
            """
        )

        bar = QHBoxLayout()
        bar.setContentsMargins(18, 12, 12, 0)
        t = QLabel(f"卸载 {APP_NAME}")
        t.setStyleSheet(f"color:{SUB};font-size:12px;")
        bar.addWidget(t)
        bar.addStretch(1)
        self.btn_x = QPushButton("✕")
        self.btn_x.setFixedSize(30, 24)
        self.btn_x.setStyleSheet("QPushButton{border:none;background:transparent;color:#8b95a5;}QPushButton:hover{color:#fff;}")
        self.btn_x.clicked.connect(self.reject)
        bar.addWidget(self.btn_x)

        art = QLabel()
        pm = app_dir() / "assets" / "icon.png"
        if not pm.exists():
            pm = app_dir() / "assets" / "miyouji.ico"
        if pm.exists():
            pix = QPixmap(str(pm)).scaled(88, 88, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            art.setPixmap(pix)
        art.setFixedWidth(120)
        art.setAlignment(Qt.AlignTop | Qt.AlignHCenter)

        body = QVBoxLayout()
        body.setSpacing(8)
        h1 = QLabel("真的要丢下米游姬不管了吗？")
        h1.setStyleSheet("font-size:19px;font-weight:700;")
        p1 = QLabel("下次开电脑，中枢就不在了哦…… 卸载前请选择如何处理你的数据。")
        p1.setWordWrap(True)
        p1.setStyleSheet(f"color:{SUB};font-size:12px;")
        self.rb_keep = QRadioButton("保留配置（含 Cookie 密文与日志），重装可直接恢复")
        self.rb_keep.setChecked(True)
        self.rb_purge = QRadioButton("彻底删除所有数据（令牌 / 绑定 / 日志 / WebDAV）")
        self.hint = QLabel("程序文件、快捷方式、开机自启项、防火墙规则都会一并清理。")
        self.hint.setWordWrap(True)
        self.hint.setStyleSheet(f"color:{SUB};font-size:11px;")
        body.addWidget(h1)
        body.addWidget(p1)
        body.addSpacing(6)
        body.addWidget(self.rb_keep)
        body.addWidget(self.rb_purge)
        body.addWidget(self.hint)
        body.addStretch(1)

        row = QHBoxLayout()
        row.addStretch(1)
        self.btn_cancel = QPushButton("取消")
        self.btn_cancel.clicked.connect(self.reject)
        self.btn_go = QPushButton("卸载")
        self.btn_go.setObjectName("primary")
        self.btn_go.clicked.connect(self._do_uninstall)
        row.addWidget(self.btn_cancel)
        row.addWidget(self.btn_go)

        lay = QVBoxLayout(shell)
        lay.setContentsMargins(0, 0, 0, 14)
        lay.addLayout(bar)
        mid = QHBoxLayout()
        mid.setContentsMargins(18, 4, 22, 0)
        mid.addWidget(art)
        mid.addLayout(body, 1)
        lay.addLayout(mid, 1)
        lay.addLayout(row)

    def _do_uninstall(self) -> None:
        mode = "keep" if self.rb_keep.isChecked() else "purge"
        script = app_dir() / "uninstall.ps1"
        self.btn_go.setEnabled(False)
        self.btn_go.setText("正在清理…")
        if not script.exists():
            self.hint.setText(f"找不到卸载脚本：{script}")
            self.btn_go.setEnabled(True)
            self.btn_go.setText("卸载")
            return
        # 只用 CREATE_NO_WINDOW：DETACHED_PROCESS 会让 powershell 子进程空转/直接退出（实测 marker 不落地）
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        subprocess.Popen(
            [
                "powershell.exe", "-NoProfile", "-WindowStyle", "Hidden",
                "-ExecutionPolicy", "Bypass", "-File", str(script), "-Mode", mode,
            ],
            close_fds=True,
            creationflags=flags,
        )
        self.accept()


def main() -> int:
    app = QApplication(sys.argv[:1])
    app.setWindowIcon(QIcon(str(app_dir() / "assets" / "miyouji.ico")))
    dlg = UninstallDialog()
    dlg.show()
    probe = os.environ.get("MIYOUJI_UI_PROBE")
    if probe:
        try:
            Path(probe).write_text("shown", encoding="utf-8")
        except OSError:
            pass
        QTimer.singleShot(500, app.quit)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
