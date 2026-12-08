import re, pathlib

root = pathlib.Path(r'C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\tools\node_modules\@esotericsoftware\spine-core\dist')
pattern = re.compile(r"""((?:from|import)\s*['"])(\.\.?/[^'"]+)(['"])""")

def fix(m):
    q, path, q2 = m.group(1), m.group(2), m.group(3)
    if path.endswith('.js') or path.endswith('.mjs') or path.startswith('data:'):
        return m.group(0)
    return q + path + '.js' + q2

count = 0
for p in root.rglob('*.js'):
    s = p.read_text(encoding='utf-8')
    s2 = pattern.sub(fix, s)
    if s2 != s:
        p.write_text(s2, encoding='utf-8')
        count += 1
print('patched', count)

