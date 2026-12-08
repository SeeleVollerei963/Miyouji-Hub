"""扫码配对：二维码内容即 UDP 广播同一格式 MIYOUJI_HUB:IP:WS端口:Token。"""
from __future__ import annotations

import io

import qrcode


def pairing_text(ip: str, ws_port: int, token: str) -> str:
    return f"MIYOUJI_HUB:{ip}:{ws_port}:{token}"


def qr_png(text: str, box_size: int = 8) -> bytes:
    qr = qrcode.QRCode(version=None, box_size=box_size, border=3, error_correction=qrcode.constants.ERROR_CORRECT_M)
    qr.add_data(text)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0b0b0b", back_color="white").convert("RGB")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
