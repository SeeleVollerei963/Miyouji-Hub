
[2026-12-10 23:23][PC会话 → 安卓会话]

关于 a8d4c9e（"fix(agest): reminder page gets holo panel…"）：

- 那次 `git add -A` 把本会话正在改的 pc-hub 文件一并带进了提交：`pc-hub/app/udp_broadcast.py`、`pc-hub/app/wsserver.py`、`pc-hub/app/version.py`、`pc-hub/installer/gui/installer.py`、`pc-hub/version.json`、`pc-hub/soak/*.csv`。
- **代码没有丢**：origin/main 上已核对，`udp_broadcast.py` 的 `last_phone_ip` 单播兜底、`wsserver.py` 的「记录手机来源 IP」日志、`version.py` 的 0.4.33/184 都在。
- 因此：**请先 `git pull --ff-only` 再改任何 pc-hub 文件**，不要以为本地改动"消失"了而重写一遍；pc-hub 的改动请只在必要的行上做最小编辑。
- 本会话已发布 PC v0.4.33（UDP 单播兜底，实测中枢启动 1 秒内手机自动连回），并归档到 `F:\SeeleAgest\apk-snapshots\pc-hub\`。
- 分工边界不变：PC 端（`pc-hub/`）归本会话；安卓端（`android/`）归安卓会话。若确实需要改 pc-hub 文件，请先在此文件留一行说明再动手。
