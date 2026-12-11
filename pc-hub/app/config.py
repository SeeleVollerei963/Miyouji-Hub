"""Miyouji · 配置加载与持久化（config.json 与 exe 同目录）。"""
from __future__ import annotations

import json
import secrets
import sys
from pathlib import Path

from app.secure import decrypt_secret, encrypt_secret


def base_dir() -> Path:
    """打包后取 exe 所在目录，开发时取 pc-hub/ 目录。"""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


CONFIG_PATH = base_dir() / "config.json"

DEFAULTS: dict = {
    "hub_name": "Miyouji",
    "webhook_host": "127.0.0.1",
    "webhook_port": 8088,
    "ws_host": "0.0.0.0",
    "ws_port": 0,              # 0 = 系统动态分配
    "udp_port": 18000,         # 手机端监听 UDP 的端口（广播包内另含真实 WS 端口）
    "token": "",
    "auto_whitelist": True,    # 扫码首连成功后自动加入白名单
    "whitelist": [],           # 设备白名单（device 标识）
    "udp_interval": 5.0,
    "udp_include_token": True,  # UDP 广播是否携带配对令牌；关闭=只广播 地址:端口
    "queue_size": 10,
    "log_max": 100,
    "dedupe_window": 5.0,
    "miyoushe_cookie": "",
    "miyoushe_uid": "",
    "poll_interval": 1800,
    "sovits_url": "",          # 可选：本机 GPT-SoVITS HTTP 服务，手机语音经中枢转发
    "firewall_prompted": False,  # 首次启动是否已询问过防火墙放行
    "silent_start": True,      # 启动时不弹主窗，仅驻留托盘
    "status_interval": 20,     # 设备状态轮询间隔（秒）
    "status_interval_idle": 60,  # 前台全屏游戏时的轮询间隔（秒）
    "miyoushe_interval_min": 15,  # 米游社拉取间隔（分钟）
    "miyoushe_jitter_sec": 60,     # 拉取抖动（秒）：±N 秒，规格要求 60
    "miyoushe_cooldown_sec": 600,  # 触发 1034 后暂停时长（秒）：规格要求 10 分钟
    "miyoushe_salt": "",           # 账号接口 DS 盐值，留空=内置默认
    "miyoushe_ds_salt": "",        # 便笺接口 DS 盐值，留空=与 miyoushe_salt 一致
    "miyoushe_app_version": "",    # UA / x-rpc-app_version，留空=内置默认
    "miyoushe_expired": False,     # Cookie 是否已失效（-100），UI/手机据此提示重新绑定
    "hub_id": "",                  # 中枢唯一标识（写入 UDP 广播，手机只认它）
    "lan_allow": [],           # 可选：允许连接的 IP 前缀（如 "192.168.1."），空=不限制
    "ws_encrypt": True,        # WebSocket 应用层 AES-GCM（手机 1.09+）
    "min_phone_code": 0,       # 双端锁：手机 versionCode 低于此值将被拒连
    "min_phone_name": "",      # 提示用语义版本，如 1.9.1
    "ws_bad_tries": 5,         # 连续鉴权失败次数阈值
    "ws_ban_seconds": 600,     # 超阈值后的封禁时长
}


def _save(cfg: dict) -> None:
    try:
        clean = {k: v for k, v in cfg.items() if not k.startswith("_")}
        # Token 与 Cookie 落盘一律加密（DPAPI，当前 Windows 用户可解密）
        token = clean.pop("token", "")
        if token:
            clean["token_enc"] = encrypt_secret(token)
        cookie = clean.pop("miyoushe_cookie", "")
        if cookie:
            clean["miyoushe_cookie_enc"] = encrypt_secret(cookie)
        raw = clean.pop("miyoushe_raw_cookie", "")
        if raw:
            clean["miyoushe_raw_cookie_enc"] = encrypt_secret(raw)
        CONFIG_PATH.write_text(json.dumps(clean, ensure_ascii=False, indent=2), "utf-8")
    except Exception as exc:  # 只读目录等情况不致命
        print(f"[config] 保存失败: {exc}")


def load() -> dict:
    cfg = dict(DEFAULTS)
    try:
        if CONFIG_PATH.exists():
            cfg.update(json.loads(CONFIG_PATH.read_text("utf-8")) or {})
    except Exception as exc:
        print(f"[config] 读取失败，使用默认值: {exc}")
    tenc = cfg.pop("token_enc", "")
    if tenc:
        cfg["token"] = decrypt_secret(tenc)
    enc = cfg.pop("miyoushe_cookie_enc", "")
    if enc:
        cfg["miyoushe_cookie"] = decrypt_secret(enc)
    renc = cfg.pop("miyoushe_raw_cookie_enc", "")
    if renc:
        cfg["miyoushe_raw_cookie"] = decrypt_secret(renc)
    if not cfg.get("token"):
        cfg["token"] = secrets.token_hex(3).upper()
    if not str(cfg.get("hub_id") or "").strip():
        cfg["hub_id"] = "HUB" + secrets.token_hex(3).upper()
    cfg["_path"] = str(CONFIG_PATH)
    # 首次运行 / 旧版明文 Token：立即迁移为加密落盘
    if (not CONFIG_PATH.exists()) or (not tenc and cfg.get("token")):
        _save(cfg)
    return cfg


def save(cfg: dict) -> None:
    _save(cfg)
