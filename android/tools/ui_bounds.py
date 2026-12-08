import re, sys
s = open(sys.argv[1], encoding='utf-8').read()
m = re.search(r'text="看希儿"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', s)
if not m:
    print('not found')
    sys.exit(1)
x1, y1, x2, y2 = map(int, m.groups())
print((x1 + x2) // 2, (y1 + y2) // 2)
