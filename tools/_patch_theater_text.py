import io, re
p = 'android/app/src/main/java/com/seele/agest/StandbyVoiceBank.kt'
s = io.open(p, encoding='utf-8').read()
m = re.search(r'(private fun normalizeText\(s: String\) =\s*\n?\s*s\.replace\(Regex\(")([^"]*)("\)\))', s)
assert m, 'normalize anchor missing'
old = m.group(2)
extra = '—－·「」『』《》【】〔〕'
new = old
for ch in extra:
    if ch not in new:
        new = new.replace(']', ch + ']', 1) if False else new
# safest: append extras before closing bracket
if not all(ch in new for ch in extra):
    new = old.rstrip(']') + extra + ']'
s = s[:m.start(2)] + new + s[m.end(2):]
io.open(p, 'w', encoding='utf-8').write(s)
print('normalize:', old, '->', new)

p2 = 'android/app/src/main/java/com/seele/agest/ToolboxUi.kt'
t = io.open(p2, encoding='utf-8').read()
old = 'val ok = StandbyVoiceBank.play(activity, character) { VoiceCenter.theaterActive = false }'
new = 'val ok = StandbyVoiceBank.playText(activity, character, quote) { VoiceCenter.theaterActive = false }'
assert old in t, 'theater anchor missing'
t = t.replace(old, new, 1)
t = t.replace('"语音包暂时不可用，稍后再试"', '"这句台词还没有语音，稍后再来听听"')
io.open(p2, 'w', encoding='utf-8').write(t)
print('theater patched')
