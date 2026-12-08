"""兼容层：原神逻辑已迁移到 app.modules.genshin。"""
from app.modules.genshin import (  # noqa: F401
    GAME,
    MODULE,
    GenshinPoller,
    MiyoushePoller,
    fetch_daily_note,
)
