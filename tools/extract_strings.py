import re, sys, os
from collections import Counter
for p in sys.argv[1:]:
    b = open(p, 'rb').read()
    s = b.decode('utf-8', 'replace')
    toks = re.findall(r'[\u4e00-\u9fff][\u4e00-\u9fffA-Za-z0-9_\-（）()]{1,24}', s)
    c = Counter(toks)
    print('###', os.path.basename(p), len(c))
    for k, v in sorted(c.items(), key=lambda x: (-x[1], x[0])):
        print(v, k)
