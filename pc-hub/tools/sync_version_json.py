#!/usr/bin/env python3
"""发版时同步 version.json：

    python tools/sync_version_json.py            # 从 app/version.py 读当前版本
    python tools/sync_version_json.py --gradation ANE-AL00,Q3 --channel beta

规则：version==latestVersion==version.py；latestVersionCode==latestCode==versionCode。
发版流程里放在 build 之前跑，保证「客户端读到的 latest 就是刚构建的版本」。
"""
import argparse
import datetime as dt
import json
import pathlib
import sys

HUB = pathlib.Path(__file__).resolve().parent.parent


def read_version():
    sys.path.insert(0, str(HUB))
    from app.version import VERSION_CODE, VERSION_NAME  # noqa: PLC0415
    return VERSION_NAME, VERSION_CODE


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gradation", default=None, help="逗号分隔的灰度设备/机型")
    ap.add_argument("--channel", default=None, choices=["stable", "beta", "rc"])
    ap.add_argument("--notes", default=None)
    args = ap.parse_args()

    name, code = read_version()
    p = HUB / "version.json"
    j = json.loads(p.read_text(encoding="utf-8"))
    j["version"] = name
    j["versionCode"] = code
    j["latestVersion"] = name
    j["latestVersionCode"] = code
    j["latestCode"] = code
    j["updatedAt"] = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    if args.channel:
        j["channel"] = args.channel
    if args.gradation is not None:
        j["gradation"] = [x.strip() for x in args.gradation.split(",") if x.strip()]
    if args.notes:
        j["notes"] = args.notes
    p.write_text(json.dumps(j, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"version.json -> {name} ({code}) channel={j['channel']} gradation={j['gradation']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
