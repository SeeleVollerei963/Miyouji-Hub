"""WebSocket 应用层加密（AES-256-GCM）。

密钥由中枢 Token 派生（SHA-256），手机与 PC 共享同一 Token，因此无需再传密钥。
帧格式：ENC1:<base64(nonce[12] + ciphertext + tag)>；未加密帧保持原样，便于兼容旧手机。
"""
from __future__ import annotations

import base64
import hashlib
import os

PREFIX = "ENC1:"


def _key(token: str) -> bytes:
    return hashlib.sha256(("miyouji-hub:" + str(token)).encode("utf-8")).digest()


def encrypt(token: str, plain: str) -> str:
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM

        nonce = os.urandom(12)
        ct = AESGCM(_key(token)).encrypt(nonce, plain.encode("utf-8"), PREFIX.encode())
        return PREFIX + base64.b64encode(nonce + ct).decode("ascii")
    except Exception:  # noqa: BLE001  缺少 cryptography 时降级明文
        return plain


def decrypt(token: str, frame: str) -> str:
    if not frame.startswith(PREFIX):
        return frame
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    raw = base64.b64decode(frame[len(PREFIX):])
    nonce, ct = raw[:12], raw[12:]
    return AESGCM(_key(token)).decrypt(nonce, ct, PREFIX.encode()).decode("utf-8")
