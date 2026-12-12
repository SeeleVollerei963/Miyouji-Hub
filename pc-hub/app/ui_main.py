"""Miyouji · 主界面（沉浸式背景 + Bento 卡片 + 玻璃质感）。

布局：左侧 200px 导航 / 右侧页头（标题 + 全局状态）+ 单页内容。
数据只读 hub.snapshot()，所有动作通过 hub / 系统接口完成，避免 UI 阻塞。
"""
from __future__ import annotations

import json
import sys
import threading
import time
from pathlib import Path

from PySide6.QtCore import (
    QEasingCurve, QEvent, QPoint, QPointF, QPropertyAnimation, QRectF, Qt, QTimer, QUrl,
    QVariantAnimation, Signal, QThread,
)
from PySide6.QtGui import (
    QPolygonF,
    QColor,
    QFont,
    QFontDatabase,
    QPolygon,
    QIcon,
    QLinearGradient,
    QPainter,
    QDesktopServices,
    QPainterPath,
    QPen,
    QPixmap,
    QTextCharFormat,
)
from PySide6.QtWidgets import (
    QGraphicsOpacityEffect,
    QApplication,
    QTextBrowser,
    QProgressBar,
    QGridLayout,
    QGraphicsDropShadowEffect,
    QStyle,
    QCheckBox,
    QComboBox,
    QDialog,
    QScrollArea,
    QSpinBox,
    QToolButton,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPlainTextEdit,
    QPushButton,
    QSizePolicy,
    QStackedWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app import __version__ as _version
from app import miyoushe_qr
from app.hotkey import MOD_ALT, MOD_CONTROL, MOD_SHIFT, MOD_WIN
from app.qr import pairing_text, qr_png
from app.modules.cookie import split_cookie
from app import system as sysmod
from app import updater, version

# ---------- 主题 ----------
BG = "#0a1019"
CARD_RGBA = "rgba(24, 29, 43, 0.88)"
CARD_SOLID = "#191e2d"
CARD_2 = "#20273a"
SUNKEN = "#17171b"
LINE = "rgba(255, 255, 255, 0.20)"
TEXT = "#ffffff"
SUB = "#b0c4de"
MUTED = "#727a88"
ACCENT = "#5db8ff"
ACCENT_DIM = "rgba(93, 184, 255, 0.16)"
PINK = "#ffb6c1"
GREEN = "#7ee2a8"
RED = "#ff8f9a"
AMBER = "#ffd08a"

QSS = f"""
* {{ font-family: "Microsoft YaHei UI", "Microsoft YaHei", "Segoe UI"; outline: none; }}
QWidget {{ color: {TEXT}; background: transparent; }}
QFrame#shell {{ background: transparent; border: 1px solid rgba(255,255,255,0.10); border-radius: 14px; }}
QFrame#nav {{ background: rgba(12, 16, 24, 0.72); border: none; border-right: 1px solid rgba(255,255,255,0.06); }}
QLabel#navtitle {{ color: #5f6877; font-size: 11px; letter-spacing: 2px; }}
QPushButton#nav {{
    background: transparent; color: #b9c1cd; border: none; border-radius: 9px;
    padding: 10px 14px; text-align: left; font-size: 14px;
}}
QPushButton#nav:hover {{ background: rgba(255,255,255,0.06); color: {TEXT}; }}
QPushButton#nav:checked {{
    background: {ACCENT_DIM}; color: {ACCENT}; font-weight: 600;
    border-left: 3px solid {ACCENT}; padding-left: 12px; border-radius: 6px;
}}
QPushButton#nav:disabled {{ color: #566070; }}
QFrame#qrbase {{ background: rgba(12, 16, 26, 0.55); border: 1px solid rgba(255,255,255,0.08); border-radius: 14px; }}
QFrame#qrwhite {{ background: #ffffff; border-radius: 10px; }}
QFrame#card {{
    background: {CARD_RGBA}; border: 1px solid {LINE}; border-radius: 14px;
}}
QLabel#cardhead {{ color: #9aa4b2; font-size: 12px; letter-spacing: 1px; }}
QLabel#key {{ color: {MUTED}; font-size: 12px; }}
QLabel#pair {{ color: #c8d2de; font-family: Consolas, "Cascadia Mono", monospace; font-size: 12px; }}
QLabel#big {{ color: {TEXT}; font-size: 46px; font-weight: 800; }}
QLabel#pagetitle {{ color: {TEXT}; font-size: 22px; font-weight: 700; }}
QLabel#pagesub {{ color: {MUTED}; font-size: 12px; }}
QPushButton {{
    background: #2c2c33; color: {TEXT}; border: 1px solid rgba(255,255,255,0.10);
    border-radius: 8px; padding: 7px 14px; font-size: 13px;
}}
QPushButton:hover {{ background: #35353d; border-color: rgba(255,255,255,0.18); }}
QPushButton#primary {{ background: rgba(93,184,255,0.24); color: #eaf6ff; border: 1px solid rgba(93,184,255,0.85); font-weight: 600; }}
QPushButton#primary:hover {{ background: rgba(93,184,255,0.40); }}
QPushButton#ghost {{ background: rgba(255,255,255,0.10); color: #d8e8f8; border: 1px solid rgba(255,255,255,0.20); padding: 5px 12px; }}
QPushButton#ghost:hover {{ background: rgba(255,255,255,0.20); border-color: rgba(93,184,255,0.65); }}
QPushButton#dangerghost {{
    background: rgba(255, 143, 154, 0.08); color: #ff9aa5;
    border: 1px solid rgba(255, 143, 154, 0.55); border-radius: 11px;
    padding: 1px 10px;
}}
QPushButton#dangerghost:hover {{ background: rgba(255, 143, 154, 0.20); }}
QPushButton#soft {{
    background: rgba(255,255,255,0.10); color: #ffffff; border: 1px solid rgba(255,255,255,0.18);
    border-radius: 7px; padding: 5px 14px;
}}
QPushButton#soft:hover {{
    background: rgba(93,184,255,0.22); border-color: rgba(93,184,255,0.75);
}}
QPushButton#link:hover {{ color: #8ed2ff; text-decoration: underline; }}
QPushButton#danger {{ background: transparent; color: {RED}; border: 1px solid rgba(248,113,113,0.45); }}
QPushButton#outlineBlue {{ background: transparent; color: {ACCENT}; border: 1px solid rgba(93,184,255,0.55); border-radius: 7px; padding: 4px 14px; font-weight: 600; }}
QPushButton#outlineBlue:hover {{ background: rgba(93,184,255,0.12); border-color: {ACCENT}; }}
QPushButton#outlineDanger {{ background: transparent; color: #b4545f; border: 1px solid rgba(180,84,95,0.45); border-radius: 8px; font-weight: 600; }}
QPushButton#outlineDanger:hover {{ background: rgba(180,84,95,0.12); border-color: #c96a75; color: #d4747f; }}
QScrollArea QScrollBar:vertical {{ background: transparent; width: 4px; margin: 0; }}
QScrollArea QScrollBar::handle:vertical {{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 rgba(255,182,193,0.55), stop:1 rgba(93,184,255,0.75)); border-radius: 2px; min-height: 28px; }}
QScrollArea QScrollBar::add-line:vertical, QScrollArea QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollArea QScrollBar::add-page:vertical, QScrollArea QScrollBar::sub-page:vertical {{ background: transparent; }}
QPushButton#link {{ background: transparent; color: {ACCENT}; border: none; padding: 2px; }}
QPushButton#link:hover {{ text-decoration: underline; }}
QLineEdit {{
    background: {SUNKEN}; border: 1px solid rgba(255,255,255,0.14); border-radius: 7px;
    padding: 3px 9px; color: {TEXT}; selection-background-color: {ACCENT};
}}
QLineEdit:focus {{ border: 1px solid {ACCENT}; }}
QComboBox {{
    background: #2c2c33; border: 1px solid rgba(255,255,255,0.10); border-radius: 8px;
    padding: 5px 22px 5px 10px; color: {SUB};
}}
QComboBox::drop-down {{
    subcontrol-origin: padding; subcontrol-position: center right;
    width: 16px; border: none; background: transparent;
}}
QComboBox::down-arrow {{ image: none; width: 0px; height: 0px; }}
QComboBox QAbstractItemView {{ background: #26262b; selection-background-color: #33333b; border: 1px solid {LINE}; }}
QTextEdit#log {{
    padding: 12px 16px;
    background: transparent; border: none; color: #d7dce3;
    font-family: Consolas, "Cascadia Mono", "Microsoft YaHei UI", monospace;
    font-size: 12px; selection-background-color: #2f4a55;
}}
QTextEdit#log QScrollBar:vertical {{ background: transparent; width: 4px; margin: 1px; }}
QTextEdit#log QScrollBar::handle:vertical {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 rgba(255,182,193,0.7), stop:1 rgba(93,184,255,0.9)); border-radius: 2px; min-height: 24px; }}
QTextEdit#log QScrollBar::add-line:vertical, QTextEdit#log QScrollBar::sub-line:vertical {{ height: 0; }}
QCheckBox {{ color: {SUB}; spacing: 8px; font-size: 13px; }}
QCheckBox::indicator {{
    width: 16px; height: 16px; border-radius: 5px;
    border: 1px solid rgba(255,255,255,0.30); background: {SUNKEN};
}}
QCheckBox::indicator:checked {{ background: {ACCENT}; border-color: {ACCENT}; }}
QScrollArea {{ background: transparent; border: none; }}
QToolTip {{ background: #26262b; color: {TEXT}; border: 1px solid {LINE}; }}
"""


def resource(name: str) -> Path:
    """在源码/冻结目录中查找资源。"""
    here = Path(__file__).resolve().parent
    for base in (Path(getattr(sys, "_MEIPASS", here.parent)), here.parent, here.parent.parent, Path.cwd()):
        p = base / "assets" / name
        if p.exists():
            return p
    return here.parent / "assets" / name


def _shadow(w: QWidget, blur: int = 26, dy: int = 6) -> None:
    eff = QGraphicsDropShadowEffect(w)
    eff.setBlurRadius(blur)
    eff.setColor(QColor(0, 0, 0, 170))
    eff.setOffset(0, dy)
    w.setGraphicsEffect(eff)


def pill(text: str, color: str, alpha: float = 0.14) -> QLabel:
    lab = QLabel(text)
    lab.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)
    rgb = QColor(color)
    lab.setStyleSheet(
        f"background: rgba({rgb.red()},{rgb.green()},{rgb.blue()},{alpha});"
        f"color: {color}; border-radius: 9px; padding: 2px 10px; font-size: 12px; font-weight: 600;"
    )
    return lab




def set_pill(lab: QLabel, text: str, color: str, alpha: float = 0.14) -> None:
    lab.setText(text)
    rgb = QColor(color)
    lab.setStyleSheet(
        f"background: rgba({rgb.red()},{rgb.green()},{rgb.blue()},{alpha});"
        f"color: {color}; border-radius: 9px; padding: 2px 10px; font-size: 12px; font-weight: 600;"
    )



def icon_pix(name: str, size: int = 28) -> QLabel:
    lab = QLabel()
    try:
        pm = QPixmap(str(resource(name)))
        lab.setPixmap(pm.scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation))
    except Exception:
        pass
    lab.setFixedSize(size, size)
    lab.setStyleSheet("background: transparent;")
    return lab


def _launch_m7(path) -> None:
    import subprocess
    try:
        subprocess.Popen([str(path)], cwd=str(path.parent), close_fds=True)
    except Exception:
        pass


def m7_exe() -> Path | None:
    """只认 D:\March7thAssistant 的官方安装位置，其余位置一律不认。"""
    cand = Path("D:/March7thAssistant/March7thAssistant.exe")
    return cand if cand.exists() else None

def parse_cookie(raw: str) -> tuple[dict, str]:
    """兼容旧调用：返回 (已知字段, 其余串)。"""
    return split_cookie(raw)


class Toggle(QWidget):
    """Win11 风格开关：46x24 圆角轨道 + 滑块，带 140ms 缓动滑动。"""

    def __init__(self, checked: bool = False, parent=None, on_change=None) -> None:
        super().__init__(parent)
        self._checked = bool(checked)
        self._on_change = on_change
        self._pos = 1.0 if self._checked else 0.0
        self.setFixedSize(46, 24)
        self.setCursor(Qt.PointingHandCursor)
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(150)
        self._anim.setEasingCurve(QEasingCurve.OutCubic)
        self._anim.valueChanged.connect(self._on_anim)

    def _on_anim(self, value) -> None:
        self._pos = float(value)
        self.update()

    def isChecked(self) -> bool:  # noqa: N802
        return self._checked

    def setChecked(self, value: bool) -> None:  # noqa: N802
        self._checked = bool(value)
        self._animate()

    def _animate(self) -> None:
        target = 1.0 if self._checked else 0.0
        self._anim.stop()
        self._anim.setStartValue(self._pos)
        self._anim.setEndValue(target)
        self._anim.start()

    def mouseReleaseEvent(self, e) -> None:  # noqa: N802
        if e.button() == Qt.LeftButton:
            self._checked = not self._checked
            self._animate()
            if self._on_change:
                self._on_change(self._checked)

    def paintEvent(self, ev) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        r = QRectF(1, 1, self.width() - 2, self.height() - 2)
        p.setPen(Qt.NoPen)
        on = QColor(ACCENT)
        off = QColor(255, 255, 255, 34)
        k = self._pos
        p.setBrush(QColor(
            int(off.red() + (on.red() - off.red()) * k),
            int(off.green() + (on.green() - off.green()) * k),
            int(off.blue() + (on.blue() - off.blue()) * k),
            int(off.alpha() + (255 - off.alpha()) * k),
        ))
        p.drawRoundedRect(r, 11, 11)
        x = 4 + (self.width() - 26) * k
        p.setBrush(QColor("#ffffff"))
        p.drawEllipse(QRectF(x, 3, 18, 18))


class PhoneIcon(QWidget):
    """连接态手机图标：极简线框，贴合扁平毛玻璃。"""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setFixedSize(44, 76)

    def paintEvent(self, ev) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        body = QRectF(7, 2, 30, 72)
        pen = QPen(QColor(200, 222, 245, 230), 1.6)
        p.setPen(pen)
        p.setBrush(QColor(255, 255, 255, 8))
        p.drawRoundedRect(body, 8, 8)
        p.drawLine(QPointF(17, 8.5), QPointF(27, 8.5))
        p.drawEllipse(QRectF(19.5, 66.5, 5, 5))
        p.setPen(QPen(QColor(93, 184, 255, 200), 1.4))
        p.drawRoundedRect(body.adjusted(4, 14, -4, -14), 5, 5)




class XButton(QPushButton):
    """手绘 ×，避免字体缺字导致按钮空白。"""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setFixedSize(28, 28)
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet("background: transparent; border: none;")

    def paintEvent(self, ev) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        col = QColor("#ffffff") if self.underMouse() else QColor("#8b96a8")
        pen = QPen(col)
        pen.setWidthF(1.6)
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        m = 9
        w, h = self.width(), self.height()
        p.drawLine(QPointF(m, m), QPointF(w - m, h - m))
        p.drawLine(QPointF(w - m, m), QPointF(m, h - m))

