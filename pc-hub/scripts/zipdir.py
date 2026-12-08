"""把目录打成 zip（稳定顺序、固定压缩级别，便于复现）。"""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path


def zipdir(root: str, out: str, level: int = 6) -> tuple[int, int]:
    root_p = Path(root)
    out_p = Path(out)
    if out_p.exists():
        out_p.unlink()
    n = 0
    with zipfile.ZipFile(out_p, "w", zipfile.ZIP_DEFLATED, compresslevel=level) as z:
        for p in sorted(root_p.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(root_p).as_posix())
                n += 1
    return n, out_p.stat().st_size


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit("usage: zipdir.py <root-dir> <out.zip> [level]")
    level = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    count, size = zipdir(sys.argv[1], sys.argv[2], level)
    print(f"{sys.argv[2]}: {count} files, {size / 1048576:.1f} MB")
