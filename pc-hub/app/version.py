"""单一版本来源（新版本规则，自 0.0.1 起重算）。

规则：versionName 语义化承载变更性质；versionCode 只增不减、不承载语义；
预发布（-beta/-rc）不得全量；比较必须分段数值比较。
"""
from __future__ import annotations

VERSION_NAME = "0.4.65"
VERSION_CODE = 216
CHANNEL = "stable"          # stable | beta | rc
BUILD_TIME = "2026-12-11 22:50"
MIN_SUPPORTED = "0.0.1"     # 断网兜底：低于此值强制更新
MIN_SUPPORTED_CODE = 1      # 同上，给客户端做数值比较
REPO = "SeeleVollerei963/Miyouji-Hub"
CONFIG_RAW = f"https://raw.githubusercontent.com/{REPO}/main/pc-hub/version.json"


def parse(v: str) -> tuple[int, int, int, int]:
    core = v.lstrip("v").split("+", 1)[0]
    pre = 0
    if "-" in core:
        core, tag = core.split("-", 1)
        order = {"beta": 1, "rc": 2}
        pre = order.get(tag.split(".", 1)[0].lower(), 1)
    parts = [int(x) for x in (core.split(".") + ["0", "0"])[:3]]
    return parts[0], parts[1], parts[2], pre


def compare(a: str, b: str) -> int:
    pa, pb = parse(a), parse(b)
    return (pa > pb) - (pa < pb)


def is_prerelease(v: str) -> bool:
    return "-" in v


def latest_api() -> str:
    return f"https://api.github.com/repos/{REPO}/releases/latest"


def release_page() -> str:
    return f"https://github.com/{REPO}/releases"