class CookieHelpDialog(QWidget):
    """无边框深色帮助弹窗：富文本分区、关键词高亮、复制示例。"""

    EXAMPLE = "ltuid_v2=123456789; ltoken_v2=AbCdEf0123456789; cookie_token_v2=Zx9Yw8Vu7Ts6; ltmid_v2=abcdefghij"

    def __init__(self, parent=None) -> None:
        super().__init__(parent, Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setFixedSize(620, 442)
        shell = QFrame(self)
        shell.setObjectName("helpShell")
        shell.setGeometry(0, 0, 620, 442)
        shell.setStyleSheet(
            "QFrame#helpShell { background: rgba(13,18,25,0.97);"
            " border: 1px solid rgba(255,255,255,0.10); border-radius: 18px; }"
        )
        v = QVBoxLayout(shell)
        v.setContentsMargins(26, 18, 26, 18)
        v.setSpacing(10)

        head = QHBoxLayout()
        title = QLabel("怎么取整串 Cookie")
        title.setStyleSheet(f"color: {TEXT}; font-size: 17px; font-weight: 800;")
        head.addWidget(title)
        head.addStretch(1)
        btn_x = XButton()
        btn_x.clicked.connect(self.close)
        head.addWidget(btn_x)
        v.addLayout(head)

        sec1 = QLabel("💡 复制要求")
        sec1.setStyleSheet("color: #FFB6C1; font-size: 13px; font-weight: 700;")
        v.addWidget(sec1)

        req = QFrame()
        req.setStyleSheet("QFrame { background: rgba(255,182,193,0.06); border: 1px solid rgba(255,182,193,0.18); border-radius: 10px; }")
        rl = QVBoxLayout(req)
        rl.setContentsMargins(14, 10, 14, 10)
        rl.setSpacing(4)
        for txt in (
            "只复制 Cookie 的<b>值</b>，形如 "
            "<span style='color:#FFD08A;font-family:Consolas'>ltuid_v2=...; ltoken_v2=...; </span>",
            "绝对不要带 <span style='color:#FF8F9A;font-family:Consolas'>Cookie:</span> 前缀，也不要带换行。",
            "不要用 Console 的 <span style='color:#FF8F9A;font-family:Consolas'>document.cookie</span>，"
            "它拿不到 HttpOnly 令牌。",
        ):
            lab = QLabel("• " + txt)
            lab.setWordWrap(True)
            lab.setStyleSheet(f"color: #C9D6E5; font-size: 12px; background: transparent; border: none;")
            lab.setTextFormat(Qt.RichText)
            rl.addWidget(lab)
        v.addWidget(req)

        sec2 = QLabel("🛠️ 操作步骤")
        sec2.setStyleSheet("color: #5DB8FF; font-size: 13px; font-weight: 700;")
        v.addWidget(sec2)

        step_lines = [
            '1. <span style="color:#5DB8FF">电脑浏览器</span> 打开 '
            '<a href="https://www.miyoushe.com/" style="color:#8ED2FF;text-decoration:none">miyoushe.com</a> 并登录',
            '2. 按 <span style="color:#FFB6C1;font-family:Consolas">F12</span> 打开开发者工具，'
            '切到 <span style="color:#5DB8FF">Network（网络）</span>，<b>刷新页面</b>',
            '3. 点最上方 <span style="color:#FFB6C1;font-family:Consolas">www.miyoushe.com</span> 请求，'
            '找到 <span style="color:#5DB8FF">Headers（标头）</span>',
            '4. 在 <span style="color:#5DB8FF">Request Headers（请求标头）</span> 里找到 '
            '<span style="color:#FFD08A;font-family:Consolas">Cookie</span>，复制它的值',
            '5. 粘回账号页 → 点 <span style="color:#5DB8FF">保存并验证</span>',
        ]
        step_box = QVBoxLayout()
        step_box.setContentsMargins(2, 2, 2, 2)
        step_box.setSpacing(9)
        for line in step_lines:
            lab = QLabel(line)
            lab.setTextFormat(Qt.RichText)
            lab.setWordWrap(True)
            lab.setOpenExternalLinks(True)
            lab.setTextInteractionFlags(Qt.TextBrowserInteraction)
            lab.setStyleSheet("color: #C9D6E5; font-size: 12px; background: transparent;")
            step_box.addWidget(lab)
        v.addLayout(step_box)
        v.addStretch(1)

        foot = QHBoxLayout()
        foot.setSpacing(10)
        self.copy_btn = QPushButton("复制示例")
        self.copy_btn.setMinimumHeight(30)
        self.copy_btn.setCursor(Qt.PointingHandCursor)
        self.copy_btn.setStyleSheet(
            "QPushButton { background: rgba(255,255,255,0.06); color: #cfe4f7;"
            " border: 1px solid rgba(255,255,255,0.20); border-radius: 6px; padding: 4px 14px; }"
            "QPushButton:hover { background: rgba(255,255,255,0.14); border-color: rgba(93,184,255,0.65); }"
        )
        self.copy_btn.clicked.connect(self._copy_example)
        self.copied = QLabel("")
        self.copied.setStyleSheet(f"color: {GREEN}; font-size: 10px;")
        foot.addWidget(self.copy_btn)
        foot.addWidget(self.copied)
        foot.addStretch(1)
        go = QPushButton("我知道啦，去获取")
        go.setMinimumHeight(30)
        go.setCursor(Qt.PointingHandCursor)
        go.setStyleSheet(
            "QPushButton { background: rgba(93,184,255,0.22); color: #eaf6ff;"
            " border: 1px solid rgba(93,184,255,0.85); border-radius: 6px; padding: 4px 16px; font-weight: 600; }"
            "QPushButton:hover { background: rgba(93,184,255,0.38); }"
        )
        go.clicked.connect(self._go_get)
        foot.addWidget(go)
        v.addLayout(foot)

    def _copy_example(self) -> None:
        QApplication.clipboard().setText(self.EXAMPLE)
        self.copied.setText("已复制示例")
        QTimer.singleShot(1800, lambda: self.copied.setText(""))

    def _go_get(self) -> None:
        QDesktopServices.openUrl(QUrl("https://www.miyoushe.com/"))
        self.close()


class MiyousheQRDialog(QDialog):
    """米游社网页扫码登录：本机生成二维码，轮询确认后回传 cookie/uid。"""

    def __init__(self, parent, cfg: dict) -> None:
        super().__init__(parent)
        self.cfg = cfg
        self.setWindowTitle("扫码登录米游社")
        self.setModal(True)
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setFixedSize(360, 452)
        self._shell = QFrame(self)
        self._shell.setObjectName("qr_shell")
        self._shell.setGeometry(0, 0, 360, 452)
        self.setStyleSheet(
            "QDialog { background: transparent; }"
            f"QFrame#qr_shell {{ background: #0d1219; border: 1px solid rgba(255,255,255,0.12);"
            f" border-radius: 16px; }}"
            f"QLabel {{ color: {TEXT}; }}"
            f"QLabel#key {{ color: {SUB}; }}"
            "QPushButton { background: transparent; color: #d8e8f8;"
            " border: 1px solid rgba(255,255,255,0.22); border-radius: 6px; padding: 5px 14px; }"
            "QPushButton:hover { background: rgba(93,184,255,0.16); border-color: rgba(93,184,255,0.75); color: #ffffff; }"
        )
        self.result_cookie: str | None = None
        self.result_uid: str | None = None
        self._ticket: str | None = None
        self._device = miyoushe_qr.ensure_device_id(str(cfg.get("miyoushe_qr_device_id") or ""))
        cfg["miyoushe_qr_device_id"] = self._device

        v = QVBoxLayout(self._shell)
        v.setContentsMargins(20, 14, 20, 16)
        v.setSpacing(10)

        head = QHBoxLayout()
        title = QLabel("扫码登录米游社")
        title.setStyleSheet(f"color:{TEXT};font-size:17px;font-weight:800;")
        head.addWidget(title)
        head.addStretch(1)
        btn_x = QPushButton("×")
        btn_x.setFixedSize(26, 26)
        btn_x.setCursor(Qt.PointingHandCursor)
        btn_x.setStyleSheet(
            "QPushButton { background: transparent; border: none; color: #8b96a8; font-size: 13px; }"
            "QPushButton:hover { color: #ffffff; }"
        )
        btn_x.clicked.connect(self.reject)
        head.addWidget(btn_x)
        v.addLayout(head)

        tip = QLabel("用米游社 App 右上角「扫一扫」，确认后自动写入令牌。")
        tip.setStyleSheet(f"color: {SUB}; font-size: 10px;")
        tip.setWordWrap(True)
        tip.setFixedHeight(28)
        v.addWidget(tip)

        self.qr_frame2 = QRScanFrame()
        self.qr_frame2.setFixedHeight(224)
        qf2 = QVBoxLayout(self.qr_frame2)
        qf2.setContentsMargins(10, 10, 10, 10)
        self.qr_lab = QLabel()
        self.qr_lab.setAlignment(Qt.AlignCenter)
        self.qr_lab.setStyleSheet("background: transparent;")
        qf2.addWidget(self.qr_lab)
        v.addWidget(self.qr_frame2)

        state_row = QHBoxLayout()
        state_row.setSpacing(6)
        self.state_dot = QLabel("●")
        self.state_dot.setStyleSheet(f"color: {GREEN}; font-size: 12px;")
        self.state_lab = QLabel("正在生成二维码…")
        self.state_lab.setObjectName("key")
        state_row.addStretch(1)
        state_row.addWidget(self.state_dot)
        state_row.addWidget(self.state_lab)
        state_row.addStretch(1)
        v.addLayout(state_row)

        self._dot_fx = QGraphicsOpacityEffect(self.state_dot)
        self.state_dot.setGraphicsEffect(self._dot_fx)
        self._dot_anim = QPropertyAnimation(self._dot_fx, b"opacity", self)
        self._dot_anim.setStartValue(0.3)
        self._dot_anim.setKeyValueAt(0.5, 1.0)
        self._dot_anim.setEndValue(0.3)
        self._dot_anim.setDuration(1400)
        self._dot_anim.setLoopCount(-1)
        self._dot_anim.start()

        row = QHBoxLayout()
        self.btn_refresh = QPushButton("刷新二维码")
        self.btn_refresh.setObjectName("ghost")
        self.btn_refresh.clicked.connect(self._regen)
        btn_close = QPushButton("取消")
        btn_close.setObjectName("ghost")
        btn_close.clicked.connect(self.reject)
        row.addStretch(1)
        row.addWidget(self.btn_refresh)
        row.addWidget(btn_close)
        v.addLayout(row)

        self._poll = QTimer(self)
        self._poll.setInterval(1400)
        self._poll.timeout.connect(self._check)
        QTimer.singleShot(60, self._regen)

    def _regen(self) -> None:
        self._poll.stop()
        self.state_lab.setText("正在生成二维码…")
        try:
            info = miyoushe_qr.create_qr(self._device, _http())
        except Exception as e:  # noqa: BLE001
            self.state_lab.setText(f"生成失败：{e}")
            return
        self._ticket = info["ticket"]
        try:
            from app.qr import qr_png

            pm = QPixmap()
            pm.loadFromData(qr_png(info["url"], box_size=6), "PNG")
            self.qr_lab.setPixmap(pm.scaled(190, 190, Qt.KeepAspectRatio, Qt.FastTransformation))
        except Exception:  # noqa: BLE001
            self.qr_lab.setText(info["url"])
        self.state_lab.setText("等待扫码…")
        self._poll.start()

    def _check(self) -> None:
        if not self._ticket:
            return
        try:
            data, set_cookies = miyoushe_qr.query_status(self._device, self._ticket, _http())
        except Exception as e:  # noqa: BLE001
            self.state_lab.setText(f"查询失败：{e}")
            return
        st = ((data.get("data") or {}).get("status") or "").lower()
        if st == "scanned":
            self.state_lab.setText("已扫码，请在手机上确认")
        elif st == "confirmed":
            cookie, uid, debug = miyoushe_qr.extract_cookie(data, self._device, set_cookies)
            self._poll.stop()
            if not cookie:
                self.state_lab.setText(f"确认了，但米游社没下发 Cookie（{debug}）；请改用整串 Cookie")
                return
            self.result_cookie = cookie
            self.result_uid = uid
            self.accept()
        elif st == "expired" or st == "canceled":
            self.state_lab.setText("二维码已过期，请刷新")
            self._poll.stop()


def _http():
    import requests

    return requests.Session()



class Background(QWidget):
    """全屏底图：等比裁切铺满，随窗口缩放。"""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._pix = QPixmap(str(resource("bg.jpg")))
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)

    def paintEvent(self, ev) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.SmoothPixmapTransform, True)
        clip = QPainterPath()
        clip.addRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), 14, 14)
        p.setClipPath(clip)
        if not self._pix.isNull():
            scaled = self._pix.scaled(self.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            x = (scaled.width() - self.width()) // 2
            y = (scaled.height() - self.height()) // 2
            p.drawPixmap(-x, -y, scaled)
        p.fillRect(self.rect(), QColor(6, 10, 16, 96))


class Banner(QWidget):
    """概览顶部横幅：压暗插图 + 标题。"""

    def __init__(self, parent=None, image: str = "banner.jpg", title: str = "米游姬",
                 subtitle: str = "局域网数据路由器", fit: str = "cover") -> None:
        super().__init__(parent)
        self._pix = QPixmap(str(resource(image)))
        self._title = title
        self._sub = subtitle
        # cover = 铺满裁切（概览页）；full = 整图完整显示、不裁切，高度按原图比例自适应
        self._fit = fit
        self.setFixedHeight(84)
        self.setMinimumWidth(200)

    def set_subtitle(self, text: str) -> None:
        self._sub = text
        self.update()

    def resizeEvent(self, ev) -> None:  # noqa: N802
        super().resizeEvent(ev)
        if self._fit == "full" and not self._pix.isNull() and self._pix.width() > 0:
            want = max(84, int(self.width() * self._pix.height() / self._pix.width()))
            if want != self.height():
                self.setFixedHeight(want)

    def paintEvent(self, ev) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.SmoothPixmapTransform, True)
        rect = self.rect()
        path = QPainterPath()
        path.addRoundedRect(QRectF(rect).adjusted(0.5, 0.5, -0.5, -0.5), 14, 14)
        p.setClipPath(path)
        if self._fit == "full" and not self._pix.isNull() and rect.width() > 0:
            # 整图完整显示：宽度贴合，不裁切；底部渐变只压暗文字区
            scaled = self._pix.scaledToWidth(rect.width(), Qt.SmoothTransformation)
            p.drawPixmap((rect.width() - scaled.width()) // 2, 0, scaled)
            grad = QLinearGradient(rect.left(), rect.top(), rect.left(), rect.bottom())
            grad.setColorAt(0.0, QColor(6, 10, 16, 0))
            grad.setColorAt(0.45, QColor(6, 10, 16, 46))
            grad.setColorAt(1.0, QColor(6, 10, 16, 196))
            p.fillRect(rect, grad)
        else:
            if not self._pix.isNull():
                scaled = self._pix.scaled(rect.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
                p.drawPixmap((rect.width() - scaled.width()) // 2, (rect.height() - scaled.height()) // 2, scaled)
            p.fillRect(rect, QColor(8, 12, 20, 120))
            grad = QLinearGradient(rect.left(), rect.top(), rect.right(), rect.top())
            grad.setColorAt(0, QColor(6, 10, 16, 200))
            grad.setColorAt(0.7, QColor(6, 10, 16, 60))
            grad.setColorAt(1, QColor(6, 10, 16, 170))
            p.fillRect(rect, grad)
        p.setPen(QPen(QColor(255, 255, 255, 26), 1))
        p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(QRectF(rect).adjusted(0.5, 0.5, -0.5, -0.5), 14, 14)
        p.setPen(QColor(ACCENT))
        p.fillRect(QRectF(22, rect.height() - 46, 3, 26), QColor(ACCENT))
        f = QFont("Microsoft YaHei UI", 17)
        f.setWeight(QFont.Bold)
        p.setFont(f)
        box = QRectF(36, rect.height() - 54, rect.width() - 60, 34)
        # 微弱纯白发光：多圈低透明度描边 + 深色投影
        glow = QColor(255, 255, 255, 26)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            p.setPen(glow)
            p.drawText(box.translated(dx, dy), Qt.AlignLeft | Qt.AlignVCenter, self._title)
        p.setPen(QColor(0, 0, 0, 120))
        p.drawText(box.translated(0, 2), Qt.AlignLeft | Qt.AlignVCenter, self._title)
        p.setPen(QColor("#ffffff"))
        p.drawText(box, Qt.AlignLeft | Qt.AlignVCenter, self._title)
        p.setFont(QFont("Microsoft YaHei UI", 8))
        p.setPen(QColor(176, 196, 222))
        p.drawText(QRectF(38, rect.height() - 26, rect.width() - 60, 18), Qt.AlignLeft | Qt.AlignVCenter,
                   self._sub)




class PamIcon(QWidget):
    """帕姆头：圆脸 + 两只长耳 + 眼睛。"""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setFixedSize(22, 22)

    def paintEvent(self, ev) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#8FB8FF"))
        p.drawRoundedRect(QRectF(4, 2, 5, 9), 2.5, 2.5)
        p.drawRoundedRect(QRectF(13, 2, 5, 9), 2.5, 2.5)
        p.drawEllipse(QRectF(2, 6, 18, 15))
        p.setBrush(QColor("#0B1220"))
        p.drawEllipse(QRectF(7, 11, 3, 3))
        p.drawEllipse(QRectF(12, 11, 3, 3))
        p.setPen(QPen(QColor("#0B1220"), 1.4))
        p.drawArc(QRectF(8, 13, 6, 4), 200 * 16, 140 * 16)


class DiceIcon(QWidget):
    """模拟宇宙骰子：圆角方 + 三点。"""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setFixedSize(22, 22)

    def paintEvent(self, ev) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.setPen(QPen(QColor("#8FB8FF"), 1.6))
        p.setBrush(QColor(143, 184, 255, 30))
        p.drawRoundedRect(QRectF(3, 3, 16, 16), 4, 4)
        p.setBrush(QColor("#8FB8FF"))
        p.setPen(Qt.NoPen)
        for x, y in ((7, 7), (11, 11), (15, 15)):
            p.drawEllipse(QRectF(x - 1.4, y - 1.4, 2.8, 2.8))

class StarIcon(QWidget):
    """灰色五角星（不依赖字体符号）。"""

    def __init__(self, parent=None, color: str = "#6B7280", size: int = 18) -> None:
        super().__init__(parent)
        self._color = color
        self.setFixedSize(size, size)

    def paintEvent(self, ev) -> None:  # noqa: N802
        import math

        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        cx, cy, r = self.width() / 2, self.height() / 2, min(self.width(), self.height()) / 2 - 1
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * 0.45
            pts.append(QPointF(cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
        poly = QPolygonF(pts)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(self._color))
        p.drawPolygon(poly)


class Bolt(QWidget):
    """开拓力图标：黄色闪电。"""

    def __init__(self, size: int = 34, parent=None) -> None:
        super().__init__(parent)
        self.setFixedSize(size, size)

    def paintEvent(self, ev) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        w, h = self.width(), self.height()
        path = QPainterPath()
        path.moveTo(w * 0.56, h * 0.04)
        path.lineTo(w * 0.18, h * 0.56)
        path.lineTo(w * 0.44, h * 0.56)
        path.lineTo(w * 0.34, h * 0.96)
        path.lineTo(w * 0.82, h * 0.42)
        path.lineTo(w * 0.54, h * 0.42)
        path.lineTo(w * 0.68, h * 0.04)
        path.closeSubpath()
        grad = QLinearGradient(0, 0, 0, h)
        grad.setColorAt(0, QColor("#FFE9A8"))
        grad.setColorAt(1, QColor("#F5B942"))
        p.setPen(Qt.NoPen)
        p.setBrush(grad)
        p.drawPath(path)

class Ring(QWidget):
    """树脂环形进度：粗描边 + 渐变端。"""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.value = 0
        self.maximum = 200
        self.color1 = ACCENT
        self.color2 = PINK
        self.setMinimumSize(96, 96)
        self.setMaximumSize(120, 120)

    def set_value(self, value: int, maximum: int) -> None:
        v = max(0, min(int(value), int(maximum) or 200))
        m = int(maximum) or 200
        if v == self.value and m == self.maximum:
            return
        self.value, self.maximum = v, m
        self.update()

    def paintEvent(self, ev) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        side = min(self.width(), self.height()) - 12
        rect = QRectF((self.width() - side) / 2, (self.height() - side) / 2, side, side)
        p.setPen(QPen(QColor(255, 255, 255, 22), 8, Qt.SolidLine, Qt.RoundCap))
        p.drawArc(rect, 0, 360 * 16)
        ratio = self.value / self.maximum if self.maximum else 0
        grad = QLinearGradient(rect.topLeft(), rect.bottomRight())
        grad.setColorAt(0, QColor(self.color1))
        grad.setColorAt(1, QColor(self.color2))
        p.setPen(QPen(grad, 8, Qt.SolidLine, Qt.RoundCap))
        p.drawArc(rect, 90 * 16, -int(ratio * 360 * 16))
        if self.value <= 0:
            f = p.font()
            f.setPixelSize(22)
            f.setBold(True)
            p.setFont(f)
            p.setPen(QColor(255, 255, 255, 90))
            p.drawText(rect, Qt.AlignCenter, "—")



def _media_icon(paused: bool) -> QIcon:
    """暂停=粉色双竖条；继续=蓝色三角，避免标准图标在深色下发灰。"""
    pm = QPixmap(16, 16)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing, True)
    if paused:
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#ffb6c1"))
        p.drawRoundedRect(QRectF(3, 3, 3.4, 10), 1, 1)
        p.drawRoundedRect(QRectF(9.6, 3, 3.4, 10), 1, 1)
    else:
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#5db8ff"))
        path = QPainterPath()
        path.moveTo(4.2, 2.8)
        path.lineTo(13.2, 8)
        path.lineTo(4.2, 13.2)
        path.closeSubpath()
        p.drawPath(path)
    p.end()
    return QIcon(pm)



def _glyph_icon(kind: str, color: str) -> QIcon:
    """细线框图标：pause / play / trash，全部 1.4px 描边，无填充。"""
    pm = QPixmap(18, 18)
    pm.fill(Qt.transparent)
    pr = QPainter(pm)
    pr.setRenderHint(QPainter.Antialiasing, True)
    pen = QPen(QColor(color), 1.4)
    pen.setCapStyle(Qt.RoundCap)
    pen.setJoinStyle(Qt.RoundJoin)
    pr.setPen(pen)
    pr.setBrush(Qt.NoBrush)
    if kind == "pause":
        pr.drawLine(QPointF(6, 4), QPointF(6, 14))
        pr.drawLine(QPointF(12, 4), QPointF(12, 14))
    elif kind == "play":
        path = QPainterPath()
        path.moveTo(6, 4)
        path.lineTo(14, 9)
        path.lineTo(6, 14)
        path.closeSubpath()
        pr.drawPath(path)
    elif kind == "refresh":
        pr.drawArc(QRectF(4.2, 4.2, 9.6, 9.6), 40 * 16, 280 * 16)
        pr.drawLine(QPointF(12.6, 3.6), QPointF(13.6, 6.4))
        pr.drawLine(QPointF(13.6, 6.4), QPointF(10.6, 6.6))
    else:  # trash
        pr.drawLine(QPointF(4, 6), QPointF(14, 6))
        pr.drawLine(QPointF(7.2, 4), QPointF(10.8, 4))
        pr.drawRoundedRect(QRectF(5, 6, 8, 9), 1.6, 1.6)
        pr.drawLine(QPointF(7.6, 8.6), QPointF(7.6, 12.6))
        pr.drawLine(QPointF(10.4, 8.6), QPointF(10.4, 12.6))
    pr.end()
    return QIcon(pm)


class LineIconButton(QToolButton):
    """悬停变色的细线图标按钮。"""

    def __init__(self, kind: str, base: str, hover: str, tip: str = "", parent=None) -> None:
        super().__init__(parent)
        self._kind = kind
        self._base = base
        self._hover = hover
        self._paused = False
        self.setIcon(_glyph_icon(kind, base))
        self.setFixedSize(28, 26)
        self.setCursor(Qt.PointingHandCursor)
        if tip:
            self.setToolTip(tip)

    def set_paused_state(self, paused: bool) -> None:
        self._paused = paused
        kind = "play" if paused else "pause"
        color = self._hover if paused else self._base
        self.setIcon(_glyph_icon(kind, color))

    def enterEvent(self, e) -> None:  # noqa: N802
        self.setIcon(_glyph_icon("play" if self._paused else self._kind, self._hover))
        super().enterEvent(e)

    def leaveEvent(self, e) -> None:  # noqa: N802
        self.setIcon(_glyph_icon("play" if self._paused else self._kind, self._base))
        super().leaveEvent(e)





class QRScanFrame(QFrame):
    """扫码弹窗里的二维码框：白底、1px 细边、四角 L 型角标。"""

    def paintEvent(self, ev) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        p.setPen(QPen(QColor(255, 255, 255, 40), 1))
        p.setBrush(QColor("#ffffff"))
        p.drawRoundedRect(r, 10, 10)
        pen = QPen(QColor(93, 184, 255, 235))
        pen.setWidthF(1.6)
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        L, m = 14, 6
        w, h = self.width() - m, self.height() - m
        for (x, y, dx, dy) in ((m, m, 1, 1), (w, m, -1, 1), (m, h, 1, -1), (w, h, -1, -1)):
            p.drawLine(QPointF(x, y), QPointF(x + dx * L, y))
            p.drawLine(QPointF(x, y), QPointF(x, y + dy * L))


class CustomComboBox(QComboBox):
    """原生下拉箭头全部关掉，由 paintEvent 在右侧画一个 8x5 的半透明白三角。"""

    def paintEvent(self, event) -> None:  # noqa: N802
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 255, 255, 160))
        w, h = self.width(), self.height()
        cx, cy = w - 12, h // 2
        p.drawPolygon(QPolygon([QPoint(cx - 4, cy - 2), QPoint(cx + 4, cy - 2), QPoint(cx, cy + 3)]))


class FilterCombo(CustomComboBox):
    """深色下拉：原生箭头已在 QSS 中彻底隐藏，箭头由旁边的文字 ▾ 承担。"""




class QRBracket(QFrame):
    """二维码外框：四角 18px 的极细 L 型角标（发光感），中间留空。"""

    def paintEvent(self, ev) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        pen = QPen(QColor(93, 184, 255, 235))
        pen.setWidthF(1.6)
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        L, m = 16, 3
        w, h = self.width() - m, self.height() - m
        for (x, y, dx, dy) in ((m, m, 1, 1), (w, m, -1, 1), (m, h, 1, -1), (w, h, -1, -1)):
            p.drawLine(QPointF(x, y), QPointF(x + dx * L, y))
            p.drawLine(QPointF(x, y), QPointF(x, y + dy * L))


class Chevron(QWidget):
    """纯代码绘制的细线折角，避免字体缺字与原生控件底色。"""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setFixedSize(12, 26)

    def paintEvent(self, e) -> None:  # noqa: N802
        pr = QPainter(self)
        pr.setRenderHint(QPainter.Antialiasing, True)
        pen = QPen(QColor(220, 232, 246, 220), 1.3)
        pen.setCapStyle(Qt.RoundCap)
        pr.setPen(pen)
        cx, cy = self.width() / 2, self.height() / 2 - 1
        pr.drawLine(QPointF(cx - 3.5, cy - 2), QPointF(cx, cy + 1.6))
        pr.drawLine(QPointF(cx, cy + 1.6), QPointF(cx + 3.5, cy - 2))
        pr.end()


class LogView(QTextEdit):
    LEVELS = ("全部", "仅重要", "仅报错")

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("log")
        self.setReadOnly(True)
        self.setFrameShape(QFrame.NoFrame)
        self.document().setMaximumBlockCount(300)
        self._filter = "全部"
        self._search = ""
        self._paused = False
        self._lines: list[tuple[float, str, str]] = []
        # 增量渲染：全量 clear()+300 行富文本重插会卡主线程，改为只补新增行
        self._rendered: list[tuple[float, str, str]] = []
        self._rendered_sig: tuple[str, str] | None = None

    def set_filter(self, name: str) -> None:
        self._filter = name
        self._render()

    def set_search(self, text: str) -> None:
        self._search = (text or "").strip().lower()
        self._render()

    def set_paused(self, paused: bool) -> None:
        self._paused = bool(paused)
        if not self._paused:
            self._render()

    def clear_log(self) -> None:
        self._lines.clear()
        self._rendered = []
        self.clear()

    def add_line(self, ts: float, msg: str, level: str = "info") -> None:
        self._lines.append((ts, msg, level))
        if len(self._lines) > 500:
            del self._lines[:-500]
        if self._paused:
            return
        if self._visible(msg, level):
            self._append(ts, msg, level)
        self._rendered.append((ts, msg, level))
        if len(self._rendered) > 500:
            del self._rendered[:-500]

    def load(self, items: list[tuple[float, str, str]]) -> None:
        items = list(items)[-500:]
        self._lines = items
        if self._paused:
            return
        sig = (self._search, self._filter)
        prev = self._rendered
        n = len(prev)
        # 过滤条件变了、或历史被裁剪/替换 → 退回全量重建
        if sig != self._rendered_sig or (n and (len(items) < n or items[:n] != prev)):
            self._render()
            return
        for ts, msg, level in items[n:]:
            if self._visible(msg, level):
                self._append(ts, msg, level)
            self._rendered.append((ts, msg, level))
        if len(items) != n:
            self.verticalScrollBar().setValue(self.verticalScrollBar().maximum())

    def _visible(self, msg: str, level: str) -> bool:
        if self._search and self._search not in msg.lower():
            return False
        if self._filter == "仅报错":
            return level in ("warn", "error")
        if self._filter == "仅重要":
            return level in ("warn", "error", "dup") or any(
                k in msg for k in ("已连接", "转发", "启动", "配对", "网络变化")
            )
        return True

    def _render(self) -> None:
        self.clear()
        self._rendered = []
        self._rendered_sig = (self._search, self._filter)
        for ts, msg, level in self._lines[-300:]:
            if self._visible(msg, level):
                self._append(ts, msg, level)
            self._rendered.append((ts, msg, level))
        self.verticalScrollBar().setValue(self.verticalScrollBar().maximum())

    def _append(self, ts: float, msg: str, level: str) -> None:
        fmt_ts = QTextCharFormat()
        fmt_ts.setForeground(QColor("#8ecdf5"))
        fmt_msg = QTextCharFormat()
        color = {
            "error": RED,
            "warn": AMBER,
            "dup": AMBER,
            "queue": "#93c5fd",
        }.get(level, "#d7dce3")
        if msg.startswith(("转发", "手机已连接", "实时", "手机断开", "去重丢弃", "米游社")):
            color = PINK
        fmt_msg.setForeground(QColor(color))
        cursor = self.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        cursor.insertText(time.strftime("%H:%M:%S ", time.localtime(ts)), fmt_ts)
        cursor.insertText(msg + "\n", fmt_msg)
        self.setTextCursor(cursor)



class HotkeyDialog(QDialog):
    """组合键选择对话框：修饰键勾选 + 主键下拉。

    比"按键捕获"更可靠：不依赖控件焦点，也不会被全局热键吞掉。
    """

    KEYS = (
        [(chr(c), chr(c)) for c in range(0x41, 0x5B)]
        + [(str(d), str(d)) for d in range(0, 10)]
        + [(f"F{i}", f"F{i}") for i in range(1, 13)]
        + [("Space", "Space"), ("Tab", "Tab"), ("Enter", "Enter")]
    )

    def __init__(self, spec: str, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("设置全局热键")
        self.setModal(True)
        self.setFixedWidth(340)
        self.setStyleSheet(QSS)
        from app.hotkey import parse_hotkey

        mods, vk = parse_hotkey(spec) or (0, 0x4D)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(18, 16, 18, 14)
        lay.setSpacing(10)
        tip = QLabel("至少勾选一个修饰键，再选一个主键。")
        tip.setStyleSheet(f"color:{SUB};font-size:12px;")
        lay.addWidget(tip)

        mrow = QHBoxLayout()
        self.cb_ctrl = QCheckBox("Ctrl")
        self.cb_alt = QCheckBox("Alt")
        self.cb_shift = QCheckBox("Shift")
        self.cb_win = QCheckBox("Win")
        for cb, bit in ((self.cb_ctrl, MOD_CONTROL), (self.cb_alt, MOD_ALT), (self.cb_shift, MOD_SHIFT), (self.cb_win, MOD_WIN)):
            cb.setChecked(bool(mods & bit))
            mrow.addWidget(cb)
        mrow.addStretch(1)
        lay.addLayout(mrow)

        krow = QHBoxLayout()
        krow.addWidget(QLabel("主键"))
        self.key_box = QComboBox()
        for text, val in self.KEYS:
            self.key_box.addItem(text, val)
        from app.hotkey import format_hotkey

        cur = format_hotkey(0, vk).split("+")[-1]
        idx = self.key_box.findText(cur)
        self.key_box.setCurrentIndex(max(0, idx))
        krow.addWidget(self.key_box, 1)
        lay.addLayout(krow)

        self.preview = QLabel("")
        self.preview.setStyleSheet(f"color:{ACCENT};font-weight:600;")
        lay.addWidget(self.preview)

        brow = QHBoxLayout()
        brow.addStretch(1)
        cancel = QPushButton("取消")
        ok = QPushButton("确定")
        ok.setObjectName("primary")
        ok.setFixedSize(84, 30)
        cancel.clicked.connect(self.reject)
        ok.clicked.connect(self._accept)
        brow.addWidget(cancel)
        brow.addWidget(ok)
        lay.addLayout(brow)

        for cb in (self.cb_ctrl, self.cb_alt, self.cb_shift, self.cb_win):
            cb.toggled.connect(self._update_preview)
        self.key_box.currentIndexChanged.connect(self._update_preview)
        self._update_preview()

    def _mods(self) -> int:
        m = 0
        if self.cb_ctrl.isChecked():
            m |= MOD_CONTROL
        if self.cb_alt.isChecked():
            m |= MOD_ALT
        if self.cb_shift.isChecked():
            m |= MOD_SHIFT
        if self.cb_win.isChecked():
            m |= MOD_WIN
        return m

    def _spec(self) -> str:
        from app.hotkey import format_hotkey, parse_hotkey

        key_text = self.key_box.currentText()
        parsed = parse_hotkey(key_text) or (0, 0x4D)
        return format_hotkey(self._mods(), parsed[1])

    def _update_preview(self) -> None:
        self.preview.setText("当前：" + self._spec())

    def _accept(self) -> None:
        if self._mods() == 0:
            self.preview.setText("至少勾选一个修饰键")
            return
        self.done(QDialog.Accepted)


class NavButton(QPushButton):
    def __init__(self, text: str, parent=None) -> None:
        super().__init__(text, parent)
        self.setObjectName("nav")
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(40)


class TitleBar(QWidget):
    def __init__(self, win: QMainWindow) -> None:
        super().__init__(win)
        self.win = win
        self._drag: QPoint | None = None
        self.setFixedHeight(44)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(16, 6, 12, 6)
        lay.setSpacing(10)

        self.icon = QLabel()
        self.icon.setFixedSize(18, 18)
        lay.addWidget(self.icon)
        self.title = QLabel("米游姬")
        self.title.setStyleSheet(f"color: {TEXT}; font-size: 13px; font-weight: 600;")
        lay.addWidget(self.title)
        self.ver = QLabel(f"v{_version}")
        self.ver.setStyleSheet(f"color: {ACCENT}; font-size: 11px;")
        lay.addWidget(self.ver)
        lay.addStretch(1)

        self.chip = QLabel("● 等待手机")
        self.chip.setStyleSheet(
            f"background: rgba(251,191,36,0.14); color: {AMBER}; border-radius: 9px;"
            " padding: 2px 10px; font-size: 12px;"
        )
        lay.addWidget(self.chip)
        lay.addSpacing(6)

        for text, name, slot in (
            ("—", "min", self.win.showMinimized),
            ("×", "close", self.win.close),
        ):
            b = QPushButton(text)
            b.setFixedSize(34, 28)
            b.setCursor(Qt.PointingHandCursor)
            b.setStyleSheet(
                "QPushButton { background: transparent; border: none; color: #9aa4b2;"
                f" font-size: 14px; border-radius: 6px; }}"
                "QPushButton:hover { background: rgba(255,255,255,0.10); color: #ffffff; }"
            )
            b.clicked.connect(slot)
            lay.addWidget(b)

    def set_icon(self, path: Path) -> None:
        if path and Path(path).exists():
            self.icon.setPixmap(QPixmap(str(path)).scaled(18, 18, Qt.KeepAspectRatio, Qt.SmoothTransformation))

    def mousePressEvent(self, e) -> None:  # noqa: N802
        if e.button() == Qt.LeftButton:
            self._drag = e.globalPosition().toPoint() - self.win.frameGeometry().topLeft()

    def mouseMoveEvent(self, e) -> None:  # noqa: N802
        if self._drag is not None and e.buttons() & Qt.LeftButton:
            self.win.move(e.globalPosition().toPoint() - self._drag)

    def mouseReleaseEvent(self, e) -> None:  # noqa: N802
        self._drag = None



class NotesPanel(QFrame):
    """更新日志面板：蓝色米游姬底图 + 暗色蒙层 + 微光边。"""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("notespanel")
        self._pix = QPixmap()
        try:
            self._pix = QPixmap(str(resource("notes_bg.jpg")))
        except Exception:
            pass

    def paintEvent(self, ev) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), 10, 10)
        p.setClipPath(path)
        if not self._pix.isNull():
            scaled = self._pix.scaled(self.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            p.drawPixmap(0, 0, scaled)
            p.fillRect(self.rect(), QColor(6, 11, 20, 168))
        else:
            p.fillRect(self.rect(), QColor(6, 10, 18))
        p.setClipping(False)
        p.setPen(QPen(QColor(93, 184, 255, 115), 1))
        p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), 10, 10)


