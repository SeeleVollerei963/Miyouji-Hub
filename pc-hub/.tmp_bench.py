import os, sys, time, json, types
os.environ["QT_QPA_PLATFORM"]="offscreen"
sys.path.insert(0, os.getcwd())
import app.modules.genshin as g
g.probe_daily_note = lambda cfg: ({"retcode":0,"data":{"data":{"current_resin":120,"max_resin":200,"finished_task_num":2,"total_task_num":4,"current_expedition_num":3}}}, None)
g.fetch_roles = lambda cfg: ({"retcode":0,"data":{"list":[{"game_uid":"100000001","region":"cn_gf01","nickname":"x","level":60}]}}, None)
import app.modules.starrail as s
s.fetch_starrail = lambda cfg: ({"retcode":0,"data":{"data":{"current_stamina":100,"max_stamina":240,"stamina_recover_time":0,"accepted_epedition_num":1,"total_expedition_num":4,"current_train_score":0,"max_train_score":0,"daily_active_point":100,"daily_active_goal":500}}}, None)
from app.config import DEFAULTS
from app.hub import Hub
cfg = dict(DEFAULTS); cfg.update({"webhook_port": 8099, "ws_port": 0, "udp_port": 0, "miyoushe_cookie":"x", "miyoushe_uid":"100000001"})
hub = Hub(cfg)
hub.stats["resin"]=120
from PySide6.QtWidgets import QApplication
_qt = QApplication([])
from app.ui_main import HubWindow
w = HubWindow(hub, cfg, None)
w.show()
from PySide6.QtWidgets import QApplication
app = QApplication.instance()
for _ in range(5): app.processEvents(); w._refresh()
t=time.perf_counter()
for _ in range(60): w._refresh(); app.processEvents()
dt=(time.perf_counter()-t)/60*1000
print(f"_refresh avg {dt:.2f} ms")
t=time.perf_counter()
for _ in range(60): w._update_perf(); app.processEvents()
print(f"_update_perf avg {(time.perf_counter()-t)/60*1000:.2f} ms")
t=time.perf_counter()
for _ in range(60): w._update_cooldown_ui(); app.processEvents()
print(f"_update_cooldown_ui avg {(time.perf_counter()-t)/60*1000:.2f} ms")
try:
    w.close(); w.deleteLater()
except Exception: pass
