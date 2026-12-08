import pathlib

p = pathlib.Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp")
lines = p.read_text(encoding="utf-8", errors="replace").split("\n")

REPL = [
    '  Serial.println("[diag] 图案模式：红(左上) 绿(右上) 蓝(左下) 黄(右下) + 白十字 + 白边框");',
    '  Serial.println("命令：");',
    '  Serial.println("  b <0-255>   设亮度（十六进制也行，如 b 0x30）");',
    '  Serial.println("  d           开关触摸调试（串口打印 + 屏上回显坐标）");',
    '  Serial.println("  s           重新显示开机自检页");',
    '  Serial.println("  i           打印状态（内存/自检/电量/连接）");',
    '  Serial.println("  ?           本帮助");',
    '    Serial.println("[cmd] 亮度扫描：0%→100%，每档 5%，1.2 秒");',
    '    Serial.println("[cal] 四点标定开始，请依次点：");',
    '    Serial.println("[cmd] 自检页");',
    '    Serial.println("[boot] PSRAM 帧缓冲分配失败");',
    '    Serial.println("输入 ? 看串口命令（b 亮度 / w 扫描 / d 触摸调试 / p 翻页）");',
]

idx = []
for i, ln in enumerate(lines):
    code = ln.split("//")[0]
    if code.count('"') % 2 == 1:
        idx.append(i)

print("broken lines:", len(idx), "replacements:", len(REPL))
if len(idx) != len(REPL):
    for i in idx:
        print(i + 1, repr(lines[i][:80]))
    raise SystemExit("数量不一致，先看看")

for i, rep in zip(idx, REPL):
    lines[i] = rep

p.write_text("\n".join(lines), encoding="utf-8")
print("ok")
