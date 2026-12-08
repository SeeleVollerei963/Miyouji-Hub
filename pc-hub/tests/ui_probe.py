"""离屏渲染主界面，产出截图供验收（QT_QPA_PLATFORM=offscreen）。"""
from __future__ import annotations

import sys
import time
from pathlib import Path

HUB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HUB / "vendor"))
sys.path.insert(0, str(HUB))

from app import config as cfgmod  # noqa: E402
from app.hub import Hub  # noqa: E402


def main() -> int:
    from PySide6.QtWidgets import QApplication

    from app.icon import ensure_icon
    from app.ui_main import HubWindow

    cfg = cfgmod.load()
    hub = Hub(cfg)
    hub.local_ip = "192.168.1.10"
    hub.ws_port = 54884
    hub.add_client("realme-Q3", None, None)
    hub.update_phone({"battery": 92, "resin": 160, "bgi": "running", "device": "realme-Q3"})
    for msg, lvl in [
        ("米游姬中枢 v1.0.0 启动（Python 3.12.7）", "info"),
        ("进程优先级：IDLE(最低) · GPU 调度：已设为核显优先", "info"),
        ("局域网地址：192.168.1.10", "info"),
        ("Webhook 已启动：http://127.0.0.1:8088/bettergi", "info"),
        ("WebSocket 已启动：0.0.0.0:54884（动态端口）", "info"),
        ("UDP 广播已启动（端口 18000，目标 6 个网段）", "info"),
        ("手机已连接: realme-Q3", "info"),
        ("转发 bgi: 原神每日委托完成 4/4", "info"),
        ("去重丢弃 bgi: 树脂达到 160 上限", "dup"),
        ("手机断开: realme-Q3", "warn"),
    ]:
        hub.log(msg, lvl)

    app = QApplication(sys.argv[:1])
    from PySide6.QtGui import QFont, QFontDatabase

    for cand in ("C:/Windows/Fonts/msyh.ttc", "C:/Windows/Fonts/msyhbd.ttc"):
        if Path(cand).exists():
            fid = QFontDatabase.addApplicationFont(cand)
            fams = QFontDatabase.applicationFontFamilies(fid)
            if fams:
                app.setFont(QFont(fams[0], 9))
                print("font", fams[0])
                break
    win = HubWindow(hub, cfg, ensure_icon())
    win.resize(1080, 700)
    win.show()
    for _ in range(20):
        app.processEvents()
        time.sleep(0.05)
    out = HUB / "screenshots"
    out.mkdir(exist_ok=True)
    pages = [("pc_hub_ui.png", 0), ("pc_hub_pair.png", 1), ("pc_hub_account.png", 2), ("pc_hub_settings.png", 3)]
    for name, idx in pages:
        win._switch(idx)
        for _ in range(6):
            app.processEvents()
            time.sleep(0.03)
        path = out / name
        ok = win.grab().save(str(path))
        print("saved" if ok else "save-failed", path)
    win.allow_close()
    win.close()
    app.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
