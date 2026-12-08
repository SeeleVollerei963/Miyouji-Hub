"""全局热键（Win32 RegisterHotKey），支持自定义组合与窗口句柄注册。

组合格式：Ctrl+Alt+M / Ctrl+Shift+F1 / Alt+F9 …
"""
from __future__ import annotations

import ctypes
import ctypes.wintypes as wt

from PySide6.QtCore import QAbstractNativeEventFilter, QObject

WM_HOTKEY = 0x0312
MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
MOD_WIN = 0x0008
MOD_NOREPEAT = 0x4000

HOTKEY_ID = 0xB001

_KEYS = {
    "CTRL": (MOD_CONTROL, 0),
    "CONTROL": (MOD_CONTROL, 0),
    "ALT": (MOD_ALT, 0),
    "SHIFT": (MOD_SHIFT, 0),
    "WIN": (MOD_WIN, 0),
}


def parse_hotkey(spec: str) -> tuple[int, int] | None:
    """把 'Ctrl+Alt+M' 解析成 (modifiers, vk)，失败返回 None。"""
    parts = [p.strip().upper() for p in (spec or "").split("+") if p.strip()]
    if not parts:
        return None
    mods = 0
    vk = 0
    for p in parts:
        if p in _KEYS:
            mods |= _KEYS[p][0]
            continue
        if len(p) == 1 and p.isalnum():
            vk = ord(p)
        elif p.startswith("F") and p[1:].isdigit() and 1 <= int(p[1:]) <= 24:
            vk = 0x70 + int(p[1:]) - 1
        elif p in ("SPACE", "TAB", "ESC", "ENTER", "DELETE", "HOME", "END", "PGUP", "PGDN"):
            vk = {
                "SPACE": 0x20, "TAB": 0x09, "ESC": 0x1B, "ENTER": 0x0D,
                "DELETE": 0x2E, "HOME": 0x24, "END": 0x23, "PGUP": 0x21, "PGDN": 0x22,
            }[p]
        else:
            return None
    if not vk:
        return None
    return mods, vk


def format_hotkey(mods: int, vk: int) -> str:
    names = []
    if mods & MOD_CONTROL:
        names.append("Ctrl")
    if mods & MOD_ALT:
        names.append("Alt")
    if mods & MOD_SHIFT:
        names.append("Shift")
    if mods & MOD_WIN:
        names.append("Win")
    if 0x70 <= vk <= 0x87:
        key = f"F{vk - 0x70 + 1}"
    elif 0x41 <= vk <= 0x5A or 0x30 <= vk <= 0x39:
        key = chr(vk)
    else:
        key = {0x20: "Space", 0x09: "Tab", 0x1B: "Esc", 0x0D: "Enter", 0x2E: "Delete",
               0x24: "Home", 0x23: "End", 0x21: "PgUp", 0x22: "PgDn"}.get(vk, hex(vk))
    names.append(key)
    return "+".join(names)


class _Filter(QAbstractNativeEventFilter):
    def __init__(self, owner: "GlobalHotkey") -> None:
        super().__init__()
        self.owner = owner

    def nativeEventFilter(self, event_type, message):  # noqa: N802
        try:
            msg = wt.MSG.from_address(int(message))
        except Exception:  # noqa: BLE001
            return False, 0
        if msg.message == WM_HOTKEY and int(msg.wParam) == HOTKEY_ID:
            self.owner.on_trigger()
            return True, 0
        return False, 0


class GlobalHotkey(QObject):
    """注册一个全局热键；优先绑定窗口句柄，失败再退回线程级注册。"""

    def __init__(self, callback, app, hwnd_provider=None) -> None:
        super().__init__()
        self.callback = callback
        self.app = app
        self.hwnd_provider = hwnd_provider
        self.spec = ""
        self.mode = ""
        self.last_error = 0
        self._registered = False
        self._hwnd = 0
        self._filter = _Filter(self)

    def on_trigger(self) -> None:
        try:
            self.callback()
        except Exception:  # noqa: BLE001
            pass

    def register(self, spec: str) -> tuple[bool, str]:
        self.unregister()
        parsed = parse_hotkey(spec)
        if not parsed:
            return False, f"无法识别的热键：{spec}"
        mods, vk = parsed
        attempts: list[tuple[str, int]] = []
        try:
            if self.hwnd_provider is not None:
                hwnd = int(self.hwnd_provider() or 0)
                if hwnd:
                    attempts.append(("window", hwnd))
        except Exception:  # noqa: BLE001
            pass
        attempts.append(("thread", 0))

        last = 0
        for mode, hwnd in attempts:
            try:
                ctypes.set_last_error(0)
                ok = bool(
                    ctypes.windll.user32.RegisterHotKey(
                        hwnd if hwnd else None, HOTKEY_ID, mods | MOD_NOREPEAT, vk
                    )
                )
                last = ctypes.get_last_error()
            except Exception:  # noqa: BLE001
                ok = False
            if ok:
                try:
                    self.app.installNativeEventFilter(self._filter)
                except Exception:  # noqa: BLE001
                    pass
                self._registered = True
                self._hwnd = hwnd
                self.mode = mode
                self.spec = spec
                self.last_error = 0
                return True, f"已注册 {spec}（{mode}）"
        self.last_error = last
        reason = "已被其他程序占用" if last == 1409 else f"系统拒绝（code {last}）"
        return False, f"{spec} 注册失败：{reason}"

    def unregister(self) -> None:
        if not self._registered:
            return
        try:
            ctypes.windll.user32.UnregisterHotKey(self._hwnd or None, HOTKEY_ID)
        except Exception:  # noqa: BLE001
            pass
        try:
            self.app.removeNativeEventFilter(self._filter)
        except Exception:  # noqa: BLE001
            pass
        self._registered = False
        self.mode = ""
