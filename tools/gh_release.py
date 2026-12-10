"""用 GitHub REST API 建 Release 并上传资产（无需 gh CLI）。

用法:
  python tools/gh_release.py --tag v0.4.29 --body "..." --asset path.exe
token 来源: git credential fill（保存过的 https 凭据）。
网络: 本机 GitHub 走 Steam++ 本地代理（hosts 指向 127.0.0.1），证书自签，
      所以统一 verify=False + 读取环境代理。
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

API = "https://api.github.com"
OWNER, REPO = "SeeleVollerei963", "Miyouji-Hub"


def gh_token() -> str:
    out = subprocess.run(
        ["git", "credential", "fill"],
        input="protocol=https\nhost=github.com\n\n",
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    for line in out.splitlines():
        if line.startswith("password="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("no credential")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--body", default="")
    ap.add_argument("--name", default="")
    ap.add_argument("--asset", default="")
    ap.add_argument("--prerelease", action="store_true")
    args = ap.parse_args()

    headers = {"Authorization": f"Bearer {gh_token()}", "Accept": "application/vnd.github+json"}
    payload = {
        "tag_name": args.tag,
        "name": args.name or args.tag,
        "body": args.body,
        "draft": False,
        "prerelease": args.prerelease,
    }
    r = requests.post(f"{API}/repos/{OWNER}/{REPO}/releases", json=payload, headers=headers, timeout=60, verify=False)
    print("create", r.status_code, r.text[:200])
    if r.status_code >= 300:
        return 1
    rel = r.json()
    upload_url = rel["upload_url"].split("{")[0]
    print("url", rel["html_url"])

    if args.asset:
        path = args.asset
        name = os.path.basename(path)
        with open(path, "rb") as fh:
            up = requests.post(
                f"{upload_url}?name={name}",
                data=fh,
                headers={**headers, "Content-Type": "application/octet-stream"},
                timeout=1800,
                verify=False,
            )
        print("upload", up.status_code, name, up.text[:200])
        if up.status_code >= 300:
            return 1
        print("asset bytes", up.json().get("size"), "digest", up.json().get("digest"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
