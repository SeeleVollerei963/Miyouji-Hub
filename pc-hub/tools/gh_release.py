"""Create GitHub release v0.4.22 and upload the installer (through Steam++ proxy)."""
from __future__ import annotations

import json
import os
import subprocess
import sys

import requests
import urllib3

urllib3.disable_warnings()

REPO = "SeeleVollerei963/Miyouji-Hub"
TAG = "v0.4.22"
EXE = r"D:\MiYouJi\_releases\MiyoujiHub.Install.0.4.22.exe"
NAME = "Miyouji Hub 0.4.22"
BODY = """## 0.4.22（米游社限流修复）

- 米游社 1034 冷却改为阶梯 5/10/20/30 分钟，并记录 `miyoushe_cooldown_hits`
- 探测请求间隔 1.2s；角色反查成功后只请求实际区服（原来最多一次连发 ~14 个请求）
- 冷却结束自动补一次验证（不再“冷却中，稍后再验证”后无下文）
- 星铁便笺在米游社冷却期暂停，冷却结束自动恢复
- 账号页：倒计时「已加密保存 · 限流冷却 MM:SS，结束后自动验证」；设置页「立即拉取」冷却期禁用并显示倒计时
- 长提示自动换行，不再把卡片撑出窗口

安装包 SHA-256：9BC02F33A83EFC953FE6AD3D7742AD5001DEB988AB4DF381185F9E85D86313A1
"""


def token() -> str:
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    out = subprocess.run(
        ["git", "credential", "fill"],
        input="protocol=https\nhost=github.com\n\n",
        capture_output=True,
        text=True,
        env=env,
    ).stdout
    for line in out.splitlines():
        if line.startswith("password="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("no github token in credential store")


def main() -> int:
    tok = token()
    h = {"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json", "User-Agent": "dsh"}
    api = f"https://api.github.com/repos/{REPO}"

    r = requests.get(f"{api}/releases/tags/{TAG}", headers=h, timeout=25, verify=False)
    if r.status_code == 200:
        rel = r.json()
        print("release exists:", rel["html_url"])
    else:
        payload = {
            "tag_name": TAG,
            "target_commitish": "main",
            "name": NAME,
            "body": BODY,
            "draft": False,
            "prerelease": False,
        }
        r = requests.post(f"{api}/releases", headers=h, json=payload, timeout=40, verify=False)
        print("create:", r.status_code)
        if r.status_code >= 300:
            print(r.text[:400])
            return 1
        rel = r.json()
        print("created:", rel["html_url"])

    assets = [a["name"] for a in rel.get("assets", [])]
    if os.path.basename(EXE) in assets:
        print("asset already uploaded")
        return 0

    upload_url = rel["upload_url"].split("{", 1)[0]
    size = os.path.getsize(EXE)
    print(f"uploading {EXE} ({size} bytes) ...")
    with open(EXE, "rb") as fh:
        rr = requests.post(
            upload_url,
            headers={**h, "Content-Type": "application/octet-stream"},
            params={"name": os.path.basename(EXE)},
            data=fh,
            timeout=1800,
            verify=False,
        )
    print("upload:", rr.status_code)
    if rr.status_code >= 300:
        print(rr.text[:400])
        return 1
    print("asset:", rr.json().get("browser_download_url"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
