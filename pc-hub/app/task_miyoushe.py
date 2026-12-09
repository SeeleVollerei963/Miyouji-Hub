"""兼容层：原神逻辑在 app.modules.genshin，星铁在 app.modules.starrail。"""
from app.modules.genshin import (  # noqa: F401
    GAME,
    MODULE,
    GenshinPoller,
    MiyoushePoller,
    fetch_daily_note,
)
from app.modules.starrail import StarRailPoller, fetch_starrail  # noqa: F401
