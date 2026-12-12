import os, sys, cProfile, pstats, io as _io
os.environ["QT_QPA_PLATFORM"]="offscreen"
sys.path.insert(0, os.getcwd())
import app.modules.genshin as g
g.probe_daily_note=lambda cfg:({"retcode":0,"data":{"data":{}}},None)
import app.modules.starrail as s
s.fetch_starrail=lambda cfg:({"retcode":0,"data":{"data":{}}},None)
from PySide6.QtWidgets import QApplication
qt=QApplication([])
from app.config import DEFAULTS
from app.hub import Hub
from app.ui_main import HubWindow
cfg=dict(DEFAULTS); cfg.update({"webhook_port":8099,"ws_port":0,"udp_port":0,"miyoushe_cookie":"x","miyoushe_uid":"1"})
hub=Hub(cfg); w=HubWindow(hub,cfg,None); w.show()
for _ in range(3): w._update_perf()
pr=cProfile.Profile(); pr.enable()
for _ in range(40): w._update_perf()
pr.disable()
buf=_io.StringIO(); pstats.Stats(pr,stream=buf).sort_stats("cumulative").print_stats(12)
print(buf.getvalue()[:2000])
