#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验新的 x.xx 版本号体系。"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GRADLE = ROOT / "android" / "app" / "build.gradle.kts"
POLICY = ROOT / "docs" / "VERSION_POLICY.md"
CHANGELOGS = [
    ROOT / "CHANGELOG.md",
    ROOT / "android" / "app" / "src" / "main" / "assets" / "docs" / "CHANGELOG.md",
]

# 整数位至少一位、无前导零、无上限；小数固定两位，00–20。
NAME_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0[0-9]|1[0-9]|20)$")
HEADING_RE = re.compile(r"^#{1,6}\s+([0-9]+\.[0-9]+(?:\.[0-9]+)?)\s*$", re.M)


def version_code(name: str) -> int:
    major, minor = name.split(".")
    return int(major) * 1000 + int(minor)


def fail(msg: str) -> None:
    print(f"FAIL: {msg}")
    raise SystemExit(1)


def next_version(name: str) -> str:
    major_s, minor_s = name.rsplit(".", 1)
    minor = int(minor_s)
    if minor < 20:
        return f"{major_s}.{minor + 1:02d}"
    return f"{int(major_s) + 1}.00"


def merge_version(*names: str) -> str:
    """合并版本：取所有应用版本中最大者的下一个合法版本。"""
    if not names:
        raise ValueError("merge_version 至少需要一个版本号")
    parsed = []
    for name in names:
        if not NAME_RE.fullmatch(name):
            raise ValueError(f"非法版本号：{name!r}")
        major_s, minor_s = name.split(".")
        parsed.append((int(major_s), int(minor_s)))
    major, minor = max(parsed)
    return next_version(f"{major}.{minor:02d}")


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "--merge":
        try:
            merged = merge_version(*argv[1:])
        except ValueError as exc:
            fail(str(exc))
        print(merged)
        return 0

    text = GRADLE.read_text(encoding="utf-8")
    m_name = re.search(r'versionName\s*=\s*"([^"]+)"', text)
    m_code = re.search(r"versionCode\s*=\s*(\d+)", text)
    if not m_name or not m_code:
        fail("build.gradle.kts 缺少 versionName/versionCode")

    name = m_name.group(1)
    code = int(m_code.group(1))
    if not NAME_RE.fullmatch(name):
        fail(
            f"versionName 非法：{name!r}，必须匹配 "
            r"^(0|[1-9][0-9]*)\.(0[0-9]|1[0-9]|20)$"
        )
    expected = version_code(name)
    if code != expected:
        fail(f"versionCode 不匹配：{name} 应为 {expected}，实际 {code}")

    policy_text = POLICY.read_text(encoding="utf-8")
    m_base = re.search(r"新体系当前基线：\*\*`([^`]+)`\*\*", policy_text)
    if not m_base or not NAME_RE.fullmatch(m_base.group(1)):
        fail("VERSION_POLICY.md 缺少合法的新体系基线")

    for path in CHANGELOGS:
        body = path.read_text(encoding="utf-8")
        for heading in HEADING_RE.findall(body):
            if not NAME_RE.fullmatch(heading):
                fail(f"{path.relative_to(ROOT)} 含非法版本标题：{heading}")

    print("PASS")
    print(f"versionName={name} versionCode={code} baseline={m_base.group(1)}")
    print(f"next={next_version(name)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
