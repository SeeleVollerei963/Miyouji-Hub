import re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "SESSION_STATE.md"
ARC = ROOT / "docs" / "SESSION_STATE_ARCHIVE.md"

FIX = {
    "ffixed_108": "fixed_108",
    "fixed_108": "fixed_108",
    "vversion.json": "version.json",
    "version.json": "version.json",
    "${hash}": "e42050982eed",
    "\\a e0d22a7…\\": "e0d22a7…",
    "锛?": "",
}

def repair_line(s: str) -> str:
    try:
        r = s.encode("gbk").decode("utf-8")
        return r
    except Exception:
        return s

def normalize_bullet(s: str) -> str:
    s = s.strip()
    s = re.sub(r"^[-*]\s*", "", s)
    s = re.sub(r"\s+", " ", s)
    return s

GARBLED = "锛銆浣鐨鏄涓紝鐗堟潈鍏朵綑娌跨敤鑻ラ暱鏃堕棿"

def is_garbled(s: str) -> bool:
    return any(ch in s for ch in GARBLED)


def main() -> int:
    src = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else DOC
    raw = src.read_text(encoding="utf-8", errors="replace")
    lines = [repair_line(l) for l in raw.splitlines()]
    for i, l in enumerate(lines):
        for k, v in FIX.items():
            if k in l:
                lines[i] = l = l.replace(k, v)

    boards = []
    cur = None
    preamble = []
    for l in lines:
        if l.startswith("## 状态板"):
            cur = {"header": l, "sections": {}, "order": []}
            boards.append(cur)
        elif cur is None:
            preamble.append(l)
        elif l.startswith("### "):
            name = l[4:].strip()
            cur["sections"].setdefault(name, [])
            cur["order"].append(name)
        else:
            if cur["order"]:
                cur["sections"][cur["order"][-1]].append(l)

    def key(name):
        return name.replace(" ", "")

    skipped = 0
    done, doing, todo, blocked, nxt = [], [], [], [], []
    seen = set()
    # newest first
    for b in reversed(boards):
        for name, body in b["sections"].items():
            k = key(name)
            target = None
            if "已完成" in k: target = done
            elif "进行中" in k: target = doing
            elif "待办" in k: target = todo
            elif "阻塞" in k: target = blocked
            elif "下一步" in k: target = nxt
            if target is None: continue
            for l in body:
                s = normalize_bullet(l)
                if not s or s.startswith("（") or s in seen: continue
                if is_garbled(s):
                    skipped += 1
                    continue
                seen.add(s)
                target.append(s)

    def dump(title, items, limit=None):
        out = [f"### {title}", ""]
        if not items:
            out.append("- （无）")
        else:
            use = items if limit is None else items[:limit]
            out.extend(f"- {x}" for x in use)
            if limit is not None and len(items) > limit:
                out.append(f"- …另有 {len(items)-limit} 条归档，见 docs/SESSION_STATE_ARCHIVE.md")
        out.append("")
        return out

    headers = [b["header"] for b in boards]
    out = []
    out.append("# Seele Agest — 会话状态板")
    out.append("")
    out.append("> 由 `tools/merge_session_state.py` 自动合并与修复：")
    out.append(f"> 合并 {len(boards)} 个历史「状态板」块，时间跨度 {headers[-1].replace('## 状态板 ','').strip()} ~ {headers[0].replace('## 状态板 ','').strip()}；")
    out.append("> 已做 GBK→UTF-8 行级修复与已知断字修复（fixed_108 / version.json / 哈希占位）。原文归档见 `docs/SESSION_STATE_ARCHIVE.md`。")
    out.append("")
    out.append(f"## 状态板（合并） 2026-12-12 21:5x +08")
    out.append("")
    out += dump("已完成", done, limit=60)
    out += dump("进行中", doing)
    out += dump("待办", todo)
    out += dump("阻塞", blocked)
    out += dump("下一步", nxt)
    out.append("## 历史块索引")
    out.append("")
    for h in headers:
        out.append(f"- {h[3:].strip()}")
    out.append("")
    out.append("> 每轮结束仍按 AGENTS.md 的模板**追加**一个新块；本文件只保留合并后的当前板，历史块进归档文件。")
    out.append("")

    DOC.write_text("\n".join(out), encoding="utf-8", newline="\n")
    arc = ["# SESSION_STATE 归档（自动生成，勿手改）", "", f"> 源文件共 {len(lines)} 行、{len(boards)} 个状态板块；已做行级 GBK→UTF-8 修复。", "", "```text"]
    arc += lines
    arc += ["```", ""]
    ARC.write_text("\n".join(arc), encoding="utf-8", newline="\n")
    print(f"skipped_garbled={skipped}")
    print(f"boards={len(boards)} done={len(done)} doing={len(doing)} todo={len(todo)} blocked={len(blocked)} next={len(nxt)}")
    print(f"new_state_lines={len(out)} archive_lines={len(arc)}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
