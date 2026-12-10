"""米游社 DS 签名（salt + time + random，MD5）——配置可覆盖，官方暗改不用重新打包。

米游社接口要求请求头 `DS` = `t,r,md5("salt=<salt>&t=<t>&r=<r>&b=<body>&q=<query>")`。
salt 与 app_version 都放在 config.json：
  - miyoushe_salt        账号接口/便笺接口使用的盐值（旧版接口）
  - miyoushe_ds_salt     便笺接口（dailyNote）单独盐值，留空则与 miyoushe_salt 一致
  - miyoushe_app_version 请求头 x-rpc-app_version / UA 里的 miHoYoBBS 版本号

入口（`app/task_miyoushe.py` 也会 re-export 这些名字，便于按模块位置引用）：
  - salt_of(cfg) / app_version_of(cfg)
  - ds_sign(query, salt=None, cfg=None)
  - ds_header(cfg, query)
"""
from __future__ import annotations

import hashlib
import random
import string
import time

# 2026-12 抓包得到的默认值；官方升级只需改 config.json 里的 miyoushe_salt / miyoushe_app_version
DS_SALT_DEFAULT = "xV8v4Qu54lUKrEYFZkJhB8cuOh9Asafs"
DS_SALTS = (
    "xV8v4Qu54lUKrEYFZkJhB8cuT6hJMBW9",
    "xV8v4Qu54lUKrEYFZkJhB8cuOh9Asafs",
)
APP_VERSION_DEFAULT = "2.92.0"


def salt_of(cfg) -> str:
    value = str((cfg or {}).get("miyoushe_salt") or "").strip()
    return value or DS_SALT_DEFAULT


def ds_salt_of(cfg) -> str:
    """便笺接口单独盐值，缺省回落到通用 salt。"""
    value = str((cfg or {}).get("miyoushe_ds_salt") or "").strip()
    return value or salt_of(cfg)


def app_version_of(cfg) -> str:
    value = str((cfg or {}).get("miyoushe_app_version") or "").strip()
    return value or APP_VERSION_DEFAULT


def ds_sign(query: str = "", salt: str | None = None, cfg=None) -> str:
    """生成 DS 头：`t,r,md5(salt&t&r&b&q)`。"""
    use_salt = (salt or "").strip() or (ds_salt_of(cfg) if cfg is not None else DS_SALT_DEFAULT)
    t = str(int(time.time()))
    r = "".join(random.choices(string.ascii_lowercase + string.digits, k=6))
    raw = f"salt={use_salt}&t={t}&r={r}&b=&q={query}"
    return f"{t},{r},{hashlib.md5(raw.encode('utf-8')).hexdigest()}"


def ds_header(cfg, query: str = "") -> str:
    salt = str((cfg or {}).get("miyoushe_ds_salt") or "").strip()
    return ds_sign(query, salt=salt or None, cfg=cfg)
