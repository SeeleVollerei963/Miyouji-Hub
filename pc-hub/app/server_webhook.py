"""Flask Webhook 服务：BetterGI → POST /bettergi → 去重 → 入队/转发。"""
from __future__ import annotations

import logging

from flask import Flask, Response, jsonify, request

import requests


def create_app(hub, cfg):
    app = Flask("miyouji-hub")
    app.logger.setLevel(logging.ERROR)
    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    app.config["JSON_AS_ASCII"] = False

    @app.post("/bettergi")
    def bettergi():
        data = request.get_json(silent=True)
        if data is None:
            data = {k: v for k, v in request.form.items()}
        if not isinstance(data, dict) or not data:
            return jsonify(ok=False, error="empty payload"), 400
        res = hub.ingest(data)
        return jsonify(ok=True, **res)

    @app.route("/automation/<game>", methods=["POST", "GET"])
    def automation(game: str):
        """三月七小助手等自动化插件的通用 WebHook：任何 JSON/表单/纯文本都收。"""
        raw_text = request.get_data(as_text=True) or ""
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            data = {k: v for k, v in request.form.items()} or {}
        title = str(data.get("title") or data.get("subject") or data.get("message") or "").strip()
        content = str(data.get("content") or data.get("body") or data.get("text") or "").strip()
        if not title and not content:
            title = "星铁自动化"
            content = raw_text[:280].strip() or "（空推送）"
        hub.set_automation(game, title, content[:280])
        hub.log(f"自动化推送[{game}]：{title}", "info")
        n = hub.broadcast({"type": "automation", "game": game, "title": title, "content": content[:280]})
        return jsonify(ok=True, clients=n, game=game)

    def _proc_stats() -> dict:
        try:
            import psutil

            p = psutil.Process()
            return {
                "rss_mb": round(p.memory_info().rss / 1048576, 1),
                "cpu": p.cpu_percent(interval=None),
                "threads": p.num_threads(),
            }
        except Exception:  # noqa: BLE001
            return {"rss_mb": None, "cpu": None, "threads": None}

    @app.get("/health")
    def health():
        snap = hub.snapshot()
        st = snap["stats"]
        return jsonify(
            ok=True,
            clients=len(snap["clients"]),
            queue=snap["queue"],
            ws_port=snap["ws_port"],
            recv=st["recv"],
            dup=st["dup"],
            sent=st["sent"],
            phone=st["phone"],
            resin=st["resin"],
            bgi=st["bgi"],
            max_resin=st.get("max_resin"),
            tasks=st.get("tasks"),
            expedition=st.get("expedition"),
            proc=_proc_stats(),
            miyoushe={"ok_at": st.get("miyoushe_ok_at"), "error": st.get("miyoushe_error")},
            fatal=snap["fatal"],
            automation=st.get("automation", {}),
            starrail=st.get("starrail", {}),
        )

    @app.get("/pairing")
    def pairing():
        return jsonify(ok=True, ip=hub.local_ip, port=hub.ws_port, token=cfg["token"])

    @app.post("/phone/unlock")
    def phone_unlock():
        """本机调试/托盘之外的备用入口：向已连接手机下发 unlock_phone。"""
        if request.remote_addr not in ("127.0.0.1", "::1"):
            return jsonify(ok=False, error="local only"), 403
        # 二次校验：必须携带中枢 Token（防止本机其它脚本静默解锁手机）
        if str(request.headers.get("X-Hub-Token", "")) != str(cfg.get("token", "")):
            hub.log("拒绝 unlock_phone：缺少或错误的 X-Hub-Token", "warn")
            return jsonify(ok=False, error="bad token"), 401
        n = hub.broadcast({"type": "unlock_phone", "ts": __import__("time").time()})
        hub.log("已向手机发送强制解锁指令" if n else "手机未连接，无法下发解锁指令", "info" if n else "warn")
        return jsonify(ok=bool(n), clients=n)

    @app.post("/tts")
    def tts_proxy():
        """可选：把手机端 /tts 语音请求转发到本机 GPT-SoVITS（config.json: sovits_url）。"""
        if request.args.get("token", "") not in ("", cfg["token"]):
            return jsonify(ok=False, error="bad token"), 403
        url = str(cfg.get("sovits_url") or "").strip()
        if not url:
            return jsonify(ok=False, error="未配置 sovits_url"), 503
        payload = request.get_json(silent=True) or {}
        try:
            r = requests.post(url.rstrip("/") + "/tts", json=payload, timeout=45)
        except Exception as exc:
            hub.log(f"语音转发失败：{exc}", "warn")
            return jsonify(ok=False, error=str(exc)), 502
        if r.status_code != 200:
            hub.log(f"语音服务返回 {r.status_code}", "warn")
            return jsonify(ok=False, error=f"sovits {r.status_code}"), 502
        return Response(
            r.content,
            mimetype=r.headers.get("Content-Type", "audio/wav"),
        )

    return app
