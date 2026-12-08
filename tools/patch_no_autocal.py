import pathlib

p = pathlib.Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp")
lines = p.read_text(encoding="utf-8", errors="replace").split("\n")

# 1) 关掉开机自动四点标定（它会吞掉所有点击，用户以为触摸没反应）
for i, l in enumerate(lines):
    if l.strip() == "g_cal_active = true;" and i > 700:  # setup 里那一处（串口 c 命令在 500 行左右）
        lines[i] = l.replace("true", "false")
        print("auto-cal off @", i + 1)
        break

# 2) 删掉紧随其后的那句标定提示打印（中文已乱码，且现在不再自动进入标定）
if "[cal]" in lines[i + 1] and "Serial.println" in lines[i + 1]:
    del lines[i + 1]
    print("dropped cal prompt @", i + 2)

p.write_text("\n".join(lines), encoding="utf-8")
