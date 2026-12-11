"""更新检查：GitHub Releases 作为 latestVersion 来源。

服务端双阈值：minVersion（兜底常量，代码内置）+ latestVersion（release tag）。
灰度/回滚由服务端改 latestVersion 指针完成，不改客户端版本号。
"""
from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Any

import requests

from . import version


def _dbg(msg: str) -> None:
    if not os.environ.get("MIYOUJI_UPD_DEBUG"):
        return
    try:
        import tempfile

        with open(os.path.join(tempfile.gettempdir(), "miyouji_upd.log"), "a", encoding="utf-8") as fh:
            fh.write(f"{time.strftime('%H:%M:%S')} {msg}\n")
    except Exception:  # noqa: BLE001
        pass


def _get(url: str, timeout: float, **kw):
    """GET 带容错：本地代理（Steam++/Clash 等 MITM）会替换证书，
    默认校验证书必失败；仅在 SSL 校验失败时降级为 verify=False 重试一次。"""
    _dbg(f"GET {url}")
    try:
        r = requests.get(url, timeout=timeout, **kw)
        _dbg(f"OK {r.status_code} {url}")
        return r
    except requests.exceptions.SSLError as exc:
        _dbg(f"SSL {exc}")
        try:
            import urllib3

            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        except Exception:  # noqa: BLE001
            pass
        r = requests.get(url, timeout=timeout, verify=False, **kw)
        _dbg(f"OK(retry) {r.status_code} {url}")
        return r


def fetch_latest(timeout: float = 8.0) -> dict[str, Any] | None:
    sim = os.environ.get("MIYOUJI_UPDATE_SIM")
    if sim and os.path.exists(sim):
        try:
            import json as _json
            with open(sim, "r", encoding="utf-8") as fh:
                data = _json.load(fh)
            data.setdefault("source", "sim")
            return data
        except Exception:
            pass
    """优先读 version.json（云控 latest/min/灰度），失败再回退 GitHub Releases。"""
    try:
        # 加时间戳参数 + no-cache，穿透 raw.githubusercontent 的 5 分钟 CDN 缓存，
        # 否则刚发布后「检查更新」会短暂读到旧 latestVersion。
        r = _get(version.CONFIG_RAW, timeout, params={"_": int(time.time())},
                 headers={"Cache-Control": "no-cache", "Pragma": "no-cache"})
        if r.status_code == 200:
            cfg = r.json() or {}
            latest = str(cfg.get("latestVersion") or "").strip()
            if latest:
                return {
                    "latest": latest,
                    "min": str(cfg.get("minVersion") or version.MIN_SUPPORTED),
                    "channel": str(cfg.get("channel") or "stable"),
                    "gradation": list(cfg.get("gradation") or []),
                    "notes": (cfg.get("notes") or "").strip(),
                    "url": version.release_page(),
                    "name": f"Miyouji Hub {latest}",
                    "body": (cfg.get("notes") or "").strip(),
                    "minPhoneVersion": str(cfg.get("minPhoneVersion") or "").strip(),
                    "minPhoneCode": int(cfg.get("minPhoneCode") or 0),
                    "prerelease": version.is_prerelease(latest),
                }
    except Exception:  # noqa: BLE001
        pass
    try:
        r = _get(
            version.latest_api(),
            timeout,
            params={"_": int(time.time())},
            headers={"Accept": "application/vnd.github+json", "Cache-Control": "no-cache"},
        )
        if r.status_code != 200:
            return None
        d = r.json()
    except Exception:  # noqa: BLE001
        return None
    tag = str(d.get("tag_name") or "").lstrip("v")
    if not tag:
        return None
    return {
        "latest": tag,
        "min": version.MIN_SUPPORTED,
        "url": d.get("html_url") or version.release_page(),
        "name": d.get("name") or tag,
        "body": (d.get("body") or "").strip(),
        "prerelease": bool(d.get("prerelease")) or version.is_prerelease(tag),
    }


_APP_CACHE: dict[str, Any] = {"at": 0.0, "info": None}


def fetch_app_info(timeout: float = 8.0) -> dict[str, Any] | None:
    """version.json 里的手机端字段：appLatestVersion / appMinVersion（10 分钟缓存）。"""
    now = time.time()
    if _APP_CACHE["info"] is not None and now - _APP_CACHE["at"] < 600:
        return _APP_CACHE["info"]
    try:
        r = _get(version.CONFIG_RAW, timeout, params={"_": int(now)}, headers={"Cache-Control": "no-cache"})
        cfg = r.json()
    except Exception:
        return _APP_CACHE["info"]
    latest = str(cfg.get("appLatestVersion") or "").strip()
    minimum = str(cfg.get("appMinVersion") or "").strip()
    if not latest and not minimum:
        return _APP_CACHE["info"]
    info = {"latest": latest, "min": minimum,
            "url": f"https://github.com/{version.REPO}/releases/latest"}
    _APP_CACHE.update({"at": now, "info": info})
    return info


