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
