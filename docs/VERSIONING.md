# 版本与发布规则（自 0.0.1 重算）

> 旧版本号（4.x / UI x.yy）全部废止；此后一切以本文为准。

## 1. 双字段

| 字段 | 作用 | 规则 |
| --- | --- | --- |
| `versionName` | 展示、更新说明、服务端配置 | 语义化：`主.次.补[-预发布][+构建]` |
| `versionCode` | 系统判新旧、商店上架 | 每次构建严格 +1，绝不复用 |

- 单一来源：`pc-hub/app/version.py`（`VERSION_NAME` / `VERSION_CODE`）。
- 比较必须分段数值比较（`version.compare`），禁止字符串排序。
- 预发布（`-beta`/`-rc`）不得全量。

## 2. 递增

| 变更 | 动作 |
| --- | --- |
| 不兼容/重大改版 | 主 +1，次/补归零 |
| 向后兼容新功能 | 次 +1，补归零 |
| Bug/安全/轻微优化 | 补 +1 |
| 预发布验证 | 加 `-beta.N` / `-rc.N` |
| 热修复 | 补 +1 + 热修复审批 |

禁止：回退、复用 versionCode、预发布当正式全量、字符串比较、覆盖线上版本号。

## 3. 双阈值与灰度

- 服务端下发 `minVersion` 与 `latestVersion`；客户端比较本地版本决定：强制 / 提示 / 静默。
- 断网兜底：代码内置 `MIN_SUPPORTED`（`app/version.py`）。
- 灰度：内部 → 白名单 → 1% → 5% → 20% → 50% → 全量；按用户标识哈希分桶，同一灰度周期稳定命中。
- 回滚优先“配置回滚”：把 `latestVersion` 指回上一稳定版，**不改客户端版本号**。

## 4. 更新说明合规

- 每条说明对应真实代码变更；不写未上线功能；不出现测试/demo 字样；标点规范；中英文分别填写。
- 商店后台 `versionName` 必须与包一致；预发布不进全量配置。

## 5. 发布流水线（当前实现）

1. 改 `app/version.py`（名称+构建号）→ `version.json` 同步。
2. `powershell -File build_installer.ps1 -Notes "..."`：PyInstaller → 安装器 → `dist/installer/MiyoujiHub.Install.<versionName>.exe` → 部署 `D:\MiYouJi` → 归档（保留 4 份）。
3. `powershell -File tools/release.ps1 -Version <versionName> -Notes "..."`：打 `v<versionName>` tag、上传 exe+APK。
4. 更新 `version.json` 的 lifecycle/gray 和 `docs/RELEASES.md`。

## 6. 客户端更新检查

- `app/updater.py` 读取 GitHub `releases/latest` 作为 `latestVersion`。
- `minVersion` 目前由代码兜底常量提供；将来接服务端配置时只改数据源，不改比较逻辑。
- 「稍后」= 3 天内不再提示（`update_snooze_until`），强制更新不受此限制。


## 历史重排映射（2026-12-09）
可考证发布起点为 v4.63（更早安装包已被“仅保留最近 4 个”策略清理，GitHub Releases 亦从 v4.63 开始）。按发布顺序连续重排：

| 旧版本 | 新版本 |
| --- | --- |
| v4.63 | 0.0.1 |
| v4.64 | 0.0.2 |
| v4.65 | 0.0.3 |
| v4.66 | 0.0.4 |
| v4.67 | 0.0.5 |
| v4.68 | 0.0.6 |
| v4.69 | 0.0.7 |
| v4.70 | 0.0.8 |
| v0.0.1（重置起点） | 0.0.9 |
| v0.0.2 | 0.0.10 |
| v0.0.3 | 0.0.11 |
| v0.0.4 | 0.0.12 |
| 本次重排后新包 | 0.0.13（历史前插后 → 0.0.146） |

规则：`0.0.N` 中 N = 从第一个可考证发布起的累计包序号；不跳号、不复用；Android 下一版 APK 从 `0.0.1` 起同步语义化，`versionCode` 保持单调（下一版 1003）。

### 历史前插（2026-12-09，批准）
- 按估算，1.00–4.62 约 133 个可安装包（归档/发布记录已被清理，无法逐包考证），前插至最早：
  - 1.00 → 0.0.1 …（133 个包）
  - v4.63 = 0.0.134 … v0.0.4 = 0.0.145
  - 本包 = **0.0.146**（`VERSION_CODE=146`）
- Android 不追溯历史，新基线 **1.9.0** 起（`versionCode=1090`，保证高于已安装 1002）。

### Android 新基线（2026-12-09）
- Android 不追溯历史，从 **1.9.0** 起算（1.9.2/1092 为当前基线）；`versionCode=1090`（高于已装 1002/1009，可覆盖升级）。
- 旧 APK 全部移入 `F:\SeeleAgest\apk-snapshots\_legacy-2026-12-09\`，正式归档仅保留 `seele-agest-1.9.0.apk`。
- 后续 Android：修复 +1（1.9.1），功能 +0.1（1.10.0），不兼容 +1.0（2.0.0）；versionCode 只增。

## 双端版本锁（0.1.0 起）

- PC `config.json`：`min_phone_code`（手机端最低 versionCode，0=不限制）、`min_phone_name`（提示用版本名）。
- WS hello（PC→手机）：`version_code`、`min_hub`、`min_phone_code`、`min_phone_name`。
- 手机连接后上报 `phone_status`（含 `app_version_code`）；PC 若低于 `min_phone_code`：
  - 下发 `{"type":"need_update","min_code":…,"min_name":…,"reason":…}`；
  - 关闭连接（code 4001）；日志记「手机端版本过低」。
- 手机收到 `need_update`：本地通知 + 暂停重连 10 分钟（避免风暴）。
- 客户端另有硬编码兜底：手机 `HubRuntime.minHub`（默认 "0.0.1"）比较 PC 的 `version_code`，过低则横幅提示升级 PC。
- 升级流程（强更）：先把新 PC 包发到 `minVersion` 网关 → 云控 `latestVersion` → 旧客户端启动即提示；确认升级率后再提单端 `min_phone_code`。

## 灰度与回滚

- 白名单 10 人 → 日志无异常 → 逐步 1%/5%/20%/50%/100%。
- 回滚 1 分钟：云端 `latestVersion` 指回上一稳定版（客户端不降级）；紧急修 bug 走补丁号（如 0.1.1）并设为 `minVersion` 强更。

## Webhook 兼容与多游戏

- 新增事件类型：小版本（如 0.1.0）；`code` 字段必须可缺省、未知事件 PC 只记日志并透传，不崩溃。
- 星铁/多游戏：主版本（1.0.0），UI 分区（`原神控制台 / 星铁控制台 / 绝区零`），协议按 game 前缀路由。
