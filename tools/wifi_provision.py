# -*- coding: utf-8 -*-
"""把手表接上 PC 的移动热点，并验证 BLE + WiFi 同时在线的双待。"""
import time

import serial

PORT = "COM3"
SSID = "YANG 0410"
PWD = "6D4g9^69"
HOST = "192.168.137.1:8088"
TOKEN = "seele-p0-9x7k2m"

sp = serial.Serial(PORT, 115200, timeout=0.4)
time.sleep(0.4)
sp.reset_input_buffer()


def send(cmd: str, wait: float = 0.6) -> None:
    print(">>", cmd)
    sp.write((cmd + "\n").encode())
    time.sleep(wait)
    while True:
        ln = sp.readline()
        if not ln:
            break
        print("   ", ln.decode("utf-8", "replace").rstrip())


send(f'n "{SSID}" {PWD}', 1.0)
send(f"H {HOST}")
send(f"K {TOKEN}")
print("……等 WiFi 关联 + 首次 /events ……")
t0 = time.time()
while time.time() - t0 < 30:
    ln = sp.readline()
    if ln:
        txt = ln.decode("utf-8", "replace").rstrip()
        if txt:
            print("   ", txt)
    if time.time() - t0 > 12 and int(time.time() - t0) % 6 == 0:
        pass

send("i", 1.2)
sp.close()
print("done")
