"""最小 QSystemTrayIcon 探针：验证 Qt 托盘图标能否出现在 Windows 托盘/溢出区。"""
import sys

from PySide6.QtCore import QTimer
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon


def main() -> int:
    app = QApplication(sys.argv)
    pm = QPixmap(32, 32)
    pm.fill(QColor(255, 0, 255))
    p = QPainter(pm)
    p.setBrush(QColor(0, 255, 0))
    p.drawEllipse(4, 4, 24, 24)
    p.end()
    icon = QSystemTrayIcon(QIcon(pm))
    icon.setToolTip("TRAYPROBE 探针")
    m = QMenu()
    m.addAction("probe-item")
    icon.setContextMenu(m)
    icon.show()
    print("available:", QSystemTrayIcon.isSystemTrayAvailable(), "visible:", icon.isVisible())
    QTimer.singleShot(12000, app.quit)
    app.exec()
    return 0


if __name__ == "__main__":
    sys.exit(main())
