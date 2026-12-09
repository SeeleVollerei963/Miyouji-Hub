import json
import time
from pathlib import Path

p = Path(r"D:\MiYouJi\config.json")
cfg = json.loads(p.read_text(encoding="utf-8-sig"))
print("before:", cfg.get("miyoushe_cooldown_until"), cfg.get("miyoushe_cooldown_hits"))
cfg["miyoushe_cooldown_until"] = time.time() + 150
cfg["miyoushe_cooldown_hits"] = 1
p.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
print("after:", cfg["miyoushe_cooldown_until"])
