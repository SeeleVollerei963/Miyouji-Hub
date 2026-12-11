"""诊断包导出：把排查所需的最小信息打成一个 zip，敏感字段全部脱敏。

内容：
  meta.json       版本/构建时间/Python/系统/时区/导出时间
  config.json     脱敏后的配置（token/cookie 类字段只留长度标记）
  health.json     /health 同源的 hub.snapshot()
  logs.txt        当前日志尾部（<= 300 行）与「最近动态」内存日志尾部（<= 200 条）

用法：
  from app import diagnostics
  path = diagnostics.export(hub, cfg)          # 返回 zip 路径
"""
from __future__ import annotations

import datetime as _dt
import json
import os
import platform
import time
import zipfile
from pathlib import Path

from app import version as app_version
from app.version import VERSION_NAME, VERSION_CODE, BUILD_TIME

# 这些键一律不写明文，包内只保留占位
_SENSITIVE = (
    "token",
    "token_enc",
    "miyoushe_cookie",
    "miyoushe_cookie_enc",
    "miyoushe_raw_cookie",
    "miyoushe_raw_cookie_enc",
    "hub_token",
    "phone_token",
    "password",
)


def _redact(value, key: str = "") -> object:
    if isinstance(value, dict):
        return {k: _redact(v, k) for k, v in value.items()}
    if isinstance(value, list):
        return [_redact(v, key) for v in value]
    if key and any(s in key.lower() for s in _SENSITIVE):
        # 只对真正的密文/令牌字符串脱敏；udp_include_token 这类布尔开关保持原样
        if isinstance(value, str):
            return f"<redacted len={len(value)}>" if value else value
        return value
    return value


def _log_tail(log_path: Path | None, max_lines: int = 300) -> str:
    if not log_path or not log_path.exists():
        return ""
    try:
        with log_path.open("r", encoding="utf-8", errors="replace") as fh:
            lines = fh.readlines()
        return "".join(lines[-max_lines:])
    except Exception as exc:  # noqa: BLE001
        return f"<read failed: {exc}>\n"


def _in_memory_tail(hub, max_items: int = 200) -> list[dict]:
    try:
        with hub.lock:
            items = list(hub.logs)[-max_items:]
    except Exception:  # noqa: BLE001
        return []
    out = []
    for it in items:
        ts = it.get("ts", time.time())
        out.append(
            {
                "ts": _dt.datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S"),
                "level": it.get("level", "info"),
                "msg": it.get("msg", ""),
            }
        )
    return out


def default_dir() -> Path:
    """优先桌面，其次下载，最后用户目录。"""
    home = Path.home()
    for name in ("Desktop", "Downloads"):
        p = home / name
        if p.is_dir():
            return p
    return home


def export(hub, cfg: dict, out_dir: Path | None = None) -> Path:
    out_dir = Path(out_dir) if out_dir else default_dir()
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    target = out_dir / f"miyouji-diag-{stamp}.zip"

    meta = {
        "app": "MiyoujiHub",
        "version": VERSION_NAME,
        "version_code": VERSION_CODE,
        "build_time": BUILD_TIME,
        "python": platform.python_version(),
        "os": platform.platform(),
        "arch": platform.machine(),
        "tz": time.strftime("%z"),
        "exported_at": _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "frozen": bool(getattr(__import__("sys"), "frozen", False)),
    }

    safe_cfg = _redact(dict(cfg))
    health = {}
    try:
        health = hub.snapshot()
    except Exception as exc:  # noqa: BLE001
        health = {"error": str(exc)}

    log_path = None
    try:
        log_path = hub._log_path()
    except Exception:  # noqa: BLE001
        pass

    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("meta.json", json.dumps(meta, ensure_ascii=False, indent=2))
        zf.writestr("config.json", json.dumps(safe_cfg, ensure_ascii=False, indent=2))
        zf.writestr("health.json", json.dumps(health, ensure_ascii=False, indent=2, default=str))
        zf.writestr("logs.txt", _log_tail(log_path))
        zf.writestr(
            "events.json",
            json.dumps(_in_memory_tail(hub), ensure_ascii=False, indent=2, default=str),
        )
        zf.writestr(
            "README.txt",
            "Miyouji 诊断包\n"
            "- config.json：已脱敏，token/cookie 只保留长度标记\n"
            "- logs.txt：当前日志文件尾部 300 行\n"
            "- events.json：应用内「最近动态」尾部 200 条\n"
            "- health.json：与 /health 同源的运行态快照\n",
        )
    return target


def main() -> int:  # 便于命令行自检：python -m app.diagnostics
    from app import config as config_mod
    from app.hub import Hub

    cfg = config_mod.load()
    hub = Hub(cfg)
    path = export(hub, cfg)
    print(path)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
