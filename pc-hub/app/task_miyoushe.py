"""兼容层：原神逻辑在 app.modules.genshin，星铁在 app.modules.starrail。"""
from app.modules.genshin import (  # noqa: F401
    GAME,
    MODULE,
    GenshinPoller,
    MiyoushePoller,
    fetch_daily_note,
)
from app.modules.starrail import StarRailPoller, fetch_starrail  # noqa: F401

# DS 签名（salt + time + random 的 MD5）统一出口：salt / app_version 均可由 config.json 覆盖，
# 米哈游暗改时只改配置、无需重新打包（规格要求：算法部署在 task_miyoushe.py）。
from app.miyoushe_ds import (  # noqa: F401
    APP_VERSION_DEFAULT,
    DS_SALT_DEFAULT,
    DS_SALTS,
    app_version_of,
    ds_header,
    ds_salt_of,
    ds_sign,
    salt_of,
)
