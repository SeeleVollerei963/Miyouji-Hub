"""每日 soak 汇总（无 UI）：由计划任务调用，重生成 docs/SOAK_REPORT.md。

与手工运行 `python tools/soak_report.py` 完全等价，只是追加一行运行记录到
`pc-hub/soak/soak_daily.log`，便于确认计划任务是否真的跑了。
"""
from __future__ import annotations

import os
import runpy
import sys
import traceback
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOG = os.path.join(ROOT, "soak", "soak_daily.log")
REPORT = os.path.join(ROOT, "..", "docs", "SOAK_REPORT.md")


def log(line: str) -> None:
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {line}\n")


def main() -> int:
    started = datetime.now()
    try:
        script = os.path.join(HERE, "soak_report.py")
        sys.argv = ["soak_report.py", "--out", os.path.abspath(REPORT)]
        runpy.run_path(script, run_name="__main__")
        log(f"OK report={os.path.abspath(REPORT)} cost={(datetime.now() - started).seconds}s")
        return 0
    except SystemExit as exc:  # soak_report 用 return 1 表达“没有数据”
        code = exc.code if isinstance(exc.code, int) else 0
        if code == 0:
            log(f"OK report={os.path.abspath(REPORT)} cost={(datetime.now() - started).seconds}s")
        else:
            log(f"EXIT code={code}（通常是还没有 soak CSV 或数据不可解析）")
        return code
    except Exception:  # noqa: BLE001
        log("FAIL\n" + traceback.format_exc())
        return 2


if __name__ == "__main__":
    sys.exit(main())
