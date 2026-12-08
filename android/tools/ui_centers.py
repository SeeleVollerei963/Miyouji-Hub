import re, sys
s = open(sys.argv[1], encoding='utf-8').read()
for t in sys.argv[2:]:
    m = re.search(r'text="%s"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"' % re.escape(t), s)
    if m:
        x1, y1, x2, y2 = map(int, m.groups())
        print(t, (x1+x2)//2, (y1+y2)//2)
    else:
        print(t, 'not found')
