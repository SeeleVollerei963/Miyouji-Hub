import base64
import json
import urllib.request
from pathlib import Path

image = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\screenshots\ui130_stack4.png")
payload = {
    "event": "notify.screenshot",
    "message": "配置组截图测试 · 设置卡片实图",
    "priority": "high",
    "screenshot": base64.b64encode(image.read_bytes()).decode("ascii"),
}
request = urllib.request.Request(
    "http://127.0.0.1:8088/mock?token=seele-p0-9x7k2m",
    data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
    headers={"Content-Type": "application/json; charset=utf-8"},
)
print(urllib.request.urlopen(request, timeout=15).read().decode("utf-8"))
