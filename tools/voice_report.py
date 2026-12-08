import json, io, os
base = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
assets = os.path.join(base, r"android\app\src\main\assets\voice")
chars = ("seele", "seele_black", "elysia")
rows = []
total = 0
for ch in chars:
    m = json.load(io.open(os.path.join(assets, ch, "manifest.json"), encoding="utf-8"))
    lines = m["lines"]
    total += len(lines)
    cats = {}
    for x in lines:
        cats[x.get("category", "?")] = cats.get(x.get("category", "?"), 0) + 1
    gen = [x for x in lines if str(x["id"]).startswith("gen_")]
    rows.append((ch, len(lines), cats, gen))

rules = json.load(io.open(os.path.join(assets, "rules.json"), encoding="utf-8"))
rule_lines = sorted({l for r in rules for l in r.get("lines", []) if "%s" not in l})
alltexts = {}
for ch in chars:
    m = json.load(io.open(os.path.join(assets, ch, "manifest.json"), encoding="utf-8"))
    alltexts[ch] = {x["text"] for x in m["lines"]}

out = ["# 语音播放文本清单（UI 2.17）", ""]
out.append("语音包位置：`android/app/src/main/assets/voice/<character>/`，格式 `manifest.json` + `*.ogg`；播放按文本精确匹配（忽略标点/空白）。")
out.append("")
out.append("## 条目统计")
out.append("")
out.append("| 角色 | 总条目 | 分类 | 本次新增 |")
out.append("| --- | --- | --- | --- |")
for ch, n, cats, gen in rows:
    out.append(f"| {ch} | {n} | " + ", ".join(f"{k}:{v}" for k, v in sorted(cats.items())) + f" | {len(gen)} |")
out.append("")
out.append("## 事件规则文本（rules.json，三个角色均可播）")
out.append("")
for r in rules:
    out.append(f"### {r['id']}")
    for l in r.get("lines", []):
        if "%s" in l:
            out.append(f"- (运行时填充) `{l}`")
        else:
            out.append(f"- {l}")
out.append("")
out.append("## 本次新增条目（edge-tts 生成）")
out.append("")
for ch in ("seele", "elysia", "seele_black"):
    m = json.load(io.open(os.path.join(assets, ch, "manifest.json"), encoding="utf-8"))
    gen = [x for x in m["lines"] if str(x["id"]).startswith("gen_")]
    out.append(f"### {ch}（{len(gen)} 条）")
    if ch == "seele_black":
        out.append("- 复用 seele 音频文件（同声线，仅 manifest 复制）")
    for x in gen:
        out.append(f"- `{x['id']}` {x['text']}")
    out.append("")
io.open(os.path.join(base, r"docs\VOICE_LINES.md"), "w", encoding="utf-8").write("\n".join(out))
print("report written", total)