def evaluate(local: str, info: dict[str, Any], snooze_until: float = 0, now: float | None = None) -> dict[str, Any]:
    now = time.time() if now is None else now
    min_v = info.get("min") or version.MIN_SUPPORTED
    latest = info["latest"]
    if version.compare(local, min_v) < 0:
        return {"action": "force", "latest": latest, "url": info["url"], "reason": f"本地 {local} 低于最低支持版本 {min_v}"}
    if version.compare(local, latest) >= 0:
        return {"action": "none", "latest": latest, "url": info["url"], "reason": "已是最新"}
    if info.get("prerelease") and version.CHANNEL == "stable":
        return {"action": "none", "latest": latest, "url": info["url"], "reason": "发现预发布版本，稳定通道不提示"}
    if snooze_until and now < snooze_until:
        return {"action": "none", "latest": latest, "url": info["url"], "reason": "已选择稍后"}
    return {"action": "prompt", "latest": latest, "url": info["url"], "reason": f"发现新版本 {latest}"}


def fetch_assets(tag: str, timeout: float = 10.0) -> list[dict[str, Any]]:
    """列出某个 release 的资产（用于应用内下载安装包）。

    GitHub release 的 tag 一律带 `v` 前缀（v0.4.34），而 version.json 里的
    latestVersion 是裸版本号（0.4.34）——直接拼 tags/{tag} 会 404，
    导致「立即更新」永远退化成打开浏览器。这里两种写法都试。
    """
    candidates = [tag]
    if not tag.startswith("v"):
        candidates.append("v" + tag)
    for t in candidates:
        try:
            r = _get(
                f"https://api.github.com/repos/{version.REPO}/releases/tags/{t}",
                timeout,
                headers={"Accept": "application/vnd.github+json"},
            )
            if r.status_code == 200:
                return list(r.json().get("assets") or [])
        except Exception:  # noqa: BLE001
            continue
    return []


def download(url: str, dest: str, on_progress=None, timeout: float = 60.0) -> bool:
    """流式下载，on_progress(done_bytes, total_bytes)。"""
    try:
        with _get(url, timeout, stream=True) as r:
            r.raise_for_status()
            total = int(r.headers.get("Content-Length") or 0)
            done = 0
            Path(dest).parent.mkdir(parents=True, exist_ok=True)
            with open(dest, "wb") as f:
                for chunk in r.iter_content(256 * 1024):
                    if not chunk:
                        continue
                    f.write(chunk)
                    done += len(chunk)
                    if on_progress:
                        on_progress(done, total)
        return True
    except Exception:  # noqa: BLE001
        return False


def download_verified(url: str, dest: str, digest: str = "", on_progress=None,
                      timeout: float = 60.0) -> str:
    """下载并按 GitHub asset digest 校验；成功返回空字符串，失败返回原因。"""
    if not download(url, dest, on_progress, timeout):
        return "下载失败（网络异常或超时）"
    want = (digest or "").split(":", 1)[-1].strip().lower()
    if not want:
        return ""
    import hashlib
    h = hashlib.sha256()
    try:
        with open(dest, "rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
    except Exception as exc:  # noqa: BLE001
        return f"校验读取失败：{type(exc).__name__}"
    got = h.hexdigest()
    if got != want:
        try:
            os.remove(dest)
        except Exception:  # noqa: BLE001
            pass
        return f"安装包校验失败（期望 {want[:12]}…，实际 {got[:12]}…）"
    return ""


def cleanup_old_installers(keep: str = "") -> None:
    """删掉临时目录里除当前安装包以外的历史安装包。"""
    import glob
    import tempfile
    for path in glob.glob(os.path.join(tempfile.gettempdir(), "MiyoujiHub.Install.*.exe")):
        if keep and os.path.abspath(path) == os.path.abspath(keep):
            continue
        try:
            os.remove(path)
        except Exception:  # noqa: BLE001
            pass


def apply_remote_min_phone(cfg: dict) -> bool:
    """把 version.json 的 minPhoneVersion/minPhoneCode 落到本地配置（远端可调）。"""
    info = fetch_latest()
    if not info:
        return False
    name = str(info.get("minPhoneVersion") or "").strip()
    code = int(info.get("minPhoneCode") or 0)
    if not name and code <= 0:
        return False
    changed = False
    if name and cfg.get("min_phone_name") != name:
        cfg["min_phone_name"] = name
        changed = True
    if code > 0 and int(cfg.get("min_phone_code") or 0) != code:
        cfg["min_phone_code"] = code
        changed = True
    return changed
