# -*- coding: utf-8 -*-
"""抽取旧会话的用户原话与助手结论（字段在 data.content）。"""
import io
import json

import zstandard as zstd

SRC = r"C:\Users\y2463\.dsh\sessions\--C-Users-y2463-Documents-deepseek-harness-default-workspace--\session-7cea654c-a18a-4608-88c3-2981470e85f7\session.v4.jsonl.zstd"
OUT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\docs\oldsession-7cea654c.md"

with open(SRC, "rb") as f:
    data = io.TextIOWrapper(zstd.ZstdDecompressor().stream_reader(f), encoding="utf-8", errors="replace").read()

recs = []
for l in data.split("\n"):
    l = l.strip()
    if not l:
        continue
    try:
        recs.append(json.loads(l))
    except Exception:
        pass


def as_text(d):
    content = d.get("content")
    if isinstance(content, str):
        return content
    out = ""
    if isinstance(content, list):
        for c in content:
            if isinstance(c, dict) and c.get("type") == "text":
                out += c.get("text", "")
    return out


users, assists = [], []
for r in recs:
    t = r.get("type")
    d = r.get("data") or {}
    if t == "user/message":
        src = (d.get("source") or {}).get("kind")
        txt = as_text(d).strip()
        if src == "user" and txt and not txt.startswith("<system-reminder>"):
            users.append(txt)
    elif t == "assistant/message":
        txt = as_text(d).strip()
        if len(txt) > 150:
            assists.append(txt)

with io.open(OUT, "w", encoding="utf-8") as f:
    f.write("# 旧会话 session-7cea654c 摘要\n\n## 用户原话（%d 条）\n" % len(users))
    for i, u in enumerate(users):
        f.write("\n### [%d]\n%s\n" % (i, u[:1500]))
    f.write("\n\n## 助手长回复（最后 25 条）\n")
    for a in assists[-25:]:
        f.write("\n---\n" + a[:2500] + "\n")

print("users:", len(users), "assists:", len(assists))
for i, u in enumerate(users[-14:]):
    print("[%d] %s" % (i, u[:180].replace("\n", " ")))
