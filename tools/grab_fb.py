import sys
import time

import numpy as np
import serial

W, H = 410, 502
NEED = W * H * 2
HEADER = b"[fbraw] 410 502"
END = b"[fbraw] end"

port = sys.argv[1] if len(sys.argv) > 1 else "COM3"
out = sys.argv[2] if len(sys.argv) > 2 else "docs/v2/pages/test.bin"

sp = serial.Serial(port, 921600, timeout=0.2)
time.sleep(0.4)
sp.reset_input_buffer()

sp.write(b"G\n")
buf = bytearray()
t0 = time.time()
while time.time() - t0 < 240:
    chunk = sp.read(65536)
    if chunk:
        buf += chunk
        if END in buf[-(len(END) + 64):]:
            break
    if HEADER in buf and END in buf[buf.find(HEADER):]:
        # 结束标记出现在头部之后
        if buf.rfind(END) > buf.find(HEADER):
            break
sp.close()

raw = bytes(buf)
open(out, "wb").write(raw)
i = raw.find(HEADER)
k = raw.rfind(END)
print("bytes", len(raw), "header", i, "end", k, "took", round(time.time() - t0, 1))
if i >= 0 and k > i:
    body = raw[i + len(HEADER):k]
    body = body.lstrip(b"\r\n")
    print("payload", len(body))
    if len(body) >= NEED:
        a = np.frombuffer(body[:NEED], dtype="<u2").reshape(H, W)
        img = np.stack([((a >> 11) & 0x1F) << 3, ((a >> 5) & 0x3F) << 2, (a & 0x1F) << 3], -1).astype(
            np.uint8
        )
        from PIL import Image

        Image.fromarray(img).save(out.replace(".bin", ".png"))
        print("png written")