class ArtCard(QFrame):
    """以插画为背景的卡片：圆角裁切 + 暗色蒙层，保证文字可读。"""

    def __init__(self, image: str, dim: int = 178, parent=None) -> None:
        super().__init__(parent)
        self._pix = QPixmap()
        self._dim = dim
        try:
            self._pix = QPixmap(str(resource(image)))
        except Exception:
            pass
        self.setAttribute(Qt.WA_StyledBackground, False)

    def paintEvent(self, ev) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), 12, 12)
        p.setClipPath(path)
        if not self._pix.isNull():
            box = self.size()
            scaled = self._pix.scaled(
                int(box.width() * 0.72), int(box.height() * 0.92),
                Qt.KeepAspectRatio, Qt.SmoothTransformation,
            )
            p.drawPixmap(box.width() - scaled.width() + 18, box.height() - scaled.height() - 6, scaled)
        p.fillRect(self.rect(), QColor(8, 13, 22, self._dim))
        p.setClipping(False)
        p.setPen(QPen(QColor(255, 255, 255, 40), 1))
        p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), 12, 12)

class UpdateDialog(QDialog):
    """更新提示：双阈值（force/prompt），支持应用内下载。"""

    progress_sig = Signal(int, int, int)   # done, total, elapsed_ms
    done_sig = Signal(bool, str)           # ok, path

    def __init__(self, parent, local: str, info: dict, force: bool = False) -> None:
        super().__init__(parent)
        self._hub = getattr(parent, "hub", None)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setModal(True)
        self.setFixedSize(520, 392)
        shell = QFrame(self)
        shell.setObjectName("shell")
        shell.setGeometry(0, 0, 520, 392)
        v = QVBoxLayout(shell)
        v.setContentsMargins(26, 22, 26, 20)
        v.setSpacing(10)

        head = QHBoxLayout()
        title = QLabel("✨ 发现米游姬新版本" if not force else "✨ 需要更新后才能继续使用")
        title.setStyleSheet(f"color:{TEXT};font-size:18px;font-weight:700;")
        title.setFixedHeight(26)
        head.addWidget(title, 0)
        head.addStretch(1)
        if not force:
            btn_x = XButton(shell)
            btn_x.clicked.connect(self.reject)
            head.addWidget(btn_x, 0, Qt.AlignTop)
        v.addLayout(head)

        badges = QHBoxLayout()
        badges.setSpacing(8)
        badges.addWidget(self._badge(f"v{local}", False), 0)
        arrow = QLabel("→")
        arrow.setStyleSheet(f"color:{MUTED};font-size:13px;")
        badges.addWidget(arrow, 0)
        badges.addWidget(self._badge(f"v{info.get('latest','')}", True), 0)
        badges.addStretch(1)
        v.addLayout(badges)

        self.body = QTextBrowser()
        self.body.setOpenExternalLinks(True)
        self.body.setFrameShape(QFrame.NoFrame)
        self.body.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.body.setStyleSheet(
            "QTextBrowser { background: rgba(0,0,0,0.30); border: 1px solid rgba(255,255,255,0.08);"
            " border-radius: 10px; padding: 10px 12px; color: #B8C4D2; font-size: 12px; }"
            "QScrollBar:vertical { background: transparent; width: 4px; margin: 2px; }"
            "QScrollBar::handle:vertical { background: rgba(255,255,255,0.18); border-radius: 2px; min-height: 24px; }"
            "QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }"
        )
        self.body.setHtml(self._notes_html(info.get("body") or ""))
        QTimer.singleShot(0, self._fit_body)
        panel = NotesPanel()
        pl = QVBoxLayout(panel)
        pl.setContentsMargins(12, 10, 12, 10)
        self.body.setFrameShape(QFrame.NoFrame)
        self.body.setStyleSheet(
            "QTextBrowser { background: transparent; border: none; color: #E4EEF9; }"
        )
        self.body.viewport().setAutoFillBackground(False)
        self.body.viewport().setStyleSheet("background: transparent;")
        pl.addWidget(self.body)
        v.addWidget(panel, 0)
        self._fit_body()

        self.progress = QWidget()
        pv = QVBoxLayout(self.progress)
        pv.setContentsMargins(2, 10, 2, 6)
        pv.setSpacing(8)
        pv.addStretch(1)
        self.pbar = QProgressBar()
        self.pbar.setRange(0, 100)
        self.pbar.setTextVisible(False)
        self.pbar.setFixedHeight(8)
        self.pbar.setStyleSheet(
            "QProgressBar { background: rgba(255,255,255,0.08); border: none; border-radius: 4px; }"
            "QProgressBar::chunk { border-radius: 4px;"
            " background: qlineargradient(x1:0, y1:0, x2:1, y2:0,"
            " stop:0 #FFB6C1, stop:0.55 #B9A7FF, stop:1 #5DB8FF); }"
        )
        pv.addWidget(self.pbar)
        self.plabel = QLabel("正在连接下载…")
        self.plabel.setStyleSheet(f"color:{SUB};font-size:11px;")
        pv.addWidget(self.plabel)
        pv.addStretch(2)
        v.addWidget(self.progress, 1)
        self.progress.hide()

        foot = QHBoxLayout()
        foot.setSpacing(10)
        foot.addStretch(1)
        if not force:
            later = QPushButton("稍后提醒")
            later.setObjectName("ghost")
            later.setFixedHeight(32)
            later.setMinimumWidth(92)
            later.clicked.connect(self._later)
            foot.addWidget(later)
            self.later_btn = later
        self.go = QPushButton("立即更新")
        self.go.setObjectName("primary")
        self.go.setStyleSheet(
            "QPushButton { background:#5DB8FF; color:#06121F; border:none; border-radius:7px;"
            " font-weight:700; padding:0 18px; }"
            "QPushButton:hover { background:#7FC8FF; }"
            "QPushButton:pressed { background:#3FA6F0; }"
        )
        self.go.setFixedHeight(32)
        self.go.setMinimumWidth(150)
        self.go.clicked.connect(self._start)
        foot.addWidget(self.go)
        v.addLayout(foot)

        self._url = info.get("url") or version.release_page()
        self._latest = info.get("latest") or ""
        self._asset = ""
        self._t0 = 0
        self.progress_sig.connect(self._on_progress)
        self.done_sig.connect(self._on_done)

    # ---------- 视觉 ----------
    def _badge(self, text: str, accent: bool) -> QLabel:
        lab = QLabel(text)
        lab.setAlignment(Qt.AlignCenter)
        lab.setFixedHeight(24)
        lab.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        if accent:
            lab.setStyleSheet(
                "color:#EAF6FF;background:rgba(93,184,255,0.22);"
                "border:1px solid rgba(93,184,255,0.75);border-radius:9px;"
                "padding:2px 9px;font-size:11px;font-weight:600;"
            )
        else:
            lab.setStyleSheet(
                "color:#9AA6B4;background:rgba(255,255,255,0.06);"
                "border:1px solid rgba(255,255,255,0.10);border-radius:9px;"
                "padding:2px 9px;font-size:11px;"
            )
        return lab

    def _notes_html(self, text: str) -> str:
        import html as _html

        lines = []
        for raw in (text or "（本次更新未附带说明）").splitlines():
            line = raw.strip()
            if not line:
                lines.append("")
                continue
            low = line.lower()
            if line.startswith(("🟢", "✨")) or "新增" in line[:6]:
                color = "#7EE2A8"
            elif line.startswith(("🔧", "🛠")) or "修复" in line[:6]:
                color = "#FFD08A"
            elif "优化" in line[:6] or "改进" in line[:6]:
                color = "#8ED2FF"
            else:
                color = "#B8C4D2"
            lines.append(f'<div style="color:{color};margin:2px 0">{_html.escape(line)}</div>')
        return "".join(lines)

    def _fit_body(self) -> None:
        doc = self.body.document()
        doc.setTextWidth(440)
        h = doc.size().height()
        self.body.setFixedHeight(max(96, min(int(h) + 22, 200)))

    # ---------- 行为 ----------
    def _later(self) -> None:
        self.done(2)

    def _start(self) -> None:
        self.go.setEnabled(False)
        self.go.setText("正在准备…")
        threading.Thread(target=self._resolve_and_download, daemon=True).start()

    def _resolve_and_download(self) -> None:
        import os
        import tempfile

        try:
            self._ubg(f"更新：开始解析 {self._latest} 的安装包附件")
            assets = updater.fetch_assets(self._latest)
            url = ""
            digest = ""
            for a in assets:
                if str(a.get("name", "")).lower().endswith(".exe"):
                    url = a.get("browser_download_url") or ""
                    digest = str(a.get("digest") or "")
                    break
            if not url:
                gone = not assets
                self._ubg("更新：Release 里没有 .exe 附件（可能是上传中断或已下架）")
                self.done_sig.emit(
                    False,
                    "GONE:该版本的安装包已下架或上传缺失" if gone
                    else "ERR:Release 里没有安装包附件，请到网页手动下载",
                )
                return
            dest = os.path.join(tempfile.gettempdir(), f"MiyoujiHub.Install.{self._latest}.exe")
            self._t0 = int(time.time() * 1000)
            self._ubg(f"更新：开始下载 {url} -> {dest}")
            err = updater.download_verified(
                url, dest, digest,
                on_progress=lambda d, t: self.progress_sig.emit(d, t, 0),
            )
            if err:
                self._ubg("更新：下载失败 " + err)
                self.done_sig.emit(False, "ERR:" + err)
                return
            self._ubg(f"更新：下载完成 {os.path.getsize(dest)} 字节（SHA-256 校验通过）")
            updater.cleanup_old_installers(keep=dest)
            self.done_sig.emit(True, dest)
        except Exception as exc:  # noqa: BLE001
            msg = f"{type(exc).__name__}: {exc}"
            self._ubg("更新：异常 " + msg)
            self.done_sig.emit(False, "ERR:" + msg)

    def _ubg(self, msg: str) -> None:
        """更新过程写中枢日志（失败也要留下原因，不再卡在「正在准备…」）。"""
        hub = getattr(self, "_hub", None)
        try:
            if hub is not None:
                hub.log(msg, "warn" if "异常" in msg or "失败" in msg else "info")
        except Exception:  # noqa: BLE001
            pass
        try:
            updater._dbg(msg)
        except Exception:  # noqa: BLE001
            pass

    def _on_progress(self, done: int, total: int, _ms: int) -> None:
        if self.body.isVisible():
            self.body.hide()
            self.progress.show()
        pct = int(done * 100 / total) if total else min(99, done // (3 * 1024 * 1024))
        self.pbar.setValue(pct)
        elapsed = max(0.4, (time.time() * 1000 - self._t0) / 1000)
        speed = done / elapsed / (1024 * 1024)
        self.plabel.setText(f"正在极速下载 {pct}%（{speed:.1f} MB/s）")

    def _recheck(self) -> None:
        parent = self.parent()
        self.reject()
        try:
            parent._check_update(manual=True)
        except Exception:  # noqa: BLE001
            pass

    def _on_done(self, ok: bool, path: str) -> None:
        import os
        import subprocess

        if not ok:
            self.progress.hide()
            self.body.show()
            gone = path.startswith("GONE:")
            reason = path.split(":", 1)[1] if path.startswith(("ERR:", "GONE:")) else "网络异常或超时"
            if gone:
                msg = ("该版本的安装包已下架或上传缺失（Release 被删 / 附件 404）。"
                       "点「重新检查」获取当前最新版本。")
            else:
                msg = f"下载失败：{reason}（也可点「稍后提醒」后到网页手动下载）"
            self.body.setHtml(
                f'<div style="color:#ff9b9b;font-size:12px;line-height:1.8">{msg}</div>'
            )
            self.go.setEnabled(True)
            if gone:
                self.go.setText("重新检查")
                try:
                    self.go.clicked.disconnect()
                except Exception:  # noqa: BLE001
                    pass
                self.go.clicked.connect(self._recheck)
            else:
                self.go.setText("重试")
            self._ubg(f"更新失败：{reason}")
            return
        self.plabel.setText("下载完成，正在启动安装程序…")
        self.pbar.setValue(100)
        try:
            subprocess.Popen([path])
        except Exception:  # noqa: BLE001
            QDesktopServices.openUrl(QUrl(self._url))
        QTimer.singleShot(1200, lambda: os._exit(0))

    def paintEvent(self, e) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.setBrush(QColor(16, 22, 32, 250))
        p.setPen(QPen(QColor(255, 255, 255, 26), 1))
        p.drawRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), 16, 16)



