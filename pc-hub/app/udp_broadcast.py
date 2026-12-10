"""UDP 局域网广播：MIYOUJI_HUB:IP:WS端口:Token，默认每 5 秒一次。

广播目标 = 255.255.255.255 + 每个网卡的定向广播地址（避开虚拟网卡）。
"""
from __future__ import annotations

import ipaddress
import socket
import threading
import time

import psutil

PREFIX = "MIYOUJI_HUB"


def primary_ipv4() -> str:
    """取默认路由出口 IP；失败则回退到 psutil 的第一个非回环地址。"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
        finally:
            s.close()
        if ip and not ip.startswith("127."):
            return ip
    except OSError:
        pass
    try:
        for name, addrs in psutil.net_if_addrs().items():
            if name.lower().startswith(("vethernet", "vmware", "virtualbox", "loopback", "veth")):
                continue
            for a in addrs:
                if a.family == socket.AF_INET and not a.address.startswith("127."):
                    return a.address
    except Exception:
        pass
    return ""


def broadcast_targets() -> list[str]:
    targets = {"255.255.255.255"}
    try:
        for name, addrs in psutil.net_if_addrs().items():
            if name.lower().startswith(("vethernet", "vmware", "virtualbox", "loopback", "veth")):
                continue
            for a in addrs:
                if a.family != socket.AF_INET or not a.netmask:
                    continue
                try:
                    net = ipaddress.IPv4Network(f"{a.address}/{a.netmask}", strict=False)
                except ValueError:
                    continue
                if net.prefixlen >= 31:
                    continue
                targets.add(str(net.broadcast_address))
                if net.is_private:
                    targets.add(f"{a.address.rsplit('.', 1)[0]}.255")
    except Exception:
        pass
    return sorted(targets)


class Broadcaster:
    def __init__(self, hub, cfg) -> None:
        self.hub = hub
        self.cfg = cfg
        self.stop = threading.Event()
        self._thread: threading.Thread | None = None
        self.sent = 0
        self.last_error = ""

    def start(self) -> None:
        self._thread = threading.Thread(target=self._run, name="hub-udp", daemon=True)
        self._thread.start()

    def stop_now(self) -> None:
        self.stop.set()

    def payload(self) -> bytes:
        include = bool(self.cfg.get("udp_include_token", True))
        token = str(self.cfg.get("token", "")) if include else ""
        hub_id = str(self.cfg.get("hub_id") or "").strip()
        # 5 段：MIYOUJI_HUB:IP:WS端口:Token:中枢ID（手机记住中枢 ID，防串台）
        return f"{PREFIX}:{self.hub.local_ip}:{self.hub.ws_port}:{token}:{hub_id}".encode("utf-8")

    def _run(self) -> None:
        interval = float(self.cfg.get("udp_interval", 5.0))
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        except OSError as exc:
            self.hub.log(f"UDP 广播初始化失败：{exc}", "error")
            return
        try:
            targets = broadcast_targets()
            extra = str(self.cfg.get("last_phone_ip") or "").strip()
            self.hub.log(
                f"UDP 广播已启动（端口 {self.cfg.get('udp_port')}，目标 {len(targets)} 个网段"
                + (f"，单播兜底 {extra}" if extra else "") + "）"
            )
            while not self.stop.is_set():
                if self.hub.ws_port:
                    data = self.payload()
                    port = int(self.cfg.get("udp_port", 18000))
                    dsts = list(broadcast_targets())
                    extra = str(self.cfg.get("last_phone_ip") or "").strip()
                    if extra and extra not in dsts:
                        dsts.append(extra)
                    for t in dsts:
                        try:
                            sock.sendto(data, (t, port))
                            self.sent += 1
                        except OSError as exc:
                            self.last_error = str(exc)
                self.stop.wait(interval)
        finally:
            sock.close()
