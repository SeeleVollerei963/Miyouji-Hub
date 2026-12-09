from pathlib import Path

notes = {
    "0.4.21": [
        "米游社限流（1034）修复：冷却阶梯 5/10/20/30 分钟",
        "探测请求间隔 1.2s，角色反查成功后不再扫多区服",
        "冷却结束即自动验证，账号页显示倒计时；星铁便笺冷却期暂停",
    ],
    "0.4.22": [
        "0.4.21 的 UI 收尾：账号页长提示自动换行，不再把卡片顶出窗口",
        "冷却倒计时 / 结束自动验证沿用 0.4.21",
    ],
}
meta = {
    "0.4.21": ("B60E23379246831A23B67BB8CED3ECA0BA867D816C2FA1CB67C8CD501E8653E0", "2026-12-09 22:38:15"),
    "0.4.22": ("9BC02F33A83EFC953FE6AD3D7742AD5001DEB988AB4DF381185F9E85D86313A1", "2026-12-09 22:43:52"),
}
base = Path(r"D:\MiYouJi\_releases")
for ver, (sha, built) in meta.items():
    lines = [
        f"# Archive manifest - Miyouji Hub {ver}",
        "",
        f"- file: `MiyoujiHub.Install.{ver}.exe`",
        "- size: 121372672 B",
        f"- sha256: `{sha}`",
        f"- built: {built}",
        "- changes:",
    ]
    lines += [f"  - {n}" for n in notes[ver]]
    (base / f"MANIFEST-{ver}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote", ver)