class MinPhoneDialog(QDialog):
    """最低手机版本：版本名 + versionCode，二次点击确认。"""

    def __init__(self, parent, cfg: dict) -> None:
        super().__init__(parent)
        self.cfg = cfg
        self.armed = False
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setFixedSize(430, 300)
        self.setStyleSheet(
            "QDialog { background: transparent; }"
            "QFrame#shell { background: #0D1219; border: 1px solid rgba(255,255,255,0.12);"
            " border-radius: 14px; }"
            "QLabel { color: #E9F1FA; }"
            "QLabel#key { color: #8A94A6; }"
            "QLineEdit { background: #20273A; border: 1px solid rgba(255,255,255,0.14);"
            " border-radius: 7px; padding: 4px 9px; color: #FFFFFF; }"
            "QLineEdit:focus { border: 1px solid #5DB8FF; }"
            "QPushButton#ghost { background: rgba(255,255,255,0.08); color: #D8E8F8;"
            " border: 1px solid rgba(255,255,255,0.18); border-radius: 7px; padding: 5px 14px; }"
            "QPushButton#ghost:hover { background: rgba(255,255,255,0.18); }"
            "QPushButton#primary { background: #5DB8FF; color: #06121F; border: none;"
            " border-radius: 7px; padding: 5px 14px; font-weight: 700; }"
            "QPushButton#primary:hover { background: #7FC8FF; }"
        )
        shell = QFrame(self)
        shell.setObjectName("shell")
        shell.setGeometry(0, 0, 430, 300)
        v = QVBoxLayout(shell)
        v.setContentsMargins(24, 20, 24, 18)
        v.setSpacing(10)
        title = QLabel("最低手机版本")
        title.setStyleSheet(f"color:{TEXT};font-size:17px;font-weight:700;")
        v.addWidget(title)
        sub = QLabel("低于该版本的手机连接时会被断开并提示更新；版本号填 0 表示不限制。")
        sub.setWordWrap(True)
        sub.setStyleSheet(f"color:{MUTED};font-size:11px;")
        v.addWidget(sub)

        row1 = QHBoxLayout()
        lab1 = QLabel("版本名")
        lab1.setFixedWidth(72)
        lab1.setObjectName("key")
        self.name = QLineEdit(str(cfg.get("min_phone_name") or ""))
        self.name.setPlaceholderText("如 1.9.2")
        row1.addWidget(lab1)
        row1.addWidget(self.name, 1)
        v.addLayout(row1)

        row2 = QHBoxLayout()
        lab2 = QLabel("versionCode")
        lab2.setFixedWidth(72)
        lab2.setObjectName("key")
        self.code = QLineEdit(str(int(cfg.get("min_phone_code") or 0)))
        self.code.setPlaceholderText("如 1092；0 = 不限制")
        row2.addWidget(lab2)
        row2.addWidget(self.code, 1)
        v.addLayout(row2)

        self.warn = QLabel("")
        self.warn.setWordWrap(True)
        self.warn.setStyleSheet("color:#FF8F9A;font-size:11px;")
        v.addWidget(self.warn)
        v.addStretch(1)

        foot = QHBoxLayout()
        foot.addStretch(1)
        cancel = QPushButton("取消")
        cancel.setObjectName("ghost")
        cancel.clicked.connect(self.reject)
        self.ok = QPushButton("保存")
        self.ok.setObjectName("primary")
        self.ok.setFixedWidth(104)
        self.ok.clicked.connect(self._ok_clicked)
        foot.addWidget(cancel)
        foot.addWidget(self.ok)
        v.addLayout(foot)

        self.name.textChanged.connect(self._sync_code)

    def _sync_code(self, text: str) -> None:
        parts = text.strip().split(".")
        if len(parts) >= 2 and all(x.isdigit() for x in parts[:3]):
            major = int(parts[0])
            minor = int(parts[1])
            patch = int(parts[2]) if len(parts) > 2 else 0
            self.code.setText(str(major * 1000 + minor * 10 + patch))

    def _ok_clicked(self) -> None:
        name = self.name.text().strip()
        try:
            code = int(self.code.text().strip() or 0)
        except ValueError:
            self.warn.setText("versionCode 必须是数字")
            return
        if not self.armed:
            self.armed = True
            self.ok.setText("再次点击确认")
            self.warn.setText(
                f"确认后：低版本手机将被立即断开并要求更新（目标 {name or '未命名'} / code={code}）"
            )
            QTimer.singleShot(4000, self._disarm)
            return
        self.cfg["min_phone_code"] = max(0, code)
        self.cfg["min_phone_name"] = name
        from app import config as cfg_mod

        cfg_mod.save(self.cfg)
        self.accept()

    def _disarm(self) -> None:
        self.armed = False
        if self.isVisible():
            self.ok.setText("保存")
            self.warn.setText("")

