# -*- coding: utf-8 -*-
"""把 serial_help() 整段替换为干净 UTF-8 文本（按行号定位，避免匹配乱码）。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"

NEW = [
    "// ---------- 串口调试台（上板标定用，不必改代码重烧） ----------",
    "static void serial_help() {",
    '  Serial.println("命令：");',
    '  Serial.println("  b <0-100>   设亮度百分比（例：b 55）");',
    '  Serial.println("  w           亮度扫描：0%→100% 每档 5%、1.2 秒");',
    '  Serial.println("  d           开关触摸调试（串口打印 + 屏上回显坐标）");',
    '  Serial.println("  c           四点标定：依次点 左上/右上/左下/右下");',
    '  Serial.println("  p <0-4>     跳页：0 表盘 1 树脂 2 事件 3 语音 4 皮肤");',
    '  Serial.println("  a           亮屏/熄屏(AOD) 切换");',
    '  Serial.println("  s           重新显示开机自检页");',
    '  Serial.println("  h           回到表盘并关闭所有浮层");',
    '  Serial.println("  i           打印状态（内存/自检/电量/连接）");',
    '  Serial.println("  G           导出整帧帧缓冲（[fbraw] 头 + 像素 + end）");',
    '  Serial.println("  ?           本帮助");',
    "}",
]

lines = io.open(P, encoding="utf-8").read().split("\n")
start = None
for i, l in enumerate(lines):
    if l.startswith("static void serial_help()"):
        start = i - 1
        break
assert start is not None and lines[start].startswith("//"), lines[start]
end = start
while not lines[end].startswith("}"):
    end += 1
lines[start:end + 1] = NEW
io.open(P, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print("replaced", start + 1, "..", end + 1)
