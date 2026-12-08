# -*- coding: utf-8 -*-
"""把本地 skin_pack.bin 推到手表：分块 + ACK。

  u <len>     → 设备回 READY <len>
  c <n> + n 字节 → 设备回 OK <got>/<len>
"""
import sys
import time

import serial

PORT = sys.argv[1] if len(sys.argv) > 1 else "COM3"
PACK = sys.argv[2] if len(sys.argv) > 2 else r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\assets\pixel\skin_pack.bin"
CHUNK = 128  # 必须小于 CDC RX FIFO（256B），否则设备来不及读会丢字节

data = open(PACK, "rb").read()
print("pack", len(data), "bytes")

sp = serial.Serial(PORT, 921600, timeout=0.2)
time.sleep(1.2)
sp.reset_input_buffer()


def wait_for(token, seconds):
    t0 = time.time()
    while time.time() - t0 < seconds:
        ln = sp.readline()
        if not ln:
            continue
        t = ln.decode("utf-8", "replace").strip()
        if token in t:
            return t
    return None


sp.write(("u %d\n" % len(data)).encode())
r = wait_for("READY", 6)
if not r:
    print("没有 READY，放弃")
    sp.close()
    sys.exit(1)
print("[dev]", r)

t0 = time.time()
for off in range(0, len(data), CHUNK):
    chunk = data[off:off + CHUNK]
    sp.write(("c %d\n" % len(chunk)).encode())
    sp.flush()
    time.sleep(0.004)
    sp.write(chunk)
    sp.flush()
    ack = wait_for("OK ", 6)
    if not ack:
        print("第 %d 字节处没有 ACK，放弃" % off)
        sp.close()
        sys.exit(1)
    got = int(ack.split("OK ")[1].split("/")[0])
    if got != off + len(chunk):
        print("第 %d 字节处只收到 %d，放弃（块大小与 FIFO 不匹配）" % (off, got))
        sp.close()
        sys.exit(1)
    if off % (CHUNK * 40) == 0:
        print("[dev]", ack)

print("done in %.2fs" % (time.time() - t0))

t1 = time.time()
while time.time() - t1 < 25:
    ln = sp.readline()
    if not ln:
        continue
    t = ln.decode("utf-8", "replace").strip()
    if not t:
        continue
    if "[skin]" in t or "[cmd]" in t:
        print("[dev]", t)
    if "皮肤已重载" in t or "失败" in t:
        break
sp.close()
