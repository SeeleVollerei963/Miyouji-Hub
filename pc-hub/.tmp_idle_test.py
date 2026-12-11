import sys, time, threading; sys.path.insert(0,".")
from app import system as sysmod
from app.modules import genshin
from app.modules.genshin import MiyoushePoller

class Hub:
    def __init__(self): self.lines=[]; self.poller=None
    def log(self, msg, level="info"): self.lines.append(msg)

sysmod.system_idle_seconds = lambda: 2000.0   # 假装空闲 33 分钟

def run_case(started_ago):
    hub=Hub(); cfg={"miyoushe_interval_min":15}
    p=MiyoushePoller(hub,cfg); p.tick=lambda: None
    p._started_at=time.time()-started_ago
    t=threading.Thread(target=p.run, daemon=True); t.start()
    time.sleep(4.2); p.stop.set(); t.join(1.0)
    return [l for l in hub.lines if "空闲" in l]

fresh=run_case(60)      # 进程只跑了 1 分钟 → 不应暂停
old=run_case(1000)      # 跑了 16 分钟 + 空闲 → 应暂停
print("fresh:", fresh)
print("old:", old)
assert not fresh, "刚启动就被空闲暂停 = bug"
assert old, "运行足够久后应能进入空闲暂停"
print("PASS idle guard")
