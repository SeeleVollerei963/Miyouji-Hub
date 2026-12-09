"""Create a GitHub release and upload the installer (through Steam++ proxy).

Usage: python tools/gh_release.py [--tag vX.Y.Z] [--exe PATH] [--name NAME] [--notes TEXT]
Defaults come from app/version.py and D:\\MiYouJi\\_releases.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import subprocess
import sys

import requests
import urllib3

urllib3.disable_warnings()

REPO = "SeeleVollerei963/Miyouji-Hub"


def _version():
    spec = importlib.util.spec_from_file_location("ver", os.path.join(os.path.dirname(__file__), "..", "app", "version.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.VERSION_NAME


def _parse():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag")
    ap.add_argument("--exe")
    ap.add_argument("--name")
    ap.add_argument("--notes", default="")
    a = ap.parse_args()
    ver = _version()
    a.tag = a.tag or f"v{ver}"
    a.exe = a.exe or rf"D:\MiYouJi\_releases\MiyoujiHub.Install.{ver}.exe"
    a.name = a.name or f"Miyouji Hub {ver}"
    return a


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
    args = _parse()
    TAG = args.tag
    EXE = args.exe
    NAME = args.name
    BODY = args.notes or None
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
