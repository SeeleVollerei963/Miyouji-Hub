import sys, re

def read_varint(data, pos):
    result = 0; shift = 0
    while True:
        b = data[pos]; pos += 1
        result |= (b & 0x7f) << shift
        if not (b & 0x80): break
        shift += 7
    return result, pos

b = open(sys.argv[1], 'rb').read()
print('len', len(b))
seen = {}
for pos in range(0, len(b)-2):
    try:
        n, p = read_varint(b, pos)
    except Exception:
        continue
    if n < 3 or n > 40 or p+n-1 > len(b):
        continue
    raw = b[p:p+n-1]
    try:
        s = raw.decode('utf-8')
    except UnicodeDecodeError:
        continue
    if not re.search(r'[\u4e00-\u9fff]', s):
        continue
    if any(c in s for c in '\x00\n\r'):
        continue
    # only show if length prefix is one byte (most strings) and starts with CJK
    if not re.match(r'^[\u4e00-\u9fff]', s):
        continue
    if s not in seen:
        seen[s] = pos
for s, pos in sorted(seen.items(), key=lambda kv: kv[1]):
    print(f'{pos:7d} {s}')
