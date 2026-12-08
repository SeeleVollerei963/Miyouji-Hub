# -*- coding: utf-8 -*-
"""旧会话：抽取助手正文（data.message.content 里的 text），按关键词找未完成方向。"""
import io
import json
import re
import sys

import zstandard as zstd

SRC = r"C:\Users\y2463\.dsh\sessions\--C-Users-y2463-Documents-deepseek-harness-default-workspace--\session-7cea654c-a18a-4608-88c3-2981470e85f7\session.v4.jsonl.zstd"

with open(SRC, "rb") as f:
    data = io.TextIOWrapper(zstd.ZstdDecompressor().stream_reader(f), encoding="utf-8", errors="replace").read()


def texts(d, want=("text",)):
    msg = d.get("message") or {}
    content = msg.get("content")
    out = ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        for c in content:
            if isinstance(c, dict) and c.get("type") in want:
                out += c.get("text", "")
    return out


msgs = []
for l in data.split("\n"):
    l = l.strip()
    if not l:
        continue
    try:
        r = json.loads(l)
    except Exception:
        continue
    if r.get("type") == "assistant/message":
        t = texts(r.get("data") or {})
        if t.strip():
            msgs.append(t)

print("assistant texts:", len(msgs))

KEY = re.compile(sys.argv[1] if len(sys.argv) > 1 else r"(还没|待办|下一步|接下来|未做|TODO|建议先|可以再|方向)")
hits = 0
for t in msgs:
    for m in KEY.finditer(t):
        s = max(0, m.start() - 150)
        print("-", t[s:m.start() + 300].replace("\n", " ")[:460])
        hits += 1
        if hits > 60:
            break
    if hits > 60:
        break
print("hits:", hits)
