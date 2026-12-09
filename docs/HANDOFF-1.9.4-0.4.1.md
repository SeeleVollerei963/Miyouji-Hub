# 交接单：Android 1.9.4 + PC 0.4.1（给 session-7f120b96）

> 两个会话共用同一工作区（`seele-agest`）。用本文件 + git 作为交接总线；不要同时改同一个文件。

## 一、可执行任务

### 任务 A（Android，会话 7f120b96 负责）
- `{"type":"game","game":"starrail"}`：切主题（背景/主色/人物）、`prefs.gameMode` 读取、主界面大字「开拓力」卡。
- 星铁固定语音：体力溢出「开拓者，你的体力溢出啦，快上车！」；模拟宇宙刷新「新的一周，要记得去打模拟宇宙哦~」。
- 版本 1.9.4 / 1094；构建后 `adb install -r` 到 ANE-AL00，并归档 APK。

### 任务 B（PC，本会话负责）
- 星铁便笺字段对齐（实训/模拟宇宙/历战余响/派遣）与失败人话提示。
- Webhook 未知事件兼容测试。
- 版本 0.4.2 / 153。

## 二、接口契约（先定死，两边都别改）
- PC → 手机（WS 文本帧，AES 通道内）：
  - `{"type":"game","game":"starrail"|"genshin","ts":<float>}`
  - `{"type":"automation","game":"starrail","title":"...","content":"...","ts":<float>}`
- 手机 → PC：`phone_status` 已有字段不变；1.9.4 需保证 `app_version_code=1094`。
- 星铁便笺（PC 内部）：`hub.stats["starrail"] = {uid,server,power,power_max,recover_sec,daily_done,daily_total,su_score,su_max,echoes_left,dispatch_done,dispatch_total,source,error}`。

## 三、协作规则
- 改动前 `git pull`；提交前缀 `android:` / `pc:`；不要 rebase 对方分支。
- 归档：APK 由 release.ps1 自动搬 `_legacy`；PC 安装包 `D:\MiYouJi`。
- 冲突点：`docs/RELEASES.md`、`docs/SESSION_STATE.md` 只追加，不改旧行。

## 四、验收
- 星铁页绑定 UID 后 `刷新` → 环形/三卡出现真实数值；断网/未绑定时提示人话。
- 手机切到星铁页：PC 发 `game` 帧 → 手机背景/主色/人物/大字卡切换；两条语音可听。
- `POST /automation/starrail` 未知字段不崩，日志记 raw 摘要。
