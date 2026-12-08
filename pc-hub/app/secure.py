"""敏感信息保护：Windows DPAPI（当前用户）加密，失败时退化为 base64 混淆。

- encrypt_secret(plain) -> str  以 ``dpapi:`` 或 ``b64:`` 前缀的密文
- decrypt_secret(text) -> str   自动识别前缀；无法解密返回空串
- 仅本机当前 Windows 用户可解密，配置文件被拷走也无法直接读出 Cookie。
"""

from __future__ import annotations

import base64
import ctypes
import sys
from ctypes import wintypes


class _DATA_BLOB(ctypes.Structure):
    _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]


def _blob(data: bytes) -> _DATA_BLOB:
    buffer = ctypes.create_string_buffer(data, len(data))
    return _DATA_BLOB(len(data), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_char)))


def _dpapi(data: bytes, protect: bool) -> bytes | None:
    if sys.platform != "win32":
        return None
    try:
        crypt32 = ctypes.windll.crypt32
        kernel32 = ctypes.windll.kernel32
        in_blob = _blob(data)
        out_blob = _DATA_BLOB()
        if protect:
            ok = crypt32.CryptProtectData(
                ctypes.byref(in_blob), None, None, None, None, 0, ctypes.byref(out_blob)
            )
        else:
            ok = crypt32.CryptUnprotectData(
                ctypes.byref(in_blob), None, None, None, None, 0, ctypes.byref(out_blob)
            )
        if not ok:
            return None
        raw = ctypes.string_at(out_blob.pbData, out_blob.cbData)
        kernel32.LocalFree(out_blob.pbData)
        return raw
    except Exception:  # noqa: BLE001
        return None


def encrypt_secret(plain: str) -> str:
    if not plain:
        return ""
    data = plain.encode("utf-8")
    protected = _dpapi(data, True)
    if protected is not None:
        return "dpapi:" + base64.b64encode(protected).decode("ascii")
    return "b64:" + base64.b64encode(data).decode("ascii")


def decrypt_secret(stored: str) -> str:
    if not stored:
        return ""
    if stored.startswith("dpapi:"):
        raw = _dpapi(base64.b64decode(stored[6:]), False)
        return raw.decode("utf-8", "ignore") if raw else ""
    if stored.startswith("b64:"):
        try:
            return base64.b64decode(stored[4:]).decode("utf-8", "ignore")
        except Exception:  # noqa: BLE001
            return ""
    return stored