class HubWindow(QMainWindow):
    update_result = Signal(object)
    W, H = 1080, 740

    def __init__(self, hub, cfg: dict, ico_path: Path) -> None:
        super().__init__()
        self._last_status_req = 0.0
        self.hub = hub
        self.cfg = cfg
        self._silent_tip_shown = False
        self.ico_path = ico_path
        self._allow_close = False
        self._pairing = ""
        self._last_log_len = 0
        self._t0 = time.time()
        self._update_url = ""
        self.tray = None
        QTimer.singleShot(6_000, self._prefetch_update)   # 启动即后台预取版本号
        QTimer.singleShot(60_000, lambda: self._check_update(False))
        self._upd_timer = QTimer(self)
        self._upd_timer.setInterval(24 * 3600 * 1000)
        self._upd_timer.timeout.connect(lambda: self._check_update(False))
        self._upd_timer.start()

        self.setWindowTitle("米游姬")
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setMinimumSize(1000, 620)
        self._place_window()
        if ico_path and Path(ico_path).exists():
            self.setWindowIcon(QIcon(str(ico_path)))

        self.bg = Background(self)
        self.bg.setGeometry(0, 0, self.W, self.H)
        self.bg.lower()
        self.setStyleSheet(QSS)
        self._build()
        self._boot_mark("_build 返回")
        self.update_result.connect(self._on_update_result)
        self._update_busy = False
        QTimer.singleShot(20000, lambda: self._check_update(False))
        self._switch(0)
        self._boot_mark("_switch(0) 返回")

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._safe_refresh)
        self.timer.start(1000)
        self._boot_mark("首帧 _safe_refresh 开始")
        self._safe_refresh()
        self._boot_mark("首帧 _safe_refresh 结束")
        self._perf_timer = QTimer(self)
        self._perf_timer.timeout.connect(self._update_perf)
        self._perf_timer.start(2000)
        QTimer.singleShot(400, self._update_perf)
        QTimer.singleShot(0, self._place_qr)

    def _mark_boot_done(self) -> None:
        self._boot_done = True

    def _safe_refresh(self) -> None:
        """刷新出错不拖垮进程：记一条日志，界面保持上一帧。"""
        try:
            self._refresh()
        except Exception as exc:  # noqa: BLE001
            key = f"{type(exc).__name__}:{exc}"
            if key != getattr(self, "_last_err", ""):
                self._last_err = key
                try:
                    self.hub.log(f"界面刷新异常：{key}", "warn")
                except Exception:  # noqa: BLE001
                    pass

    # ---------- 骨架 ----------
    def _build(self) -> None:
        shell = QFrame()
        shell.setObjectName("shell")
        self.setCentralWidget(shell)
        outer = QVBoxLayout(shell)
        outer.setContentsMargins(1, 1, 1, 1)
        outer.setSpacing(0)

        self.titlebar = TitleBar(self)
        self.titlebar.set_icon(self.ico_path)
        outer.addWidget(self.titlebar)

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)

        nav = QFrame()
        nav.setObjectName("nav")
        nav.setFixedWidth(200)
        nv = QVBoxLayout(nav)
        nv.setContentsMargins(14, 12, 14, 16)
        nv.setSpacing(4)

        cap = QLabel("原神 · GENSHIN")
        cap.setObjectName("navtitle")
        nv.addWidget(cap)
        self._nav_buttons: list[NavButton] = []
        self._nav_pages: list[int] = []
        for page_idx, label in ((0, "原神控制台"), (3, "星铁控制台"), (1, "账号绑定"), (2, "设置")):
            b = NavButton(label)
            b.clicked.connect(lambda _=False, idx=page_idx: self._switch(idx))  # noqa: B023
            nv.addWidget(b)
            self._nav_buttons.append(b)
            self._nav_pages.append(page_idx)

        more = QLabel("其他游戏")
        more.setObjectName("navtitle")
        nv.addSpacing(12)
        nv.addWidget(more)
        b = NavButton("绝区零 · 规划中")
        b.setEnabled(False)
        nv.addWidget(b)

        nv.addStretch(1)
        foot = QLabel("米游姬\n局域网数据路由器")
        foot.setObjectName("navtitle")
        nv.addWidget(foot)
        body.addWidget(nav)

        right = QWidget()
        rl = QVBoxLayout(right)
        rl.setContentsMargins(22, 12, 22, 0)
        rl.setSpacing(0)

        head = QHBoxLayout()
        head.setSpacing(8)
        titles = QVBoxLayout()
        titles.setSpacing(1)
        self.page_title = QLabel("原神控制台")
        self.page_title.setObjectName("pagetitle")
        self.page_sub = QLabel("树脂 · 委托 · 探索 · BetterGI 事件")
        self.page_sub.setObjectName("pagesub")
        titles.addWidget(self.page_title)
        titles.addWidget(self.page_sub)
        head.addLayout(titles)
        head.addStretch(1)
        rl.addLayout(head)
        rl.addSpacing(8)

        self.stack = QStackedWidget()
        # 懒加载：启动只建概览页，其余页面首次切换时再建（冷启动少 7s 左右）
        self._page_builders = {
            1: self._page_account,
            2: self._page_settings,
            3: self._page_starrail,
        }
        self._page_placeholders: dict[int, QWidget] = {}
        self._boot_mark("构建:概览 开始")
        self.stack.addWidget(self._page_overview())
        self._boot_mark("构建:概览 结束")
        for _i in (1, 2, 3):
            ph = QWidget()
            self._page_placeholders[_i] = ph
            self.stack.addWidget(ph)
        self._boot_mark("占位页完成")
        rl.addWidget(self.stack, 1)


        body.addWidget(right, 1)
        outer.addLayout(body, 1)

    # ---------- 概览 ----------
    def _scroll(self, w: QWidget, bar: bool = True) -> QScrollArea:
        sc = QScrollArea()
        sc.setWidgetResizable(True)
        sc.setFrameShape(QFrame.NoFrame)
        sc.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        sc.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded if bar else Qt.ScrollBarAlwaysOff)
        sc.setWidget(w)
        return sc

    def _boot_mark(self, tag: str) -> None:
        """启动/构建阶段打点：卡死时日志最后一行就是卡住的位置。"""
        try:
            now = time.perf_counter()
            t0 = getattr(self, "_boot_t0", None)
            if t0 is None:
                t0 = now
                self._boot_t0 = now
            self.hub.log(f"boot: {tag} (+{(now - t0) * 1000:.0f}ms)")
        except Exception:  # noqa: BLE001
            pass

    def _page_overview(self) -> QWidget:
        page = QWidget()
        pv = QVBoxLayout(page)
        pv.setContentsMargins(0, 0, 0, 0)
        pv.setSpacing(12)

        # Banner
        pv.addWidget(Banner())

        # Bento：设备 + 原神数据
        bento = QHBoxLayout()
        bento.setSpacing(12)

        self.dev = dev = QFrame()
        dev.setObjectName("card")
        dev.setFixedHeight(236)
        dv = QVBoxLayout(dev)
        dv.setContentsMargins(14, 10, 14, 10)
        dv.setSpacing(8)
        self._vals = {}
        top = QHBoxLayout()
        lab = QLabel("设备连接")
        lab.setObjectName("cardhead")
        top.addWidget(lab)
        self._vals["phone_state"] = pill("等待连接", AMBER)
        top.addWidget(self._vals["phone_state"], 0)
        top.addStretch(1)
        self.mini_refresh = LineIconButton("refresh", "#dbe7f5", ACCENT, "刷新配对码（轮换令牌）")
        self.mini_refresh.setFixedSize(26, 26)
        self.mini_refresh.clicked.connect(self._rotate_token)
        top.addWidget(self.mini_refresh, 0)
        self.btn_disconnect = QPushButton("断开")
        self.btn_disconnect.setCursor(Qt.PointingHandCursor)
        self.btn_disconnect.setFixedHeight(22)
        self.btn_disconnect.setMinimumWidth(54)
        self.btn_disconnect.setFont(QFont(self.font().family(), 9))
        self.btn_disconnect.setToolTip("断开当前手机连接")
        self.btn_disconnect.setObjectName("dangerghost")
        self.btn_disconnect.clicked.connect(self._disconnect_phone)
        self.btn_disconnect.hide()
        top.addWidget(self.btn_disconnect, 0)
        dv.addLayout(top)

        self.qr_base = QFrame()
        self.qr_base.setObjectName("qrbase")
        qp = QVBoxLayout(self.qr_base)
        qp.setContentsMargins(2, 2, 2, 2)
        self.qr_box = QFrame()
        self.qr_box.setObjectName("qrwhite")
        self.qr_box.setStyleSheet(
            "QFrame#qrwhite { background: #ffffff; border: 2px solid rgba(93,184,255,0.55);"
            " border-radius: 16px; }"
        )
        glow = QGraphicsDropShadowEffect(self.qr_box)
        glow.setBlurRadius(28)
        glow.setOffset(0, 0)
        glow.setColor(QColor(93, 184, 255, 120))
        self.qr_box.setGraphicsEffect(glow)
        qb = QVBoxLayout(self.qr_box)
        qb.setContentsMargins(3, 3, 3, 3)
        self.mini_qr = QLabel("等待 WebSocket…")
        self.mini_qr.setAlignment(Qt.AlignCenter)
        self.mini_qr.setMinimumSize(128, 128)
        self.mini_qr.setStyleSheet("background: transparent; color: #6b7280; border: none; font-size: 10px;")
        qb.addWidget(self.mini_qr)
        qp.addWidget(self.qr_box, 0, Qt.AlignCenter)
        self.qr_base.setToolTip("手机 App → 设置 → 中枢与网络；也可手动填写 IP:端口:令牌")
        self.qr_frame = QRBracket()
        qfl = QVBoxLayout(self.qr_frame)
        qfl.setContentsMargins(2, 2, 2, 2)
        qfl.addWidget(self.qr_base, 0, Qt.AlignCenter)
        dv.addWidget(self.qr_frame, 0, Qt.AlignCenter)
        self.dev.installEventFilter(self)


        self.phone_info = QWidget()
        pi = QVBoxLayout(self.phone_info)
        pi.setContentsMargins(0, 0, 0, 0)
        pi.setSpacing(4)
        pi.addStretch(1)
        pi.addWidget(PhoneIcon(), 0, Qt.AlignHCenter)
        self._vals["phone_dev"] = QLabel("—")
        self._vals["phone_dev"].setStyleSheet(f"color: {TEXT}; font-size: 20px; font-weight: 700;")
        pi.addWidget(self._vals["phone_dev"])
        self._vals["phone_meta"] = QLabel("电量 — · 网络 — · BGI —")
        self._vals["phone_meta"].setObjectName("key")
        pi.addWidget(self._vals["phone_meta"])
        self._vals["phone_rtt"] = QLabel("最近上报 —")
        self._vals["phone_rtt"].setObjectName("key")
        pi.addWidget(self._vals["phone_rtt"], 0, Qt.AlignHCenter)
        pi.addStretch(1)
        self._vals["phone_dev"].setAlignment(Qt.AlignHCenter)
        self._vals["phone_meta"].setAlignment(Qt.AlignHCenter)
        dv.addWidget(self.phone_info, 1)
        self.phone_info.hide()
        bento.addWidget(dev, 1)

        gen = QFrame()
        gen.setObjectName("card")
        gv = QVBoxLayout(gen)
        gv.setContentsMargins(20, 12, 20, 14)
        gv.setSpacing(8)
        h2 = QHBoxLayout()
        lab2 = QLabel("米游姬实时数据")
        lab2.setObjectName("cardhead")
        h2.addWidget(lab2)
        h2.addStretch(1)
        self._vals["resin_state"] = pill("未绑定", MUTED)
        h2.addWidget(self._vals["resin_state"], 0)
        gv.addLayout(h2)
        gv.addStretch(1)

        row = QHBoxLayout()
        row.setSpacing(14)
        self.ring = Ring()
        row.addWidget(self.ring, 0, Qt.AlignVCenter)
        col = QVBoxLayout()
        col.setSpacing(2)
        line = QHBoxLayout()
        line.setSpacing(6)
        self._vals["resin"] = QLabel("—")
        self._vals["resin"].setObjectName("big")
        self._vals["resin_max"] = QLabel("/ 200")
        self._vals["resin_max"].setStyleSheet(f"color: {SUB}; font-size: 13px;")
        line.addWidget(self._vals["resin"], 0, Qt.AlignBottom)
        line.addWidget(self._vals["resin_max"], 0, Qt.AlignBottom)
        line.addStretch(1)
        col.addLayout(line)
        self._vals["tasks"] = QLabel("委托 —")
        self._vals["tasks"].setObjectName("key")
        col.addWidget(self._vals["tasks"])
        self._vals["expedition"] = QLabel("探索 —")
        self._vals["expedition"].setObjectName("key")
        col.addWidget(self._vals["expedition"])
        row.addLayout(col, 1)
        gv.addLayout(row)

        self._vals["resin_time"] = QLabel("--")
        self._vals["resin_time"].setStyleSheet(f"color: {MUTED}; font-size: 11px;")
        gv.addWidget(self._vals["resin_time"])
        gv.addStretch(1)
        gen.setFixedHeight(236)
        bento.addWidget(gen, 1)
        pv.addLayout(bento)

        # 第二排：左 Webhook（宽） + 右 性能（窄）
        row2 = QHBoxLayout()
        row2.setSpacing(10)

        wh = QFrame()
        wh.setObjectName("card")
        wl = QVBoxLayout(wh)
        wl.setContentsMargins(18, 12, 18, 12)
        wl.setSpacing(6)
        top = QHBoxLayout()
        top.setSpacing(8)
        t = QLabel("WEBHOOK 接收")
        t.setObjectName("cardhead")
        self._vals["wh_state"] = pill("等待启动", MUTED)
        self._vals["wh_addr"] = QLabel("—")
        self._vals["wh_addr"].setObjectName("pair")
        top.addWidget(t)
        top.addWidget(self._vals["wh_state"])
        top.addStretch(1)
        top.addWidget(self._vals["wh_addr"])
        wl.addLayout(top)

        bottom = QHBoxLayout()
        bottom.setSpacing(14)
        self._vals["wh_recv"] = QLabel("收包 0")
        self._vals["wh_dup"] = QLabel("去重 0")
        self._vals["wh_q"] = QLabel("队列 0")
        for k in ("wh_recv", "wh_dup", "wh_q"):
            self._vals[k].setObjectName("key")
            bottom.addWidget(self._vals[k])
        bottom.addStretch(1)
        b1 = QPushButton("发送测试")
        b1.setObjectName("ghost")
        b1.clicked.connect(self._send_test)
        b2 = QPushButton("清空队列")
        b2.setObjectName("ghost")
        b2.clicked.connect(self._clear_queue)
        self.btn_fix = QPushButton("一键修复端口")
        self.btn_fix.setObjectName("primary")
        self.btn_fix.clicked.connect(self._fix_port)
        self.btn_fix.hide()
        bottom.addWidget(b1)
        bottom.addWidget(b2)
        bottom.addWidget(self.btn_fix)
        wl.addLayout(bottom)
        row2.addWidget(wh, 2)

        perf = QFrame()
        perf.setObjectName("card")
        perf.setMinimumWidth(320)
        pl = QVBoxLayout(perf)
        pl.setContentsMargins(16, 12, 16, 12)
        pl.setSpacing(8)
        pt = QLabel("性能与系统")
        pt.setObjectName("cardhead")
        pl.addWidget(pt)
        grid = QGridLayout()
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(6)
        self.perf_cpu = QLabel("CPU —")
        self.perf_mem = QLabel("内存 —")
        self.perf_up = QLabel("运行 —")
        self.perf_ev = QLabel("事件 0")
        for i, w in enumerate((self.perf_cpu, self.perf_mem, self.perf_up, self.perf_ev)):
            w.setObjectName("key")
            w.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            w.setMinimumWidth(120)
            grid.addWidget(w, i // 2, i % 2)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        grid.setColumnMinimumWidth(0, 120)
        grid.setColumnMinimumWidth(1, 120)
        self.perf_tick = QLabel("更新 --:--:--")
        self.perf_tick.setStyleSheet("color:#5E6B7D;font-size:9px;")
        pl.addWidget(self.perf_tick)
        pl.addLayout(grid)
        pl.addStretch(1)
        row2.addWidget(perf, 1)
        pv.addLayout(row2)

        # 日志
        log_card = QFrame()
        log_card.setObjectName("card")
        lv = QVBoxLayout(log_card)
        lv.setContentsMargins(16, 12, 14, 12)
        lv.setSpacing(6)
        lh = QHBoxLayout()
        lh.setSpacing(8)
        lt = QLabel("最近动态")
        lt.setObjectName("cardhead")
        lh.addWidget(lt)
        lh.addStretch(1)
        self.log_search = QLineEdit()
        self.log_search.setPlaceholderText("搜索日志关键字…")
        self.log_search.setFixedWidth(220)
        self.log_search.setClearButtonEnabled(True)
        self.log_search.setFixedHeight(26)
        self.log_search.textChanged.connect(lambda t: self.log.set_search(t))
        lh.addWidget(self.log_search)

        self.btn_pause = LineIconButton("pause", "#dbe7f5", "#5db8ff", "暂停自动滚动")
        self.btn_pause.setCheckable(True)
        self.btn_pause.toggled.connect(self._toggle_log_pause)
        lh.addWidget(self.btn_pause)

        self.btn_clear_log = LineIconButton("trash", "#dbe7f5", "#ffb6c1", "清空日志（连同中枢历史）")
        self.btn_clear_log.clicked.connect(self._clear_log)
        lh.addWidget(self.btn_clear_log)

        self.log_filter = FilterCombo()
        self.log_filter.addItems(LogView.LEVELS)
        self.log_filter.setFixedWidth(78)
        self.log_filter.setFixedHeight(26)
        self.log_filter.currentTextChanged.connect(lambda t: self.log.set_filter(t))
        lh.addWidget(self.log_filter)
        self.log_card = log_card
        lv.addLayout(lh)
        self.log = LogView()
        self.log.setMinimumHeight(72)
        lv.addWidget(self.log, 1)
        log_card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        pv.addWidget(log_card, 1)
        pv.addSpacing(10)
        self.foot_dot = QLabel("")
        self.foot_dot.setFixedSize(8, 8)
        self.foot_dot.setStyleSheet(
            "background: #38f0c8; border-radius: 4px;"
        )
        frow = QHBoxLayout()
        frow.setContentsMargins(2, 0, 6, 0)
        frow.setSpacing(6)
        frow.setAlignment(Qt.AlignVCenter)
        frow.addWidget(self.foot_dot, 0, Qt.AlignVCenter)
        self.foot_text = QLabel("正在启动…")
        self.foot_text.setStyleSheet("color: #8a94a3; font-size: 11px;")
        frow.addWidget(self.foot_text, 1)
        self.foot_stat = QLabel("")
        self.foot_stat.setStyleSheet("color: #6b7280; font-size: 11px;")
        frow.addWidget(self.foot_stat, 0, Qt.AlignVCenter)
        pv.addLayout(frow)
        return page

    # ---------- 配对 ----------
    def _page_pairing(self) -> QWidget:
        page = QWidget()
        pv = QVBoxLayout(page)
        pv.setContentsMargins(0, 0, 0, 0)
        pv.setSpacing(12)
        card = QFrame()
        card.setObjectName("card")
        cv = QVBoxLayout(card)
        cv.setContentsMargins(20, 18, 20, 14)
        cv.setSpacing(10)

        hint = QLabel("请使用手机 App 扫码配对")
        hint.setAlignment(Qt.AlignCenter)
        hint.setStyleSheet(f"color: {TEXT}; font-size: 16px; font-weight: 600;")
        cv.addWidget(hint)

        wrap = QFrame()
        wrap.setStyleSheet(
            "QFrame { background: #ffffff; border: 1px solid rgba(244,114,182,0.55); border-radius: 14px; }"
        )
        _shadow(wrap, 30)
        wl = QVBoxLayout(wrap)
        wl.setContentsMargins(14, 14, 14, 14)
        self.qr = QLabel("等待 WebSocket 就绪…")
        self.qr.setAlignment(Qt.AlignCenter)
        self.qr.setMinimumSize(300, 300)
        self.qr.setStyleSheet("background: transparent; color: #6b7280; border: none;")
        wl.addWidget(self.qr)
        cv.addWidget(wrap, 0, Qt.AlignHCenter)

        self.pair_label = QLabel("")
        self.pair_label.setObjectName("pair")
        self.pair_label.setAlignment(Qt.AlignCenter)
        self.pair_label.setWordWrap(True)
        self.pair_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        cv.addWidget(self.pair_label)

        row = QHBoxLayout()
        row.addStretch(1)
        b = QPushButton("刷新配对码")
        b.clicked.connect(self._rotate_token)
        row.addWidget(b)
        row.addStretch(1)
        cv.addLayout(row)

        foot = QHBoxLayout()
        foot.addStretch(1)
        copy = QPushButton("复制配对信息（备用）")
        copy.setObjectName("link")
        copy.clicked.connect(self._copy_pairing)
        foot.addWidget(copy)
        foot.addStretch(1)
        cv.addLayout(foot)

        tip = QLabel("UDP 广播失败时：手机端 → 设置 → 中枢与网络 → 手动填「IP:端口」与令牌")
        tip.setAlignment(Qt.AlignCenter)
        tip.setStyleSheet(f"color: {MUTED}; font-size: 11px;")
        cv.addWidget(tip)
        pv.addWidget(card)
        pv.addStretch(1)
        return page

    # ---------- 账号 ----------

    def _cookie_help(self) -> None:
        dlg = CookieHelpDialog(self)
        dlg.move(self.geometry().center() - dlg.rect().center())
        dlg.show()

    def _page_account(self) -> QWidget:
        page = QWidget()
        pv = QVBoxLayout(page)
        pv.setContentsMargins(0, 0, 0, 0)
        pv.setSpacing(0)
        card = QFrame()
        card.setObjectName("card")
        cv = QVBoxLayout(card)
        cv.setContentsMargins(22, 18, 22, 16)
        cv.setSpacing(9)

        lab = QLabel("整串 Cookie")
        lab.setObjectName("key")
        cv.addWidget(lab)
        self.raw_in = QTextEdit()
        self.raw_in.setFixedHeight(118)
        self.raw_in.setPlaceholderText(
            "请在此粘贴完整的 Cookie 字符串\n"
            "例如：ltuid_v2=...; ltoken_v2=...; cookie_token_v2=...; ltmid_v2=..."
        )
        self.raw_in.setStyleSheet(
            f"QTextEdit {{ background: rgba(10,14,22,0.55); border: 1px solid rgba(255,255,255,0.10);"
            f" border-radius: 10px; color: {TEXT}; padding: 10px 12px; font-size: 12px; }}"
            f"QTextEdit:focus {{ border: 1px solid rgba(93,184,255,0.65); }}"
        )
        self._boot_mark("账号:raw_in 建好")
        saved_raw = str(self.cfg.get("miyoushe_raw_cookie") or "")
        if saved_raw:
            self.raw_in.setPlainText(saved_raw)
        else:
            parsed_old, extra_old = parse_cookie(str(self.cfg.get("miyoushe_cookie") or ""))
            self._cookie_extra = extra_old
            if parsed_old:
                seg = [f"{k}={v}" for k, v in parsed_old.items()]
                if extra_old:
                    seg.append(extra_old)
                self.raw_in.setPlainText("; ".join(seg))
        self.raw_in.textChanged.connect(self._auto_uid)
        cv.addWidget(self.raw_in)

        self._boot_mark("账号:cookie 文本完成")
        uid_row = QHBoxLayout()
        uid_row.setSpacing(8)
        uid_lab = QLabel("米游社 UID")
        uid_lab.setObjectName("key")
        uid_lab.setFixedWidth(78)
        self.acct_uid = QLineEdit(str(self.cfg.get("miyoushe_uid") or ""))
        self.acct_uid.setPlaceholderText("留空自动解析")
        self.acct_uid.setFixedWidth(210)
        self.acct_uid.textEdited.connect(lambda _t: self._uid_edited())
        self.uid_ok = QLabel("✓ 已识别")
        self.uid_ok.setStyleSheet(f"color: {GREEN}; font-size: 11px;")
        self.uid_ok.hide()
        uid_row.addWidget(uid_lab)
        uid_row.addWidget(self.acct_uid)
        uid_row.addWidget(self.uid_ok)
        uid_row.addStretch(1)
        cv.addLayout(uid_row)

        self._boot_mark("账号:UID 行完成")
        sr_row = QHBoxLayout()
        sr_row.setSpacing(8)
        sr_lab = QLabel("星铁 UID")
        sr_lab.setObjectName("key")
        sr_lab.setFixedWidth(78)
        self.sr_uid_in = QLineEdit(str(self.cfg.get("starrail_uid") or ""))
        self.sr_uid_in.setPlaceholderText("与原神同号可复用 Cookie；不打星铁可留空")
        self.sr_uid_in.setFixedWidth(210)
        sr_row.addWidget(sr_lab)
        sr_row.addWidget(self.sr_uid_in)
        sr_row.addStretch(1)
        cv.addLayout(sr_row)

        brow = QHBoxLayout()
        brow.setSpacing(10)
        self.btn_bind = QPushButton("保存并验证")
        self.btn_bind.setObjectName("primary")
        self.btn_bind.setMinimumWidth(132)
        self.btn_bind.setMinimumHeight(34)
        self.btn_bind.clicked.connect(self._save_account)
        self.btn_scan = QPushButton("扫码登录米游社")
        self.btn_scan.setObjectName("soft")
        self.btn_scan.setIcon(self._qr_motif_icon())
        self.btn_scan.setMinimumHeight(34)
        self.btn_scan.setCursor(Qt.PointingHandCursor)
        self.btn_scan.clicked.connect(self._open_miyoushe_scan)
        self.acct_status = QLabel("")
        self.acct_status.setObjectName("key")
        # 长提示换行显示，避免把卡片撑出窗口（QLabel 默认按整行文本要宽度）
        self.acct_status.setWordWrap(True)
        self.acct_status.setMinimumWidth(0)
        self.acct_status.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        brow.addWidget(self.btn_bind)
        brow.addWidget(self.btn_scan)
        brow.addWidget(self.acct_status, 1)
        cv.addLayout(brow)

        line = QFrame()
        line.setFixedHeight(1)
        line.setStyleSheet("background: rgba(255,255,255,0.08); border: none;")
        cv.addSpacing(2)
        cv.addWidget(line)
        cv.addSpacing(2)

        links = QHBoxLayout()
        links.setSpacing(14)
        open_web = QPushButton("打开米游社网页")
        open_web.setObjectName("link")
        open_web.setCursor(Qt.PointingHandCursor)
        open_web.setMinimumHeight(22)
        open_web.clicked.connect(lambda: QDesktopServices.openUrl(QUrl("https://www.miyoushe.com/")))
        how = QPushButton("整串 Cookie 怎么取？")
        how.setObjectName("link")
        how.setCursor(Qt.PointingHandCursor)
        how.setMinimumHeight(22)
        how.clicked.connect(self._cookie_help)
        links.addWidget(open_web)
        links.addWidget(how)
        links.addStretch(1)
        cv.addLayout(links)

        note = QLabel("Cookie 与 UID 仅存本机：Windows DPAPI 加密落盘，绝不上传任何服务器；不写日志，config.json 中只有密文。")
        note.setStyleSheet(f"color: {MUTED}; font-size: 10px;")
        note.setWordWrap(True)
        cv.addWidget(note)

        pv.addWidget(card)
        pv.addStretch(1)
        self._auto_uid()

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setWidget(page)
        return scroll

    def _auto_uid(self) -> None:
        """从整串 Cookie 里抓 ltuid / ltuid_v2，自动填 UID 并亮绿标。"""
        if not hasattr(self, "raw_in"):
            return
        import re as _re

        text = self.raw_in.toPlainText()
        m = _re.search(r"ltuid(?:_v2)?\s*=\s*(\d{4,12})", text)
        if m and not getattr(self, "_uid_manual", False):
            self.acct_uid.setText(m.group(1))
            self.acct_uid.setStyleSheet(f"color: {GREEN};")
            self.uid_ok.show()
        elif not text.strip():
            self.uid_ok.hide()

    def _uid_edited(self) -> None:
        self._uid_manual = True
        self.acct_uid.setStyleSheet("")
        self.uid_ok.hide()

    # ---------- 设置 ----------
    def quit_app(self) -> None:
        """彻底退出（不驻留托盘）。设置页与托盘共用。"""
        cb = getattr(self, "on_quit_cb", None)
        if callable(cb):
            cb()
        else:
            self.allow_close()
            QApplication.quit()

    def _page_starrail(self) -> QWidget:
        page = QWidget()
        page.setProperty("theme", "starrail")
        page.setStyleSheet(
            "QPushButton#primary { background:#1E3A5F; border:1px solid rgba(90,170,240,0.55);"
            " color:#EAF3FF; border-radius:7px; padding:6px 14px; }"
            "QPushButton#primary:hover { background:#274B73; }"
        )
        v = QVBoxLayout(page)
        v.setContentsMargins(0, 0, 6, 8)
        v.setSpacing(10)

        banner = Banner(None, "starrail_banner.jpg", "接下来想如何度过美妙的双人时间呢？",
                        "当前设备连接正常 · 等待星铁数据同步", fit="full")
        self.sr_banner = banner
        v.addWidget(banner)

        # 左大卡：开拓力环形
        big = QFrame()
        big.setObjectName("card")
        big.setMaximumHeight(300)
        bl = QVBoxLayout(big)
        bl.setContentsMargins(16, 12, 16, 12)
        bl.setSpacing(8)

        head = QHBoxLayout()
        h = QLabel("开拓力")
        h.setObjectName("cardhead")
        head.addWidget(h, 0)
        head.addStretch(1)
        self.sr_refresh = QPushButton("刷新")
        self.sr_refresh.setObjectName("primary")
        self.sr_refresh.setMinimumHeight(26)
        self.sr_refresh.clicked.connect(self._refresh_starrail)
        head.addWidget(self.sr_refresh, 0)
        bl.addLayout(head)

        mid = QHBoxLayout()
        mid.setSpacing(16)
        self.sr_ring = Ring()
        self.sr_ring.color1 = "#E8C87A"
        self.sr_ring.color2 = "#F0A6C8"
        self.sr_ring.setFixedSize(168, 168)
        ring_wrap = QWidget()
        ring_wrap.setFixedSize(168, 168)
        rg = QGridLayout(ring_wrap)
        rg.setContentsMargins(0, 0, 0, 0)
        rg.addWidget(self.sr_ring, 0, 0, Qt.AlignCenter)
        self.sr_big = QLabel("—")
        self.sr_big.setAlignment(Qt.AlignCenter)
        self.sr_big.setStyleSheet("color:#F4E3C0;font-size:30px;font-weight:800;")
        self.sr_max = QLabel("/ 240")
        self.sr_max.setAlignment(Qt.AlignCenter)
        self.sr_max.setStyleSheet("color:#8A94A6;font-size:10px;")
        self.sr_recover = QLabel("未绑定星铁 UID")
        self.sr_recover.setAlignment(Qt.AlignCenter)
        self.sr_recover.setStyleSheet("color:#7D8797;font-size:10px;")
        overlay = QWidget(ring_wrap)
        overlay.setGeometry(0, 0, 132, 132)
        overlay.setStyleSheet("background: transparent;")
        ov = QVBoxLayout(overlay)
        ov.setContentsMargins(0, 0, 0, 0)
        ov.setSpacing(0)
        ov.addStretch(1)
        ov.addSpacing(4)
        ov.addWidget(self.sr_big, 0, Qt.AlignHCenter)
        ov.addWidget(self.sr_max, 0, Qt.AlignHCenter)
        ov.addStretch(1)
        ring_col = QVBoxLayout()
        ring_col.setSpacing(2)
        ring_col.addWidget(ring_wrap, 0, Qt.AlignHCenter)
        self.sr_recover.setAlignment(Qt.AlignHCenter)
        self.sr_recover.hide()
        mid.addLayout(ring_col, 0)

        side = QVBoxLayout()
        side.setSpacing(4)
        side.addStretch(1)
        self.sr_hint = QLabel("绑定星铁 UID 后\n自动同步全部数据")
        self.sr_hint.setWordWrap(True)
        self.sr_hint.setStyleSheet("color:#7D8797;font-size:10px;")
        side.addWidget(self.sr_hint)
        side.addStretch(1)
        mid.addLayout(side, 1)
        bl.addLayout(mid, 1)

        brow = QHBoxLayout()
        brows = QLabel("数据来自米游社便笺（星铁 UID）")
        brows.setStyleSheet("color:#6F7A89;font-size:9px;")
        brow.addWidget(brows, 0)
        brow.addStretch(1)
        bl.addLayout(brow)

        # 右两小卡
        def small(title: str, key: str):
            self._boot_mark(f"星铁:small({title}) 开始")
            art = {"daily": "icon_pam.png", "su": "icon_su.png"}.get(key)
            card = ArtCard(art, 214) if art else QFrame()
            if not art:
                card.setObjectName("card")
            card.setMaximumHeight(300)
            cl = QVBoxLayout(card)
            cl.setContentsMargins(14, 12, 14, 12)
            cl.setSpacing(4)
            h = QLabel(title)
            h.setObjectName("cardhead")
            cl.addWidget(h)
            cl.addStretch(1)
            val = QLabel("未绑定账号")
            val.setStyleSheet("color:#9AA4B2;font-size:14px;font-weight:600;")
            cl.addWidget(val)
            sub = QLabel("—")
            sub.setStyleSheet("color:#6F7A89;font-size:10px;")
            sub.setWordWrap(True)
            cl.addWidget(sub)
            cl.addStretch(1)
            note = QLabel("实训奖励：未领取" if key == "daily" else "积分每周一 04:00 刷新")
            note.setStyleSheet("color:#5F6978;font-size:9px;")
            cl.addWidget(note)
            go = QPushButton("去绑定")
            go.setObjectName("primary")
            go.setMinimumHeight(26)
            go.clicked.connect(lambda: self._switch(1))
            row = QHBoxLayout()
            row.addWidget(go, 0)
            row.addStretch(1)
            cl.addLayout(row)
            self._boot_mark(f"星铁:small({title}) 结束")
            return card, val, sub, go

        self._boot_mark("星铁:卡片区 开始")
        c1, self.sr_daily_val, self.sr_daily_sub, self.sr_daily_go = small("每日实训", "daily")
        self._boot_mark("星铁:每日实训卡 完成")
        c2, self.sr_su_val, self.sr_su_sub, self.sr_su_go = small("模拟宇宙", "su")
        self._boot_mark("星铁:模拟宇宙卡 完成")

        row = QHBoxLayout()
        row.setSpacing(12)
        row.addWidget(big, 3)
        row.addWidget(c1, 2)
        row.addWidget(c2, 2)
        v.addLayout(row, 3)

        tip = QFrame()
        tip.setObjectName("card")
        tip.setMaximumHeight(140)
        tl = QHBoxLayout(tip)
        tl.setContentsMargins(14, 12, 14, 12)
        tl.setSpacing(14)

        left = QVBoxLayout()
        left.setSpacing(6)
        _m7 = m7_exe()
        dl = QPushButton("启动三月七小助手" if _m7 else "前往下载三月七小助手")
        dl.setObjectName("primary")
        dl.setMinimumHeight(34)
        if _m7:
            dl.clicked.connect(lambda: _launch_m7(_m7))
        else:
            dl.clicked.connect(lambda: QDesktopServices.openUrl(QUrl("https://github.com/moesnow/March7thAssistant/releases/latest")))
        left.addWidget(dl, 0, Qt.AlignTop)
        left.addStretch(1)
        self.sr_state_addr = QLabel("")
        self.sr_state_addr.setStyleSheet("color:#5F6978;font-size:9px;")
        left.addWidget(self.sr_state_addr)
        tl.addLayout(left, 0)

        right = QVBoxLayout()
        right.setSpacing(4)
        self.sr_state_title = QLabel("!  未检测到星铁自动化插件")
        self.sr_state_title.setStyleSheet("color:#E8C87A;font-size:12px;font-weight:700;")
        right.addWidget(self.sr_state_title)
        self.sr_state_body = QLabel(
            "星铁没有 BetterGI；推荐用三月七小助手（March7thAssistant）完成日常，"
            "再把它的 WebHook 指向上面的地址，中枢即可收到推送并在手机上播报。"
        )
        self.sr_state_body.setWordWrap(True)
        self.sr_state_body.setStyleSheet("color:#8A94A6;font-size:10px;")
        right.addWidget(self.sr_state_body)
        addr = QLabel("http://127.0.0.1:8088/automation/starrail")
        addr.setTextInteractionFlags(Qt.TextSelectableByMouse)
        addr.setStyleSheet(
            "background:#0B1220;border:1px solid rgba(255,255,255,0.10);border-radius:6px;"
            "padding:4px 8px;color:#8ED2FF;font-family:Consolas,monospace;font-size:10px;"
        )
        addr_row = QHBoxLayout()
        addr_row.setSpacing(6)
        addr_row.addWidget(addr, 1)
        cp = QPushButton("复制")
        cp.setObjectName("ghost")
        cp.setMinimumHeight(24)
        cp.setFixedWidth(48)
        cp.clicked.connect(lambda: (
            QApplication.clipboard().setText("http://127.0.0.1:8088/automation/starrail"),
            self.hub.log("已复制 WebHook 地址", "info"),
        ))
        addr_row.addWidget(cp, 0)
        right.addLayout(addr_row)
        right.addStretch(1)
        tl.addLayout(right, 1)

        row2 = QHBoxLayout()
        row2.addWidget(tip, 1)
        v.addLayout(row2, 2)
        v.addStretch(1)
        self._boot_mark("星铁:滚动容器 开始")
        out = self._scroll(page, bar=False)
        self._boot_mark("星铁:滚动容器 完成")
        return out


    def _render_starrail(self) -> None:
        st = (self.hub.stats or {}).get("starrail") or {}
        auto = ((self.hub.stats or {}).get("automation") or {}).get("starrail") or {}
        bound = bool(st.get("uid"))
        if st.get("error"):
            self.sr_big.setText("—")
            self.sr_recover.setText(str(st.get("error"))[:18])
        elif not bound:
            self.sr_big.setText("未绑定")
            self.sr_big.setStyleSheet("color:#7D8797;font-size:14px;font-weight:600;")
            self.sr_max.setText("")
            self.sr_recover.setText("填星铁 UID 后自动同步")
        else:
            power = int(st.get("power") or 0)
            pmax = int(st.get("power_max") or 240)
            self.sr_big.setStyleSheet("color:#F4E3C0;font-size:30px;font-weight:800;")
            self.sr_big.setText(str(power))
            self.sr_max.setText(f"/ {pmax}")
            secs = int(st.get("recover_sec") or 0)
            if secs > 0:
                hh, mm = divmod(secs // 60, 60)
                self.sr_recover.setText(f"距离回满：{hh} 小时 {mm} 分" if hh else f"距离回满：{mm} 分")
            else:
                self.sr_recover.setText("未绑定星铁 UID")
            self.sr_ring.set_value(power, pmax)

        if bound:
            self.sr_daily_val.setText(f"{int(st.get('daily_done') or 0)} / {int(st.get('daily_total') or 500)}")
            self.sr_daily_sub.setText("已领取 / 今日上限")
            self.sr_su_val.setText(f"{int(st.get('su_score') or 0)} / {int(st.get('su_max') or 14000)}")
            self.sr_su_sub.setText(f"历战余响 {int(st.get('echoes_left') or 0)} 次 · 派遣 {int(st.get('dispatch_done') or 0)}/{int(st.get('dispatch_total') or 0)}")
            for b in (self.sr_daily_go, self.sr_su_go):
                b.setText("重新绑定")
        else:
            self.sr_daily_val.setText("未绑定账号")
            self.sr_su_val.setText("未绑定账号")
            self.sr_daily_sub.setText("绑定星铁 UID 后自动同步")
            self.sr_su_sub.setText("每周积分上限 14000")

        if auto:
            title = str(auto.get("title") or "已连接")
            if hasattr(self, "sr_state_title"):
                self.sr_state_title.setText("● 星铁自动化已连接 · " + title)
                self.sr_state_title.setStyleSheet("color:#7EE2A8;font-size:12px;font-weight:700;")
                self.sr_state_body.setText(str(auto.get("content") or "已收到三月七小助手推送"))
        elif hasattr(self, "sr_state_title"):
            self.sr_state_title.setText("!  未检测到星铁自动化插件")
            self.sr_state_title.setStyleSheet("color:#E8C87A;font-size:12px;font-weight:700;")

    def _refresh_starrail(self) -> None:
        self.hub.refresh_starrail()
        QTimer.singleShot(1200, self._render_starrail)
        self.hub.log("正在拉取星铁便笺（开拓力/实训/模拟宇宙）…", "info")

    def _page_settings(self) -> QWidget:
        page = QWidget()
        pv = QVBoxLayout(page)
        pv.setContentsMargins(0, 0, 6, 8)  # 右侧给滚动条留位，底部留呼吸
        pv.setSpacing(4)

        def section(title: str) -> QFrame:
            card = QFrame()
            card.setObjectName("card")
            card.setMaximumHeight(300)
            cl = QVBoxLayout(card)
            cl.setContentsMargins(16, 6, 16, 6)
            cl.setSpacing(0)
            if title:
                t = QLabel(title)
                t.setStyleSheet(f"color: {SUB}; font-size: 11px; letter-spacing: 1px;")
                cl.addWidget(t)
                cl.addSpacing(4)
            return card

        def add_row(card: QFrame, title: str, desc: str, widget: QWidget, *, last: bool = False) -> QLabel:
            h = QHBoxLayout()
            h.setContentsMargins(0, 2, 0, 2)
            h.setSpacing(10)
            col = QVBoxLayout()
            col.setSpacing(1)
            t = QLabel(title)
            t.setStyleSheet(f"color: {TEXT}; font-size: 12.5px;")
            col.addWidget(t)
            d = QLabel(desc)
            d.setStyleSheet(f"color: #7d8797; font-size: 9.5px;")
            d.setWordWrap(False)
            if not desc:
                d.hide()
            col.addWidget(d)
            h.addLayout(col, 1)
            h.addWidget(widget, 0, Qt.AlignVCenter)
            card.layout().addLayout(h)
            if not last:
                line = QFrame()
                line.setFixedHeight(1)
                line.setStyleSheet("background: rgba(255,255,255,0.06); border: none;")
                card.layout().addWidget(line)
            return d

        def link_btn(text: str, slot) -> QPushButton:
            b = QPushButton(text)
            b.setObjectName("link")
            b.setCursor(Qt.PointingHandCursor)
            b.setMinimumHeight(20)
            b.clicked.connect(slot)
            return b

        # ---------- 分组 1：系统与外观 ----------
        c1 = section("")
        qr_row = QHBoxLayout()
        qr_row.setContentsMargins(0, 0, 0, 4)
        qr_row.setSpacing(12)
        self.settings_qr = QLabel()
        self.settings_qr.setFixedSize(66, 66)
        self.settings_qr.setContentsMargins(9, 9, 9, 9)
        self.settings_qr.setAlignment(Qt.AlignCenter)
        self.settings_qr.setStyleSheet("background:#ffffff; border-radius:10px;")
        qr_row.addWidget(self.settings_qr, 0, Qt.AlignVCenter)
        qv = QVBoxLayout()
        qv.setSpacing(3)
        qt = QLabel("扫码配对（内联）")
        qt.setStyleSheet(f"color: {TEXT}; font-size: 13px; font-weight: 600;")
        qhint = QLabel("手机 App → 设置 → 中枢与网络 → 扫码；扫完自动写回并重连")
        qhint.setStyleSheet(f"color: #7d8797; font-size: 10px;")
        qhint.setWordWrap(True)
        qlinks = QHBoxLayout()
        qlinks.setSpacing(12)
        qlinks.addWidget(link_btn("复制配对信息", self._copy_pairing), 0)
        qlinks.addWidget(link_btn("刷新令牌", self._rotate_token), 0)
        qlinks.addStretch(1)
        qv.addWidget(qt)
        qv.addWidget(qhint)
        qv.addLayout(qlinks)
        qmeta = QHBoxLayout()
        qmeta.setSpacing(10)
        self.update_lab = QLabel(f"v{version.VERSION_NAME} ({version.VERSION_CODE}) · {version.BUILD_TIME}")
        self.update_lab.setStyleSheet(f"color: {MUTED}; font-size: 10px;")
        self.update_btn = link_btn("检查更新", lambda: self._check_update(True))
        qmeta.addWidget(self.update_lab, 0)
        qmeta.addWidget(self.update_btn, 0)
        qmeta.addStretch(1)
        qv.addLayout(qmeta)
        qr_row.addLayout(qv, 1)
        c1.layout().addLayout(qr_row)
        line0 = QFrame()
        line0.setFixedHeight(1)
        line0.setStyleSheet("background: rgba(255,255,255,0.06); border: none;")
        c1.layout().addWidget(line0)

        self.auto_box = Toggle(sysmod.autostart_enabled(), on_change=self._toggle_autostart)
        add_row(c1, "开机自启", "写入 HKCU Run，登录后静默拉起", self.auto_box)

        if sysmod.autostart_enabled() and not bool(self.cfg.get("silent_start", False)) and not self._silent_tip_shown:
            self._silent_tip_shown = True
            self.hub.log("开机自启已开启，但「静默启动」是关的：登录时会弹主窗", "warn")
        self.silent_box = Toggle(bool(self.cfg.get("silent_start", False)), on_change=self._toggle_silent)
        add_row(c1, "静默启动", "启动时不弹主窗，仅驻留托盘", self.silent_box)

        self.hotkey_box = Toggle(bool(self.cfg.get("hotkey_enabled", True)), on_change=self._toggle_hotkey)
        self.hotkey_edit = QPushButton(self.cfg.get("hotkey", "Ctrl+Alt+M"))
        self.hotkey_edit.setFixedWidth(132)
        self.hotkey_edit.setFixedHeight(28)
        self.hotkey_edit.setCursor(Qt.PointingHandCursor)
        self.hotkey_edit.setToolTip("点击选择组合键")
        self.hotkey_edit.setStyleSheet(
            "QPushButton { background: rgba(10,14,22,0.55); color: #dfe9f5; border: none;"
            " border-radius: 6px; font-family: Consolas, 'Microsoft YaHei'; }"
            "QPushButton:hover { background: rgba(93,184,255,0.14); }"
        )
        self.hotkey_edit.clicked.connect(self._edit_hotkey)
        hk_wrap = QWidget()
        hk_row = QHBoxLayout(hk_wrap)
        hk_row.setContentsMargins(0, 0, 0, 0)
        hk_row.setSpacing(8)
        hk_row.addWidget(self.hotkey_edit, 0, Qt.AlignVCenter)
        hk_row.addWidget(self.hotkey_box, 0, Qt.AlignVCenter)
        failed_spec = str(self.cfg.get("hotkey_failed") or "")
        if failed_spec:
            self.hotkey_edit.setText(f"{failed_spec} ✗")
            self.hotkey_edit.setStyleSheet(
                f"QPushButton {{ background: rgba(10,14,22,0.55); color: {RED}; border: 1px solid {RED};"
                " border-radius: 6px; font-family: Consolas, 'Microsoft YaHei'; }}"
            )
            self.hotkey_edit.setToolTip("上次注册失败（可能被其它程序占用）；点击换一个组合键")
        hk_sub = (
            f"上次注册失败（{failed_spec}）：点右侧换一个，或双击托盘图标唤出窗口"
            if failed_spec else "显示 / 隐藏主窗口"
        )
        add_row(c1, "全局热键", hk_sub, hk_wrap, last=True)
        pv.addWidget(c1)

        # ---------- 分组 2：数据与网络 ----------
        c2 = section("数据与网络")

        fw = QPushButton("放行")
        fw.setObjectName("ghost")
        fw.clicked.connect(lambda: sysmod.allow_firewall(int(self.cfg.get("webhook_port", 8088))))
        add_row(c2, "Windows 防火墙放行", "TCP 8088 / UDP 18000", fw)

        op = QPushButton("打开")
        op.setObjectName("ghost")
        op.clicked.connect(lambda: sysmod.open_path(self.cfg.get("_path", "")))
        add_row(c2, "配置文件 config.json", "", op)

        logdir = QPushButton("打开")
        logdir.setObjectName("ghost")
        logdir.clicked.connect(lambda: sysmod.open_path(str(sysmod.log_dir())))
        add_row(c2, "日志目录", "hub-YYYYMMDD.log / boot-hang / fault 都在这里", logdir)

        self.udp_token_box = Toggle(
            bool(self.cfg.get("udp_include_token", True)), on_change=self._toggle_udp_token
        )
        add_row(
            c2,
            "广播携带配对令牌",
            "关闭后 UDP 只广播 中枢地址:端口，手机需扫码或手输令牌才能连接",
            self.udp_token_box,
        )

        self.btn_pull = QPushButton("立即拉取")
        self.btn_pull.setObjectName("ghost")
        self.btn_pull.clicked.connect(self._refresh_miyoushe)
        add_row(c2, "米游社数据", "在「账号绑定」页配置，每 15 分钟自动拉取", self.btn_pull)

        unlock = QPushButton("立即解锁")
        unlock.setObjectName("ghost")
        unlock.clicked.connect(self._unlock_phone)
        add_row(c2, "手机强制解锁", "", unlock)

        self.auto_status_box = Toggle(
            bool(self.cfg.get("auto_status", True)), on_change=self._toggle_auto_status
        )
        add_row(c2, "设备状态自动刷新", "", self.auto_status_box)

        self.min_phone_btn = QPushButton("")
        self.min_phone_btn.setObjectName("ghost")
        self.min_phone_btn.clicked.connect(self._edit_min_phone)
        add_row(c2, "最低手机版本", "低于此版本会被断开并提示更新", self.min_phone_btn, last=True)
        self._refresh_min_phone_btn()
        pv.addWidget(c2)

        # ---------- 分组 2.5：性能自检（M4） ----------
        c25 = section("性能自检")
        perf_css = f"color: {TEXT}; font-size: 12px; font-family: Consolas, 'Cascadia Mono', monospace;"
        self.m4_uptime = QLabel("—")
        self.m4_uptime.setStyleSheet(perf_css)
        add_row(c25, "运行时长", "进程启动至今，每 2 秒刷新", self.m4_uptime)
        self.m4_cpu = QLabel("—")
        self.m4_cpu.setStyleSheet(perf_css)
        add_row(c25, "CPU · 内存", "中枢进程瞬时占用", self.m4_cpu)
        self.m4_threads = QLabel("—")
        self.m4_threads.setStyleSheet(perf_css)
        add_row(c25, "线程 · 句柄", "", self.m4_threads)
        self.m4_trend = QLabel("—")
        self.m4_trend.setStyleSheet(perf_css)
        add_row(c25, "内存 · 线程趋势", "近 4 分钟（每 2 秒一次采样）的峰值/均值", self.m4_trend)
        self.m4_link = QLabel("—")
        self.m4_link.setStyleSheet(perf_css)
        add_row(c25, "在线设备 · 待发队列", "WebSocket 客户端 / 离线事件缓存", self.m4_link)
        self.m4_poll = QLabel("—")
        self.m4_poll.setStyleSheet(perf_css)
        add_row(c25, "米游社轮询", "冷却期间不发请求", self.m4_poll)
        self.m4_disk = QLabel("—")
        self.m4_disk.setStyleSheet(perf_css)
        add_row(c25, "日志目录", "", self.m4_disk)
        perf_btns = QWidget()
        pbh = QHBoxLayout(perf_btns)
        pbh.setContentsMargins(0, 0, 0, 0)
        pbh.setSpacing(8)
        copy_btn = QPushButton("复制报告")
        copy_btn.setObjectName("ghost")
        copy_btn.clicked.connect(self._copy_perf)
        open_btn = QPushButton("打开日志")
        open_btn.setObjectName("ghost")
        open_btn.clicked.connect(self.open_logs)
        diag_btn = QPushButton("导出诊断包")
        diag_btn.setObjectName("ghost")
        diag_btn.clicked.connect(self._export_diag)
        pbh.addWidget(copy_btn)
        pbh.addWidget(open_btn)
        pbh.addWidget(diag_btn)
        add_row(c25, "自检操作", "复制一份可直接粘贴的文本报告", perf_btns, last=True)
        pv.addWidget(c25)

        # ---------- 分组 3：性能与危险操作 ----------
        c3 = section("性能与危险操作")
        self.gpu_box = Toggle(sysmod.gpu_low_power_enabled(), on_change=self._toggle_gpu)
        add_row(c3, "核显节能", "写入 Windows 图形设置，独显留给游戏", self.gpu_box)

        restart = QPushButton("重启服务")
        restart.setObjectName("outlineBlue")
        restart.setCursor(Qt.PointingHandCursor)
        restart.clicked.connect(self._restart_service)
        add_row(c3, "重启中枢服务", "端口冲突 / 网络异常时一键重载", restart)

        quit_btn = QPushButton("退出程序")
        quit_btn.setObjectName("outlineDanger")
        quit_btn.setMinimumHeight(28)
        quit_btn.setCursor(Qt.PointingHandCursor)
        quit_btn.clicked.connect(self.quit_app)
        qrow = QHBoxLayout()
        qrow.setContentsMargins(0, 4, 0, 0)
        qrow.addWidget(quit_btn, 1)
        c3.layout().addLayout(qrow)
        pv.addWidget(c3)

        pv.addStretch(1)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setWidget(page)
        return scroll

    # ---------- 交互 ----------
    def _ensure_page(self, idx: int) -> None:
        """按需构建页面：占位 widget 就地替换，避免启动时一次性建完四页。"""
        builders = getattr(self, "_page_builders", None)
        if not builders or idx not in builders:
            return
        ph = getattr(self, "_page_placeholders", {}).get(idx)
        if ph is None:
            return
        names = {1: "账号", 2: "设置", 3: "星铁"}
        self._boot_mark(f"构建:{names.get(idx, idx)} 开始（懒加载）")
        page = builders[idx]()
        self.stack.removeWidget(ph)
        ph.deleteLater()
        self.stack.insertWidget(idx, page)
        del self._page_builders[idx]
        self._page_placeholders.pop(idx, None)
        self._boot_mark(f"构建:{names.get(idx, idx)} 结束（懒加载）")

    def _switch(self, idx: int) -> None:
        self._ensure_page(idx)
        for b, page in zip(self._nav_buttons, self._nav_pages):
            b.setChecked(page == idx)
        self.stack.setCurrentIndex(idx)
        if idx in (0, 3):
            self.hub.set_game("starrail" if idx == 3 else "genshin")
        if idx == 2:
            self._refresh_settings_qr()
        self._layout_qr()
        self._update_perf()
        if hasattr(self, 'sr_big'):
            self._render_starrail()
        titles = (("原神控制台", "树脂 · 委托 · 探索 · BetterGI 事件"),
                  ("账号绑定", "米游社 Cookie 与 UID"),
                  ("设置", "系统集成与维护"),
                  ("星铁控制台", "开拓力 · 每日实训 · 模拟宇宙 · 待接入"))
        self.page_title.setText(titles[idx][0])
        self.page_sub.setText(titles[idx][1])

    def _toggle_log_pause(self, on: bool) -> None:
        self.log.set_paused(bool(on))
        self.btn_pause.set_paused_state(on)
        self.btn_pause.setToolTip("继续自动滚动" if on else "暂停自动滚动")
        if on:
            self.hub.log("日志已暂停滚动（缓存继续）", "info")

    def _clear_log(self) -> None:
        self.hub.clear_logs()
        self.log.clear_log()
        self.hub.log("日志已清空", "info")

    def _suspend_hotkey(self) -> None:
        """录制前注销全局热键，否则组合键会被系统直接吞掉。"""
        ctl = getattr(self, "hotkey_ctl", None)
        if ctl is not None:
            try:
                ctl.unregister()
            except Exception:  # noqa: BLE001
                pass

    def _edit_hotkey(self) -> None:
        dlg = HotkeyDialog(self.cfg.get("hotkey", "Ctrl+Alt+M"), self)
        if dlg.exec() != QDialog.Accepted:
            return
        spec = dlg._spec()
        self.hotkey_edit.setText(spec)
        self._set_hotkey(spec)

    def _set_hotkey(self, spec: str) -> None:
        self.cfg["hotkey"] = spec
        from app import config as cfg_mod

        ctl = getattr(self, "hotkey_ctl", None)
        if ctl is None:
            cfg_mod.save(self.cfg)
            self.hub.log(f"热键已保存：{spec}（重启后生效）", "info")
            return
        ok, msg = ctl.register(spec)
        if ok:
            self.cfg.pop("hotkey_failed", None)
        else:
            self.cfg["hotkey_failed"] = spec
        cfg_mod.save(self.cfg)
        self.hub.log(msg, "info" if ok else "error")
        if hasattr(self, "hotkey_edit"):
            if ok:
                self.hotkey_edit.setStyleSheet("")
                self.hotkey_edit.setToolTip("点击可重新录制组合键")
            else:
                self.hotkey_edit.setStyleSheet(f"border: 1px solid {RED}; color: {RED};")
                self.hotkey_edit.setToolTip("热键冲突：该组合键已被其它程序占用，请换一个")

    def _send_test(self) -> None:
        self.hub.ingest({"type": "test", "title": "测试播报", "message": "来自米游姬的测试消息"})

    def _clear_queue(self) -> None:
        n = self.hub.clear_queue()
        self.hub.log(f"已清空离线队列（{n} 条）", "info")

    def _fix_port(self) -> None:
        import socket

        new_port = None
        for port in range(18088, 18188):
            s = socket.socket()
            try:
                s.bind(("127.0.0.1", port))
                new_port = port
            except OSError:
                continue
            finally:
                s.close()
            if new_port:
                break
        if not new_port:
            self.hub.log("未找到可用端口", "error")
            return
        self.cfg["webhook_port"] = new_port
        from app import config as cfg_mod

        cfg_mod.save(self.cfg)
        self.hub.log(f"Webhook 端口已改为 {new_port}，正在重启…", "info")
        QTimer.singleShot(300, self._restart_service)

    def _restart_service(self) -> None:
        if sysmod.relaunch():
            self.hub.log("正在重启中枢服务…", "info")
            self.allow_close()
            QTimer.singleShot(300, QApplication.instance().quit)
        else:
            self.hub.log("重启失败：无法拉起新进程", "warn")

    def _unlock_phone(self) -> None:
        n = self.hub.broadcast({"type": "unlock_phone", "ts": time.time()})
        self.hub.log("已下发解锁指令" if n else "手机未连接，无法下发", "info" if n else "warn")

    def _refresh_miyoushe(self) -> None:
        poller = getattr(self.hub, "poller", None)
        if poller is None:
            self.hub.log("米游社模块未启动", "warn")
            return
        import threading

        threading.Thread(target=poller.tick, name="miyoushe-manual", daemon=True).start()
        self.hub.log("已手动触发米游社拉取", "info")

    def _qr_motif_icon(self) -> QIcon:
        """16px 二维码意象小图标：三个定位角 + 一个点。"""
        pm = QPixmap(16, 16)
        pm.fill(Qt.transparent)
        pr = QPainter(pm)
        pr.setRenderHint(QPainter.Antialiasing, True)
        pr.setPen(Qt.NoPen)
        pr.setBrush(QColor(255, 255, 255, 220))
        for (x, y) in ((1, 1), (9, 1), (1, 9)):
            pr.drawRoundedRect(QRectF(x, y, 6, 6), 1, 1)
        pr.setBrush(QColor(93, 184, 255, 230))
        pr.drawRoundedRect(QRectF(9, 9, 6, 6), 1.2, 1.2)
        pr.end()
        return QIcon(pm)

    def _open_miyoushe_scan(self) -> None:
        dlg = MiyousheQRDialog(self, self.cfg)
        if dlg.exec() != QDialog.Accepted or not dlg.result_cookie:
            return
        _parsed, extra = parse_cookie(dlg.result_cookie)
        self._cookie_extra = extra
        self.raw_in.setPlainText(dlg.result_cookie)
        if dlg.result_uid:
            self.acct_uid.setText(dlg.result_uid)
        self._save_account()

    def _save_account(self) -> None:
        raw = self.raw_in.toPlainText().strip()
        if not raw:
            self._acct_hint("格式错误：请粘贴完整 Cookie 字符串", RED)
            return
        parsed, extra = parse_cookie(raw)
        if not parsed.get("ltuid") or not parsed.get("ltoken"):
            self._acct_hint("格式错误：未找到 ltuid / ltoken，请确认粘贴的是完整 Cookie", RED)
            return
        self._cookie_extra = extra
        parts = []
        for key, value in parsed.items():
            parts.append(f"{key}={value}")
            parts.append(f"{key}_v2={value}")
        uid = self.acct_uid.text().strip() or parsed.get("ltuid", "")
        if uid:
            parts.append(f"account_id={uid}")
            self.acct_uid.setText(uid)
        cookie = "; ".join(parts)
        if extra:
            cookie = f"{cookie}; {extra}"
        self.cfg["miyoushe_cookie"] = cookie
        self.cfg["miyoushe_raw_cookie"] = raw
        self.cfg["miyoushe_uid"] = uid
        from app import config as cfg_mod

        cfg_mod.save(self.cfg)
        left = int(float(self.cfg.get("miyoushe_cooldown_until") or 0) - time.time())
        if left > 0:
            self._pending_verify_at = float(self.cfg.get("miyoushe_cooldown_until") or 0)
            mmss = f"{left // 60}:{left % 60:02d}"
            self._acct_hint(
                f"已加密保存 · 限流冷却 {mmss}，结束后自动验证", AMBER
            )
            QTimer.singleShot(25000, self._bind_timeout)
            self.hub.log("米游社 Cookie 已更新（DPAPI 加密写盘，不记录明文）", "info")
            return
        self._pending_verify_at = 0.0
        self._acct_hint("已加密保存（DPAPI），正在验证…（接口较慢时约 20 秒）", SUB)
        from PySide6.QtCore import QTimer

        QTimer.singleShot(25000, self._bind_timeout)
        self.hub.log("米游社 Cookie 已更新（DPAPI 加密写盘，不记录明文）", "info")
        self._refresh_miyoushe()

    def _bind_timeout(self) -> None:
        left = int(float(self.cfg.get("miyoushe_cooldown_until") or 0) - time.time())
        if left > 0:
            # 冷却期不重复刷失败文案：倒计时由 _update_cooldown_ui 维护，结束后自动验证
            return
        snap = self.hub.snapshot()
        m = snap.get("miyoushe") or {}
        ok = m.get("ok_at") or snap.get("miyoushe_ok_at")
        err = m.get("error") or snap.get("miyoushe_error")
        if ok:
            if getattr(self, "_bind_ok_at", 0) != ok:
                self._bind_ok_at = ok
                self._acct_hint("验证通过：米游社数据已更新", GREEN)
            return
        if err:
            self._acct_hint(f"验证未通过：{err}", AMBER)
            return
        self._acct_hint("米游社限流或网络异常：请 1–2 分钟后再试（反复点会延长冷却）", AMBER)

    def _acct_hint(self, text: str, color: str) -> None:
        if hasattr(self, "acct_status"):
            self.acct_status.setText(text)
            self.acct_status.setStyleSheet(f"color: {color}; font-size: 12px;")

    def _toggle_hotkey(self, on: bool) -> None:
        self.cfg["hotkey_enabled"] = bool(on)
        from app import config as cfg_mod

        cfg_mod.save(self.cfg)
        ctl = getattr(self, "hotkey_ctl", None)
        if ctl is not None:
            if on:
                ok, msg = ctl.register(self.cfg.get("hotkey", "Ctrl+Alt+M"))
                self.hub.log(msg, "info" if ok else "error")
            else:
                ctl.unregister()
                self.hub.log("热键已关闭", "info")
        else:
            self.hub.log("热键设置已保存，重启后生效", "info")

    def _toggle_silent(self, on: bool) -> None:
        self.cfg["silent_start"] = bool(on)
        from app import config as cfg_mod

        cfg_mod.save(self.cfg)
        self.hub.log("下次启动将静默驻留托盘" if on else "下次启动将显示主窗口", "info")

    def _set_ms_interval(self, minutes: int) -> None:
        self.cfg["miyoushe_interval_min"] = int(minutes)
        from app import config as cfg_mod

        cfg_mod.save(self.cfg)
        self.hub.log(f"米游社拉取间隔已设为 {minutes} 分钟（空闲 15 分钟后自动暂停）", "info")

    def _toggle_auto_status(self, on: bool) -> None:
        self.cfg["auto_status"] = bool(on)
        from app import config as cfg_mod

        cfg_mod.save(self.cfg)
        self.hub.log("已开启设备状态自动刷新（20s）" if on else "已关闭设备状态自动刷新", "info")

    def _toggle_udp_token(self, on: bool) -> None:
        self.cfg["udp_include_token"] = bool(on)
        from app import config as cfg_mod

        cfg_mod.save(self.cfg)
        self.hub.log(
            "UDP 广播已携带配对令牌（手机上「自动发现中枢」可直接连接）"
            if on
            else "UDP 广播不再携带配对令牌（手机需扫码/手输令牌；已配对设备沿用本地令牌）",
            "info",
        )

    def _toggle_autostart(self, on: bool) -> None:
        ok, msg = sysmod.set_autostart(bool(on))
        self.hub.log(msg if ok else f"开机自启设置失败：{msg}", "info" if ok else "error")
        if ok and on and not bool(self.cfg.get("silent_start", False)):
            self.hub.log("已开启开机自启；想要登录不弹窗，请再打开「静默启动」", "info")
            self.hub.log("已同时开启静默启动（开机不弹主窗）", "info")

    def _refresh_min_phone_btn(self) -> None:
        if not hasattr(self, "min_phone_btn"):
            return
        code = int(self.cfg.get("min_phone_code") or 0)
        name = str(self.cfg.get("min_phone_name") or "")
        self.min_phone_btn.setText("不限制" if code <= 0 else f"当前 {name or code}")

    def _edit_min_phone(self) -> None:
        d = MinPhoneDialog(self, self.cfg)
        if d.exec() == QDialog.Accepted:
            self._refresh_min_phone_btn()
            code = int(self.cfg.get("min_phone_code") or 0)
            self.hub.log(
                f"最低手机版本已设为 {self.cfg.get('min_phone_name') or '未命名'}（code={code}）",
                "warn" if code else "info",
            )

    def _toggle_gpu(self, on: bool) -> None:
        sysmod.set_gpu_low_power(bool(on))
        self.hub.log(("已启用" if on else "已取消") + "核显节能偏好", "info")

    def _disconnect_phone(self) -> None:
        n = getattr(self.hub, "kick_clients", lambda: 0)()
        self.hub.log(f"手动断开手机连接（{n} 个）", "warn")

    def _rotate_token(self) -> None:
        """重新生成配对令牌：旧 Token 立即失效，手机通过 UDP 广播拿到新 Token 自动重连。"""
        import secrets as _secrets

        token = _secrets.token_hex(3).upper()
        self.cfg["token"] = token
        from app import config as _cfg_mod

        _cfg_mod.save(self.cfg)
        self._pairing = ""
        self._refresh()
        self.hub.log(f"配对码已刷新（新令牌 {token}），旧手机将自动用广播里的新令牌重连", "info")

    def _copy_pairing(self) -> None:
        snap = self.hub.snapshot()
        text = pairing_text(snap["local_ip"], snap["ws_port"], self.cfg.get("token", ""))
        QApplication.clipboard().setText(text)
        self.hub.log("配对信息已复制到剪贴板", "info")

    # ---------- 刷新 ----------
    def _set_state(self, key: str, text: str, color: str) -> None:
        lab: QLabel = self._vals[key]
        # setStyleSheet 会触发整棵控件重新 polish（毫秒级），状态没变就别碰
        sig = (text, color)
        if getattr(lab, "_state_sig", None) == sig:
            return
        lab._state_sig = sig
        lab.setText(text)
        rgb = QColor(color)
        lab.setStyleSheet(
            f"background: rgba({rgb.red()},{rgb.green()},{rgb.blue()},0.16); color: {color};"
            "border-radius: 9px; padding: 2px 10px; font-size: 12px; font-weight: 700;"
        )

    def _update_cooldown_ui(self) -> None:
        """冷却倒计时 + 冷却结束自动验证。

        - 「立即拉取」在冷却期禁用并显示倒计时；「保存并验证」始终可用（换 Cookie 不被拦）。
        - 冷却结束且用户此前保存过 Cookie 时，自动补一次验证，避免“等 2:25”之后没有任何反馈。
        """
        now = time.time()
        until = float(self.cfg.get("miyoushe_cooldown_until") or 0)
        left = int(until - now + 0.999) if until > now else 0

        if left > 0:
            mmss = f"{left // 60:02d}:{left % 60:02d}"
            pull = getattr(self, "btn_pull", None)
            if pull is not None:
                want = f"冷却中 {mmss}"
                if pull.text() != want:
                    pull.setText(want)
                if pull.isEnabled():
                    pull.setEnabled(False)
            if getattr(self, "_last_cd_left", None) != left:
                self._last_cd_left = left
                pending = float(getattr(self, "_pending_verify_at", 0.0) or 0)
                if pending:
                    self._acct_hint(
                        f"已加密保存 · 限流冷却 {mmss}，结束后自动验证", AMBER
                    )
                else:
                    self._acct_hint(f"米游社限流冷却中：{mmss} 后恢复", AMBER)
            return

        # 冷却已结束：恢复按钮
        if getattr(self, "_last_cd_left", 0):
            self._last_cd_left = 0
        pull = getattr(self, "btn_pull", None)
        if pull is not None:
            if not pull.isEnabled():
                pull.setEnabled(True)
            if pull.text().startswith("冷却中"):
                pull.setText("立即拉取")
        bind = getattr(self, "btn_bind", None)
        if bind is not None and not bind.isEnabled():
            bind.setEnabled(True)

        pending = float(getattr(self, "_pending_verify_at", 0.0) or 0)
        if pending and now >= pending:
            self._pending_verify_at = 0.0
            self._acct_hint("冷却结束，正在自动验证…（约 20 秒）", SUB)
            QTimer.singleShot(25000, self._bind_timeout)
            # 轮询线程也会在冷却点醒来；tick 内部有互斥，重复触发不会叠加请求。
            self._refresh_miyoushe()

    def _place_qr(self) -> None:
        if not hasattr(self, "qr_panel"):
            return
        panel = self.qr_box
        h = max(120, self.qr_box.sizeHint().height() + 16)
        y = max(0, (self.dev.height() - h) // 2)
        panel.setGeometry(0, y, self.dev.width(), h)
        panel.raise_()

    def _refresh_settings_qr(self) -> None:
        if not hasattr(self, "settings_qr"):
            return
        snap = self.hub.snapshot()
        text = pairing_text(snap.get("local_ip") or "", int(snap.get("ws_port") or 0), self.cfg.get("token", ""))
        try:
            from PySide6.QtGui import QPixmap

            pix = QPixmap()
            pix.loadFromData(qr_png(text, box_size=6))
            pix = pix.scaled(46, 46, Qt.KeepAspectRatio, Qt.FastTransformation)
            self.settings_qr.setPixmap(pix)
        except Exception:  # noqa: BLE001
            self.settings_qr.setText("二维码生成失败")


    def _stext(self, obj, text: str) -> None:
        """只在文本变化时 setText：避免每秒 20+ 次无谓的布局/重绘。"""
        try:
            if getattr(obj, "_last_txt", None) != text:
                obj.setText(text)
                obj._last_txt = text
        except Exception:  # noqa: BLE001
            try:
                obj.setText(text)
            except Exception:  # noqa: BLE001
                pass

    def _update_perf(self) -> None:
        cpu = rss = None
        try:
            import psutil

            proc = psutil.Process()
            cpu = proc.cpu_percent(interval=None)
            rss = proc.memory_info().rss / (1024 * 1024)
            if not getattr(self, "_perf_psutil_ok", False):
                self._perf_psutil_ok = True
                self.hub.log("性能卡片：psutil 已加载", "info")
        except Exception as exc:  # noqa: BLE001
            if not getattr(self, "_perf_psutil_warned", False):
                self._perf_psutil_warned = True
                self.hub.log(f"性能卡片：psutil 不可用（{type(exc).__name__}），CPU/内存降级", "warn")
        cpu_s = "—" if cpu is None else f"{cpu:.0f}%"
        mem_s = "—" if rss is None else f"{rss:.0f} MB"
        try:
            up = max(0, int(time.time() - self._t0))
            h, rem = divmod(up, 3600)
            m, sec = divmod(rem, 60)
            up_s = f"{h}h{m:02d}m" if h else (f"{m}m{sec:02d}s" if m else f"{sec}s")
            if hasattr(self, "perf_tick"):
                self._stext(self.perf_tick, "更新 " + time.strftime("%H:%M:%S"))
            ev = int(self.hub.stats.get("recv", 0))
            self._stext(self.perf_cpu, f"CPU  {cpu_s}")
            self._stext(self.perf_mem, f"内存  {mem_s}")
            self._stext(self.perf_up, f"运行  {up_s}")
            self._stext(self.perf_ev, f"事件  {ev}")
            self._update_perf_m4()
        except Exception as exc:  # noqa: BLE001
            # 只记一次，避免 2 秒一次刷日志
            if not getattr(self, "_perf_ui_warned", False):
                self._perf_ui_warned = True
                self.hub.log(f"性能卡片更新失败：{type(exc).__name__}: {exc}", "warn")

    def _perf_snapshot(self) -> dict:
        """性能自检数据：只读采样，任何异常都降级为占位符，不影响主循环。"""
        import os
        import time

        up = int(max(0, time.time() - getattr(self, "_t0", time.time())))
        hh, rem = divmod(up, 3600)
        mm, ss = divmod(rem, 60)
        data = {
            "uptime": f"{hh:02d}:{mm:02d}:{ss:02d}",
            "cpu": "—",
            "threads": "—",
            "link": "—",
            "poll": "—",
            "disk": "—",
        }
        try:
            import psutil

            proc = psutil.Process()
            cpu = proc.cpu_percent(interval=None)
            rss = proc.memory_info().rss / (1024 * 1024)
            # num_threads/handles/日志目录体积在 Windows 上都要枚举全系统进程/目录（≈10ms），
            # 每 10 秒才重采样一次，其余时间用缓存，避免 2 秒一次的卡顿。
            heavy_at = getattr(self, "_perf_heavy_at", 0.0)
            heavy = getattr(self, "_perf_heavy", None) or {}
            if time.time() - heavy_at >= 10 or not heavy:
                heavy = {"handles": proc.num_handles(), "threads": proc.num_threads(), "at": time.time()}
                self._perf_heavy = heavy
                self._perf_heavy_at = heavy["at"]
            nh = heavy.get("handles")
            nth = heavy.get("threads") if heavy.get("threads") is not None else proc.num_threads()
            hist = getattr(self, "_perf_hist", None)
            if hist is None:
                from collections import deque

                hist = deque(maxlen=120)
                self._perf_hist = hist
            hist.append((time.time(), rss, nth))
            rs = [h[1] for h in hist]
            ts = [h[2] for h in hist]
            data["cpu"] = f"{cpu:.1f}% · {rss:.0f} MB"
            data["threads"] = f"{nth} 线程 · {nh if nh is not None else '—'} 句柄"
            data["trend_mem"] = f"峰值 {max(rs):.0f} · 均 {sum(rs) / len(rs):.0f} MB（近 {len(rs)} 次）"
            data["trend_th"] = f"峰值 {max(ts)} 线程"
        except Exception:  # noqa: BLE001
            pass
        try:
            snap = self.hub.snapshot()
            data["link"] = f"{len(snap.get('clients') or [])} 台在线 · {int(snap.get('queue') or 0)} 条待发"
        except Exception:  # noqa: BLE001
            pass
        try:
            poller = getattr(self.hub, "poller", None)
            cd = float((poller.cfg or {}).get("cooldown_until") or 0) if poller is not None else 0.0
            now = time.time()
            if cd > now:
                data["poll"] = f"冷却中 · {int((cd - now) // 60)} 分钟后重试"
            elif (poller.cfg or {}).get("miyoushe_uid"):
                data["poll"] = "正常"
            else:
                data["poll"] = "未绑定"
        except Exception:  # noqa: BLE001
            pass
        try:
            import os

            base = os.environ.get("LOCALAPPDATA") or str(Path.home())
            d = str(Path(base) / "MiYouJiHub" / "logs")
            if not os.path.isdir(d):
                d = str(Path(str((self.cfg or {}).get("_path") or ".")).parent / "logs")
            disk = heavy.get("disk")
            if disk is None or disk[0] != d:
                total = 0
                if os.path.isdir(d):
                    for f in os.listdir(d):
                        fp = os.path.join(d, f)
                        if os.path.isfile(fp):
                            total += os.path.getsize(fp)
                disk = (d, total)
                heavy["disk"] = disk
                self._perf_heavy = heavy
            data["disk"] = f"{disk[1] / (1024 * 1024):.1f} MB · {os.path.basename(d)}"
        except Exception:  # noqa: BLE001
            pass
        return data

    def _update_perf_m4(self) -> None:
        try:
            d = self._perf_snapshot()
            self._stext(self.m4_uptime, d["uptime"])
            self._stext(self.m4_cpu, d["cpu"])
            self._stext(self.m4_threads, d["threads"])
            if hasattr(self, "m4_trend"):
                self._stext(self.m4_trend, f"内存 {d.get('trend_mem') or '—'} / {d.get('trend_th') or '—'}")
            self._stext(self.m4_link, d["link"])
            self._stext(self.m4_poll, d["poll"])
            self._stext(self.m4_disk, d["disk"])
        except Exception:  # noqa: BLE001
            pass

    def _copy_perf(self) -> None:
        try:
            d = self._perf_snapshot()
            txt = (
                f"米游姬 {version.VERSION_NAME} ({version.VERSION_CODE}) {version.BUILD_TIME}\n"
                f"运行时长 {d['uptime']} / CPU·内存 {d['cpu']} / {d['threads']}\n"
                f"设备 {d['link']} / 米游社 {d['poll']} / 日志 {d['disk']}"
            )
            QApplication.clipboard().setText(txt)
            self.hub.log("性能自检报告已复制", "info")
        except Exception:  # noqa: BLE001
            pass

    def _export_diag(self) -> None:
        """把 config（脱敏）/ health / 日志尾部打成一个 zip，方便贴给排查的人。"""
        try:
            self.tray_hint("正在打包诊断包…")
            threading.Thread(target=self._export_diag_worker, daemon=True).start()
        except Exception as exc:  # noqa: BLE001
            self.hub.log(f"导出诊断包失败：{exc}", "error")

    def _export_diag_worker(self) -> None:
        try:
            from app import diagnostics

            path = diagnostics.export(self.hub, self.cfg)
            size = path.stat().st_size
            self.hub.log(f"诊断包已导出：{path}（{size / 1024:.1f} KB）")
            self.tray_hint(f"诊断包已导出到 {path.name}")
            try:
                import os

                os.startfile(str(path.parent))  # noqa: S606
            except Exception:  # noqa: BLE001
                pass
        except Exception as exc:  # noqa: BLE001
            self.hub.log(f"导出诊断包失败：{exc}", "error")
            self.tray_hint(f"诊断包导出失败：{exc}")

    def _prefetch_update(self) -> None:
        """启动后后台预取版本号；手动「检查更新」时直接命中缓存（GitHub 裸连要 2 分钟）。"""
        def _work():
            try:
                info = updater.fetch_latest()
            except Exception:  # noqa: BLE001
                info = None
            if info:
                self._update_prefetch = {"at": time.time(), "info": info}

        self._update_prefetch = None
        threading.Thread(target=_work, daemon=True).start()

    def _check_update(self, manual: bool = False, force: bool = False) -> None:
        """双阈值更新检查：latestVersion 来自 version.json（回退 Releases）。"""
        if getattr(self, "_update_busy", False):
            if manual:
                self.update_lab.setText("上一次检查还在进行（网络较慢），请稍候")
            return
        cache = getattr(self, "_update_prefetch", None)
        if cache and time.time() - float(cache.get("at") or 0) < 600:
            if manual:
                self.update_lab.setText("使用启动时预取的版本信息…")
            info = cache.get("info")
            try:
                self._update_prefetch = None
            except Exception:  # noqa: BLE001
                pass
            QTimer.singleShot(0, lambda: self._on_update_result({"info": info, "manual": manual, "force": force}))
            return
        self._update_busy = True
        if manual:
            self.update_btn.setEnabled(False)
            self.update_btn.setText("检查中…")
        QTimer.singleShot(20_000, self._update_watchdog)
        threading.Thread(target=self._update_worker, args=(manual, force), daemon=True).start()

    def _update_watchdog(self) -> None:
        """卡住的检查最多占位 20 秒，到时强制解锁按钮。"""
        self._update_busy = False
        try:
            self.update_btn.setEnabled(True)
            self.update_btn.setText("检查更新")
        except Exception:  # noqa: BLE001
            pass

    def _update_worker(self, manual: bool, force: bool = False) -> None:
        info = None
        for attempt in (1, 2, 3):
            try:
                info = updater.fetch_latest()
            except Exception as exc:  # noqa: BLE001
                self.hub.log(f"更新检查异常（第 {attempt}/3 次）：{type(exc).__name__}: {exc}", "warn")
                info = None
            if info:
                if attempt > 1:
                    self.hub.log(f"更新检查：第 {attempt} 次尝试成功", "info")
                break
            if attempt < 3:
                time.sleep(1.5)
        self.update_result.emit({"info": info, "manual": manual, "force": force})

    def _on_update_result(self, payload) -> None:
        self._update_busy = False
        self.update_btn.setEnabled(True)
        self.update_btn.setText("检查更新")
        info = (payload or {}).get("info")
        manual = bool((payload or {}).get("manual"))
        if not info:
            self.update_lab.setText("无法连接 GitHub（网络/代理），稍后再试")
            self.hub.log("更新检查失败：version.json 与 Releases 均不可达（网络/代理/证书）", "warn")
            return
        res = updater.evaluate(
            version.VERSION_NAME,
            info,
            float(self.cfg.get("update_snooze_until", 0) or 0),
        )
        if (payload or {}).get("force"):
            res = {"action": "prompt", "latest": info["latest"], "url": info["url"], "reason": "手动联调"}
        self.hub.log(f"更新检查：{res['reason']}", "info")
        if res["action"] == "none":
            self.update_lab.setText(res["reason"])
            return
        dlg = UpdateDialog(self, version.VERSION_NAME, info, force=(res["action"] == "force"))
        ret = dlg.exec()
        if ret == 2:
            self.cfg["update_snooze_until"] = time.time() + 3 * 86400
            try:
                config.save(self.cfg)
            except Exception:  # noqa: BLE001
                pass
            self.update_lab.setText("已选择 3 天后再提醒")

    def tray_hint(self, msg: str) -> None:
        try:
            self.tray.notify("米游姬", msg)
        except Exception:  # noqa: BLE001
            pass

    def open_logs(self) -> None:
        try:
            import os

            base = os.environ.get("LOCALAPPDATA") or str(Path.home())
            d = Path(base) / "MiYouJiHub" / "logs"
            d.mkdir(parents=True, exist_ok=True)
            sysmod.open_path(str(d))
        except Exception:  # noqa: BLE001
            pass

    def _layout_qr(self) -> None:
        return

    def _dot_color(self, color: str) -> None:
        self.foot_dot.setStyleSheet(f"background: {color}; border-radius: 4px;")

    def _refresh(self) -> None:
        if not getattr(self, "_boot_done", True):
            self._boot_mark("_refresh 进入")
        self._update_cooldown_ui()
        snap = self.hub.snapshot()
        st = snap["stats"]
        phone = st.get("phone") or {}
        clients = snap["clients"]
        resin = st.get("resin")
        max_resin = int(st.get("max_resin") or 200)
        port = int(self.cfg.get("webhook_port", 8088))

        self.titlebar.ver.setText(f"v{_version}")
        self._vals["wh_addr"].setText(f"http://127.0.0.1:{port}/bettergi")
        self._vals["wh_recv"].setText(f"收包 {st['recv']}")
        self._vals["wh_dup"].setText(f"去重 {st['dup']}")
        self._vals["wh_q"].setText(f"队列 {snap['queue']}/{self.cfg.get('queue_size', 10)}")

        fatal = bool(snap["fatal"])
        if fatal:
            self._set_state("wh_state", "异常", RED)
            self.foot_text.setText(snap["fatal"])
            self._dot_color(RED)
            self.btn_fix.setVisible("8088" in str(snap["fatal"]))
        else:
            self._set_state("wh_state", "监听中", GREEN)
            self.foot_text.setText(
                f"Webhook 127.0.0.1:{port} · WS :{snap['ws_port'] or '—'} · {snap['local_ip'] or '无局域网'}"
            )
            self._dot_color(GREEN if clients else AMBER)
            self.btn_fix.hide()

        blink = fatal and int(time.time() * 2) % 2 == 0
        nav0 = self._nav_buttons[0]
        if fatal:
            nav0.setStyleSheet(
                f"QPushButton {{ background: rgba(248,113,113,{0.22 if blink else 0.10});"
                f" color: {RED}; border: 1px solid {RED}; border-radius: 9px;"
                " text-align: left; padding: 10px 14px; font-weight: 700; }"
            )
        elif nav0.styleSheet():
            nav0.setStyleSheet("")

        if clients:
            self._set_state("phone_state", "已连接", GREEN)
            self.titlebar.chip.setText(f"● {clients[0]}")
            self.titlebar.chip.setStyleSheet(
                f"background: rgba(74,222,128,0.14); color: {GREEN}; border-radius: 9px;"
                " padding: 2px 10px; font-size: 12px;"
            )
            self._vals["phone_dev"].setText(clients[0])
            bat = phone.get("battery")
            wifi = phone.get("wifi")
            bgi = st.get("bgi")
            bgi_txt = {"running": "运行中", "idle": "空闲", "": "未运行", None: "未运行"}.get(bgi, "未运行")
            self._vals["phone_meta"].setText(
                f"电量 {bat if bat is not None else '—'}% · 网络 {wifi if wifi else '—'} · BGI {bgi_txt}"
                + (" · 低电量·暂缓推送" if phone.get("low_power") else "")
                + (f"（队列 {len(self.hub.queue)}）" if phone.get("low_power") and self.hub.queue else "")
            )
            self._vals["phone_meta"].setToolTip(
                "BGI 未运行：请先在电脑上启动 BetterGI 并开启「Webhook」；否则树脂/委托等事件不会推送"
                if bgi_txt == "未运行"
                else "BetterGI 状态由手机端上报"
            )
            at = phone.get("at")
            ago = max(0, int(time.time() - float(at))) if at else None
            want = bool(self.cfg.get("auto_status", True))
            interval = (
                int(self.cfg.get("status_interval_idle", 60))
                if sysmod.foreground_is_fullscreen()
                else int(self.cfg.get("status_interval", 20))
            )
            stale = ago is None or ago >= 15
            if want and stale and (time.time() - self._last_status_req) >= interval:
                self._last_status_req = time.time()
                self.hub.request_phone_status()
            if ago is not None:
                suffix = " · 自动刷新中" if want and stale else ""
                hint = "（超过 90s 未上报，可能过期）" if ago >= 90 else ""
                self._vals["phone_rtt"].setText(f"最近上报 {ago}s 前{hint}{suffix}")
            else:
                self._vals["phone_rtt"].setText("等待手机首次上报…")
            self.qr_frame.hide()
            self.mini_refresh.hide()
            self.btn_disconnect.show()
            self.phone_info.show()
        else:
            self._set_state("phone_state", "等待连接", AMBER)
            self.titlebar.chip.setText("● 等待手机")
            self.titlebar.chip.setStyleSheet(
                f"background: rgba(251,191,36,0.14); color: {AMBER}; border-radius: 9px;"
                " padding: 2px 10px; font-size: 12px;"
            )
            self.qr_frame.show()
            self.mini_refresh.show()
            self.btn_disconnect.hide()
            self.phone_info.hide()

        shown = f"{resin}" if isinstance(resin, int) else "—"
        self._vals["resin"].setText(shown)
        self._vals["resin_max"].setText(f"/ {max_resin}")
        self.ring.set_value(int(resin) if isinstance(resin, int) else 0, max_resin)
        full = isinstance(resin, int) and max_resin and resin >= max_resin
        if full:
            blink2 = int(time.time() * 2) % 2 == 0
            self._vals["resin"].setStyleSheet(
                f"color: {RED if blink2 else TEXT}; font-size: 46px; font-weight: 800;"
            )
            self._set_state("resin_state", "已满溢", RED)
        elif isinstance(resin, int):
            self._vals["resin"].setStyleSheet(f"color: {TEXT}; font-size: 46px; font-weight: 800;")
            self._set_state("resin_state", "实时", GREEN)
        else:
            self._set_state("resin_state", "未绑定", MUTED)

        bgi_state = st.get("bgi")
        bgi_off = bgi_state not in ("running", "idle")
        self._vals["tasks"].setText(f"委托 {st.get('tasks') or '—'}")
        self._vals["expedition"].setText(
            f"探索 {st.get('expedition') or '—'}" + ("   · BetterGI 未运行" if bgi_off else "")
        )

        ok_at = st.get("miyoushe_ok_at")
        err = st.get("miyoushe_error")
        if err:
            self._vals["resin_time"].setText("")
            self._vals["resin_time"].setStyleSheet(f"color: {MUTED}; font-size: 11px;")
        elif ok_at:
            self._vals["resin_time"].setText(time.strftime('%H:%M 更新', time.localtime(ok_at)))
        else:
            self._vals["resin_time"].setText("")
        # 账号页状态只在“保存并验证”后由 _save_account 写入，平时保持安静。

        self.foot_stat.setText(f"事件 {st['sent']} · 离线队列 {snap['queue']}/{self.cfg.get('queue_size', 10)}")

        text = pairing_text(snap["local_ip"], snap["ws_port"], self.cfg.get("token", "")) if snap["ws_port"] else ""
        if text:
            if text != self._pairing:
                self._pairing = text
                if hasattr(self, "pair_label"):
                    self.pair_label.setText(text)
                pix = QPixmap()
                if pix.loadFromData(qr_png(text, box_size=8)):
                    if hasattr(self, "qr"):
                        self.qr.setPixmap(pix.scaled(300, 300, Qt.KeepAspectRatio, Qt.FastTransformation))
                    self.mini_qr.setPixmap(pix.scaled(128, 128, Qt.KeepAspectRatio, Qt.FastTransformation))
                    self.mini_qr.setText("")

        raw = list(self.hub.logs)
        if len(raw) != self._last_log_len:
            self._last_log_len = len(raw)
            self.log.load([(l.get("ts", 0), l.get("msg", ""), l.get("level", "info")) for l in raw])

    # ---------- 窗口 ----------
    def eventFilter(self, obj, ev) -> bool:  # noqa: N802
        try:
            if obj is getattr(self, "dev", None) and ev.type() == QEvent.Resize:
                QTimer.singleShot(0, self._layout_qr)
        except Exception:  # noqa: BLE001
            pass
        return super().eventFilter(obj, ev)

    def resizeEvent(self, e) -> None:  # noqa: N802
        super().resizeEvent(e)
        self.bg.setGeometry(0, 0, self.width(), self.height())
        self.bg.lower()
        if hasattr(self, "_banner_overlay"):
            self._banner_overlay.setGeometry(0, 0, 1, 1)

    def _place_window(self) -> None:
        """首次显示居中；有保存的位置时校验是否还在可见屏幕内。"""
        from PySide6.QtCore import QPoint
        from PySide6.QtGui import QGuiApplication

        scr = QGuiApplication.primaryScreen()
        avail = scr.availableGeometry() if scr else None
        saved = self.cfg.get("window")
        if isinstance(saved, (list, tuple)) and len(saved) == 4:
            try:
                x, y, w, h = (int(v) for v in saved)
                w, h = max(1000, w), max(620, h)
                pt = QPoint(x + w // 2, y + h // 2)
                if QGuiApplication.screenAt(pt) is not None:
                    self.setGeometry(x, y, w, h)
                    return
            except Exception:  # noqa: BLE001
                pass
        w = self.W
        h = self.H
        full = scr.geometry() if scr else None
        if full is not None:
            w = min(w, full.width() - 40)
            h = min(h, full.height() - 80)
        self.resize(w, h)
        if full is not None:
            x = full.center().x() - w // 2
            y = full.center().y() - h // 2
            if avail is not None:
                y = max(avail.top(), min(y, avail.bottom() - h))
            self.move(x, y)

    def save_geometry(self) -> None:
        try:
            g = self.geometry()
            self.cfg["window"] = [g.x(), g.y(), g.width(), g.height()]
            from app import config as cfg_mod

            cfg_mod.save(self.cfg)
        except Exception:  # noqa: BLE001
            pass

    def closeEvent(self, event) -> None:
        self.save_geometry()
        if self._allow_close:
            event.accept()
            return
        self.hide()
        event.ignore()
        self.hub.log("主界面已收起到托盘")

    def allow_close(self) -> None:
        self._allow_close = True

    def toggle_front(self) -> None:
        """热键行为：可见则收起，隐藏/最小化则前置显示。"""
        if self.isVisible() and not self.isMinimized():
            self.hide()
        else:
            self.show_front()

    def show_front(self) -> None:
        """从托盘唤起：取消最小化、置顶激活。"""
        self.showNormal()
        self.show()
        self.raise_()
        self.activateWindow()
