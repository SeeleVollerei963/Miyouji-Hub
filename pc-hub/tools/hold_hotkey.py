"""临时工具：占住 Ctrl+Alt+M，用来验证中枢的备用热键回退。

用法：python tools/hold_hotkey.py [秒数]
"""
import ctypes
import sys
import time

MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
MOD_NOREPEAT = 0x4000

secs = int(sys.argv[1]) if len(sys.argv) > 1 else 60
u = ctypes.windll.user32
ok = u.RegisterHotKey(None, 0xB0FF, MOD_CONTROL | MOD_ALT | MOD_NOREPEAT, ord("M"))
print(f"hold Ctrl+Alt+M -> {bool(ok)}", flush=True)
try:
    time.sleep(secs)
finally:
    if ok:
        u.UnregisterHotKey(None, 0xB0FF)
