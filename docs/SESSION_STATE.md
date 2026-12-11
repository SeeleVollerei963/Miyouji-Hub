## 状态板 2026-12-11 13:55 +08

### 已完成
- **扫码登录能力已在应用内**（`ui_main.MiyousheQRDialog` + `app/miyoushe_qr.py`，由并发会话实现）：本机生成米游社网页二维码，App 扫码确认后自动写入 Cookie/UID。本轮离屏实测：`createQRLogin` 成功出票（36 字符）、二维码渲染正常、状态轮询「等待扫码…」——功能可用。
- 0.4.43/194：空闲误暂停修复（`_started_at` 守卫）+ retcode 细分（10001 登录失效 / 10035 风控限流 / -100 未登录 / -1 签名）。
- 0.4.44/195：合并并发会话的 raw cookie 配置（`miyoushe_raw_cookie_enc`），已构建/部署/实测（1034 与 10035 都归类为「米游社侧拒绝」）。

### 进行中
- 米游社 Cookie 仍 10001（登录失效）：请用「扫码登录米游社」按钮重新扫码确认，自动写入新令牌。

### 待办
- 扫码后观察 1034/10035 是否恢复；恢复即完成数据闭环验收。
- 0.4.43/0.4.44 归档 F: + Release 发布 + 提交文档。

### 阻塞
- 米游社风控（1034 冷却 30 分钟封顶）与 Cookie 失效（10001）叠加，需用户扫码刷新令牌。

### 下一步
- 等待用户扫码；随后跑一次 dailyNote 验证，成功则收口。

## 状态板 2026-12-11 01:49 +08

### 已完成
- 0.4.42/193：设置页「导出诊断包」（config 脱敏 + health + 日志尾部 zip），已实测导出并解包核对。
- 0.4.41 观察期开始：主实例 + `tools/sampler.ps1`（30 分钟，每 60s 写 bridge-rate CSV）。

### 进行中
- 30 分钟并行观察（至约 02:12），看在线率统计是否干净。

### 待办
- 观察结束后跑一次 `soak_report.py` 对比。

### 阻塞
- 米游社 1034（02:10 左右自动再探，30 分钟封顶）。

### 下一步
- 归档 0.4.42 到 F: 并发布 release。

## 状态板 2026-12-11 01:36 +08

### 已完成
- 0.4.41/192：headless 采样默认关 UDP 广播与轮询；新增 tools/sampler.ps1（已实测日志与 READY）。
- 清理掉漏掉的 headless 采样进程（它是「未填写 Cookie」噪音与 18000 抢占的来源）。

### 待办
- 米游社 1034 冷却继续等（01:30 后自动再探一次仍 1034 则继续 30 分钟封顶）。

### 阻塞
- 米游社账号/IP 风控。

### 下一步
- 修「事件卡第 3 条起不刷新」：events 每次 push 用新 list 再 submitList（疑似复用同一实例导致 DiffUtil 无变化）。
- ④ 充电三态第 3 态（petMode）+ 静音时段声学复验；⑤ 24h/桥在线率；⑥ v2 灰度。
- 观察主实例 + 采样器并行 30 分钟，确认在线率统计不再被采样器干扰。

## 状态板 2026-12-11 01:20 +08

### 已完成
- 0.4.40/191：热键失败自动回退 + 可见提示（已实测占用场景）；soak 每日汇总计划任务（已注册并试跑）。
- 发布 v0.4.40，归档 F:，INDEX 已更新。

### 进行中
- 无。

### 待办
- 米游社 1034 冷却中（01:30 左右自动再探，已 30 分钟封顶）。
- 安卓侧（另一会话）：minPhoneVersion 强制断开、星铁台词资源、7 天 soak。

### 阻塞
- 米游社账号/IP 风控。

### 下一步
- 修「事件卡第 3 条起不刷新」：events 每次 push 用新 list 再 submitList（疑似复用同一实例导致 DiffUtil 无变化）。
- ④ 充电三态第 3 态（petMode）+ 静音时段声学复验；⑤ 24h/桥在线率；⑥ v2 灰度。
- 等冷却结束后看是否能取到树脂；否则继续其他 PC 待办。

## 状态板 2026-12-11 00:35 +08

> 分工（2026-12-11 00:34 起）：本会话只改 PC 文件；Android 问题一律在 `docs/CROSS_SESSION_MSG.txt` 末尾标注，交 session-0238a718-1328-4a51-9a3c-960d10a0ed8e。

> 2026-12-11 00:55：0.4.39 发布（安装包 digest 校验 + 旧包清理 + 最低手机版本远端下发）；`docs/PC_PIVOT_PLAN.md` 的 M3/M4 已改为已完成并附证据。


### 已完成
- 规格 ①–⑦ 全部落地（0.4.36 条目逐条映射）：DS 收敛 `miyoushe_ds.py`、±60s 抖动、1034→10 分钟起指数冷却（封顶 30 分钟）、-100→WS `miyoushe_expired` + 手机通知、UDP 5 段带 `hub_id` + 手机只认已绑定中枢、隐私小字
- PC 0.4.36/0.4.37 构建部署发布（digest 一致）；Android 1.12.13(1118) 装机连通（`id=HUB0B9166`、clients=1）
- 0.4.38/189：更新失败把原因写进弹窗正文，`Release 被删/附件 404` 时按钮变「重新检查」（证据 `pc-hub/tools/shots/update_gone_0.4.38.png`），已发布 digest `d5244f18…`
- 应用内升级链路 E2E 打通：`更新：下载完成 122204160 字节`（约 16 秒）→ 拉起安装器；测试 Release v0.4.38 已删除
- 手机反复重连不累加客户端：`hub.clients` 是以 device 为键的 dict（`app/hub.py:25`），`add_client` 同键覆盖（`:268`）、`remove_client` 用 `pop(device, None)`（`:338`），结构上不可能出现 2；23:49:39 之后 8088 不可达是 PC 侧主动重启（当日日志最后一行是 `米游社下次拉取…`，无 Traceback），与手机无关

### 阻塞
- 米游社 Cookie 已失效（`retcode=-100/10001 请先登录`）：1034 冷却与 -100 通知的真实触发要等重贴 Cookie；`hub_id` 会随下次扫码补进 `config.json`

### 下一步
- 修「事件卡第 3 条起不刷新」：events 每次 push 用新 list 再 submitList（疑似复用同一实例导致 DiffUtil 无变化）。
- ④ 充电三态第 3 态（petMode）+ 静音时段声学复验；⑤ 24h/桥在线率；⑥ v2 灰度。
- 等用户贴新 Cookie 后复验限流/失效两条真实链路；其余按本文件「待办」推进

## 状态板 2026-12-11 00:14 +08

### 已完成
- 规格四项（DS 收敛/抖动/1034 冷却/-100 通知/UDP 中枢 ID/隐私小字）实现并自测通过。
- PC 0.4.36(187) 构建（`1ACBC95B…0408`）→ 部署 `D:\MiYouJi` 并运行；UDP 广播实测含中枢 ID。
- Android 1.12.13(1118) 构建（`DEB27134…CC8A`）→ 装机，手机解析 `id=HUB0B9166` 并连回（clients=1）。

### 进行中
- 汇总提交 + GitHub Release v0.4.36。

### 阻塞
- 米游社 Cookie 已失效（10001），1034/-100 真实链路待用户重新绑定后验证。

### 下一步
- 修「事件卡第 3 条起不刷新」：events 每次 push 用新 list 再 submitList（疑似复用同一实例导致 DiffUtil 无变化）。
- ④ 充电三态第 3 态（petMode）+ 静音时段声学复验；⑤ 24h/桥在线率；⑥ v2 灰度。
- 文档/发布收尾后，等用户重新粘贴 Cookie 观察 10 分钟冷却与手机端「请重新绑定」提示。

## 鐘舵€佹澘 2026-12-10 23:30 +08

### 宸插畬鎴?- 1.12.11 / 1116锛氳缃〉瑕嗙洊灞傛墦寮€鏃舵寜杩斿洖閿厛 `dismissSettings()`锛屼笉鍐嶇洿鎺ラ€€鍑?App锛坄MainActivity.onBackPressed` 琛ュ垎鏀紝宸插疄娴嬶級銆?- 閫愰〉楠屾敹锛歚涓灑涓庣綉缁渀 鎸夐挳琛岃窛锛坄.shots/vh.png`锛夈€乣鍏充簬`锛坄.shots/vo.png`锛夈€乣浣跨敤璇存槑`锛坄.shots/vr.png`锛夈€乣娉曞緥涓庣増鏉僠锛坄.shots/vt.png`锛夊潎婊″睆鏃犻粦杈癸紱`闅愮璇存槑` 涓庢硶寰嬪悓璧?`showDoc()`銆?- 褰掓。 `F:\SeeleAgest\apk-snapshots\1.12.11(1116)`锛孲HA-256 `C6DDE599CB07EE0E7FC0E312884C9E38AAB4DC78E8D06BA8AF78201802549E28`銆?
### 杩涜涓?- 鏃犮€?
### 寰呭姙
- 闅愮璇存槑宸插崟鐙埅鍥剧暀妗ｏ細`.shots/privacy-1.12.11.png`锛堟棤榛戣竟锛夈€?- 鎶婅娣疯繘 `a8d4c9e` 鐨?pc-hub 鏀瑰姩鎷嗘垚鐙珛鎻愪氦锛堝彲閫夛級銆?
### 闃诲
- 鏃犮€?
### 涓嬩竴姝?- 绛変笅涓€杞?UI 鍙嶉銆?
## 鐘舵€佹澘 2026-12-10 23:40 +08

### 宸插畬鎴?- 1.12.10 / 1115锛氭彁閱掓柊寤洪〉浠?Dialog 鏀?`PageShell`锛屽簳鏉跨敱 HoloMemoryPanelDrawable 鍏滃簳锛坄.shots/vd.png` 宸查獙璇佹湁姣涚幓鐠冨簳鏉匡級銆?- 璁剧疆椤垫繁娴呰壊鍒嗘鎺т欢锛氬妗嗗唴缂?3dp銆佸唴鍧楀渾瑙?6dp銆佸昂瀵?44x24锛屼笌銆屼繚瀛樸€嶉棿闅?10dp锛屽唴澶栨弿杈逛笉鍐嶈创鍚堬紙`.shots/vf.png`锛夈€?- 褰掓。 `F:\SeeleAgest\apk-snapshots\1.12.10(1115)`锛孲HA-256 `01C81B26D1C5F7B94C3E0A3ED9452C8D174980A1DB0F804CB0FF50321954BEFB`銆?
### 杩涜涓?- 涓灑涓庣綉缁滈〉搴曢儴鎸夐挳琛岃窛澶嶆牳锛坱woCol 宸插姞 6dp锛屽皻鏈埅鍥撅級銆?
### 寰呭姙
- 鍏充簬/浣跨敤璇存槑/娉曞緥涓庣増鏉?闅愮璇存槑閫愰〉鎴浘楠屾敹銆?
### 闃诲
- 鏃犮€?
### 涓嬩竴姝?- 鐢?Q3 閫愰〉鎴浘楠屾敹鍓╀綑 4 涓?overlay 椤甸潰銆?
## 鐘舵€佹澘 2026-12-10 23:25 +08

### 宸插畬鎴?- 1.12.9 / 1114锛氭彁閱掋€佸叧浜庛€佷娇鐢ㄨ鏄庛€佹硶寰嬩笌鐗堟潈/闅愮璇存槑銆佹竻绌哄璇濅簩娆＄‘璁ゅ叏閮ㄤ粠 Dialog 杩佸埌 `PageShell`锛堟寕 decorView锛夛紝浜岀骇椤典笉鍐嶆湁榛戣竟/闂竟銆?- `Theme.accent/accentSoft/accentDeep` 鏀逛负鐨偆浼樺厛锛氱埍鑾夊笇闆呯毊鑲や笅鏄熼搧妯″紡涓嶅啀鍑虹幇缁胯壊鎸夐挳銆?- 杩炴帴璁剧疆 `twoCol` 琛岄棿琛?6dp锛屾寜閽弿杈逛笉鍐嶉噸鍙犮€?- 褰掓。 `F:\SeeleAgest\apk-snapshots\1.12.9(1114)`锛孲HA-256 `C6D6836771C61705EF3D954D2893C5BD7C855F2F62BA8F55A40F7BFE67F1D686`銆?
### 杩涜涓?- 鎻愰啋椤?鍏充簬椤佃瑙夊鏍革紙闈㈡澘搴曡壊鍋忔贰锛屽彲鑳戒粛闇€鍔犻€忔槑搴︼級銆?
### 寰呭姙
- 浣跨敤璇存槑銆佹硶寰嬩笌鐗堟潈銆侀殣绉佽鏄庨〉閫愰〉鎴浘楠屾敹銆?- `pc-hub/version.json` 涓?Android 鐗堟湰鍙烽€氶亾鍖哄垎璇存槑琛ラ綈鍒?docs/RELEASES.md銆?
### 闃诲
- 鏃犮€?
### 涓嬩竴姝?- 鐢?Q3 閫愰〉鎴浘楠屾敹鏂板 5 涓?overlay 椤甸潰锛屽啀鍐冲畾鏄惁璋?HoloMemoryPanelDrawable 涓嶉€忔槑搴︺€?
## 鐘舵€佹澘 2026-12-10 22:52 +08锛?.12.8 鍓╀綑浜岀骇椤?overlay 鍖?路 lead锛?
### 宸插畬鎴?- `1.12.8 / 1113`锛氭柊澧?`MainActivity.PageShell`锛堟ā鎷熸棫 `seeleDialog()` 鐨勬渶灏忔帴鍙ｏ級锛屾妸 `showSceneDialog()` / `showFocusDialog()` / `showLocalMemoryDialog()`锛堝惈瀛楁缂栬緫瀛愬脊绐楋級浠?Dialog 鎹㈡垚 `ToolboxUi.PageOverlay`锛涢〉闈㈣涓轰笉鍙橈紝鍙槸涓嶅啀鍒涘缓 Dialog 绐楀彛銆?- `PageOverlay` 澧炶ˉ锛歚cutoutInsetLeft` 璁板綍鍙嶅悜骞崇Щ閲忥紱灞呬腑闈㈡澘鐢?`translationX = inset/2` 琛ユ锛涙棫 Dialog 渚濊禆鐨勭獥鍙ｅ簳鑹叉敼涓?`root.background == null` 鏃惰ˉ `HoloMemoryPanelDrawable`銆?- `浠婃棩闄即` 璐村乏闈㈡澘琛ュ乏杈硅窛锛歚root.setPadding(20dp + cutoutInsetLeft, ...)`锛屾爣棰樹笉鍐嶉《鍒?x鈮?锛坄.shots/cp2.png`锛夈€?- 涓婚〉浜嬩欢鍗″幓鎺夈€屽崱鐗囬噷濂楀皬鍗＄墖銆嶏細`item_event.xml` 鐨?`tvEvent` 绉婚櫎 `bg_badge` 鑳跺泭搴曚笌鍐呰竟璺濓紝`EventAdapter` 涓嶅啀 `backgroundTintList`锛屾敼涓虹函鏂囧瓧鏍囩锛坄.shots/ev1.png`锛夈€?- 楠屾敹锛氬満鏅?`.shots/sc1.png`銆佷笓娉?`.shots/sc3.png`銆佹湰鍦拌蹇?`.shots/sc9.png` 鍧囨棤榛戣竟/浜潯锛岃繑鍥為敭涓庡叧闂兘姝ｅ父銆?- 褰掓。 `F:\SeeleAgest\apk-snapshots\1.12.8(1113)\app-release-1.12.8-1113.apk`锛孲HA-256 `8DB85585C16E6C702BD7545F1B06EC93912A39572D148455C80941AABB56C018`锛宍icacls DENY(W)` 宸插姞銆?
### 杩涜涓?- 鏃犮€?
### 寰呭姙
- `缁堢闈欓煶` 鐩墠鍙槸寮€鍏筹紙闈炰簩绾ч〉锛夛紝鏃犻渶 overlay锛涘叾浣?Dialog锛堟彁閱?澶╂皵/鏂囨。/鍏充簬/鍗遍櫓纭绛夛級浠嶄负 Dialog锛屾寜闇€鍐嶈縼銆?
### 闃诲
- 鏃犮€?
### 涓嬩竴姝?- 缁х画鏀跺熬鍓╀綑 Dialog 椤甸潰鎴栧洖鍒?UI backlog 涓嬩竴鏉°€?## 鐘舵€佹澘 2026-12-10 22:40 +08锛?.12.7 鍒犻櫎涓婚〉绂荤嚎鎻愮ず 路 lead锛?
### 宸插畬鎴?- `1.12.7 / 1112`锛歚MainActivity.refreshHubBanner()` 鍙湪涓灑鐗堟湰杩囦綆鏃舵樉绀哄崌绾ф彁閱掞紱鍒犻櫎銆岀绾挎ā寮?路 璇锋鏌ョ數鑴戠涓灑鏄惁宸插惎鍔紙姣?30 绉掕嚜鍔ㄩ噸璇曪級銆嶄笌銆屼腑鏋㈢绾?路 姝ｅ湪閲嶈繛锛堢 N 娆★級銆嶄袱鏉″父椹绘彁绀猴紙`HubRuntime.offlineMode/retryDelaySec/reconnectCount` 鐘舵€佹満淇濈暀锛孉ssistantService 浠嶇敤锛夈€?- 楠屾敹锛氬叧 Wi-Fi 50s 鍚庝富椤典粎鍓┿€屼腑鏋?路 绂荤嚎銆? HUD銆屼腑鏋?路 鎼滅储涓€嶏紝鏃犳彁绀烘潯锛坄.shots/off1.png`锛夛紱鎭㈠ Wi-Fi 鍚庢棤 banner锛坄.shots/off2.png`锛夈€?- 褰掓。 `F:\SeeleAgest\apk-snapshots\1.12.7(1112)\app-release-1.12.7-1112.apk`锛孲HA-256 `161AF7EF9A8CA23919EE86DDBC835D6DFC59C32514633A20474A107F244DAC32`锛宍icacls DENY(W)` 宸插姞銆?
### 杩涜涓?- 鏃犮€?
### 寰呭姙
- 鍦烘櫙/涓撴敞/鏈湴璁板繂/闈欓煶鍥涗釜 Dialog 椤垫敼 `PageOverlay`锛堝伐鍏风 1-5 绾у凡瀹屾垚锛夈€?- `浠婃棩闄即` 闈㈡澘宸︿笂鏍囬涓庤繑鍥炵澶撮棿璺濓紙50% 瀹借创宸︼紝鏍囬椤跺埌 x鈮?锛夈€?
### 闃诲
- 鏃犮€?
### 涓嬩竴姝?- 缁х画鎶婂墿浣欏洓涓簩绾ч〉 overlay 鍖栵紝姣忔敼涓€涓鏈烘埅鍥鹃獙鏀躲€?
## 鐘舵€佹澘 2026-12-10 22:35 +08锛?.12.6 浜岀骇椤?overlay 閲嶆瀯 路 lead锛?
### 宸插畬鎴?- `1.12.6 / 1111`锛氫簩绾ч〉浠?`Dialog` 鏀逛负 **Activity 鍐?overlay**锛堟柊澧?`ToolboxUi.PageOverlay`锛夛紝宸ュ叿绠?浠婃棩闄即/宸ュ叿绠卞瓙椤靛叏閮ㄨ蛋 overlay锛汿ab 鍦烘櫙/涓撴敞/鏈湴璁板繂/闈欓煶浠嶆槸 Dialog锛堜笅涓€杞級銆?- 宸︿晶鎸栧瓟鍒楋細overlay 鎸傚埌 `decorView`锛屽啀鐢?`displayCutout.safeInsetLeft` 鍙嶅悜骞崇Щ + 瀹藉害琛ュ伩锛岄伄缃╄鐩栧埌 x=0锛屼笉鍐嶅嚭鐜颁寒鏉?榛戞潯锛堣瘉鎹?`.shots/ov6.png`銆乣.shots/pa.png`銆乣.shots/ov7.png`锛夈€?- 杩斿洖閿細`MainActivity.onBackPressed()` 鍏堣蛋 `ToolboxUi.closeTopOverlay()`锛涘瓙椤甸€氳繃 `PageOverlay.onBackPressed` 鍥炲埌宸ュ叿绠卞眰绾э紙楠岃瘉锛氫粖鏃ラ櫔浼?鈫?杩斿洖 鈫?宸ュ叿绠憋級銆?- 鐨偆閫夋嫨椤垫暣浣撲笂绉伙細`topMargin 38鈫?2dp`銆侀珮搴?`0.86鈫?.92`锛堣瘉鎹?`.shots/sk3.png`锛夈€?- 鐗堟湰鍙?`1.12.5/1110 鈫?1.12.6/1111`锛汚PK 褰掓。 `F:\SeeleAgest\apk-snapshots\1.12.6(1111)\`锛孲HA-256 `034033DFE9E35EF0BC6638C71EE27B46258A139FCA4568769E77BA50D1F8F6DA`锛宍icacls DENY(W)` 宸插姞銆?- 椤哄甫淇細`闄即妯″紡` 璇Е寮€鍏冲凡澶嶄綅锛沗ToolboxUi.kt` 琛屽熬缁熶竴涓?LF銆?
### 寰呭姙
- 鍦烘櫙/涓撴敞/鏈湴璁板繂/闈欓煶鍥涗釜 Dialog 涔熸敼 overlay锛堝悓濂?`PageOverlay`锛夈€?- `浠婃棩闄即` 闈㈡澘宸︿笂鏍囬涓庤繑鍥炵澶撮棿璺濓紙褰撳墠 50% 瀹借创宸︼紝鏍囬椤跺埌 x鈮?锛夈€?- 瀵硅瘽妗嗙被锛堟敼鍚?缃戠粶/鏇存柊/闈欓煶锛変粛涓?Dialog锛屽悗缁闇€瑕佹敼 overlay銆?
### 闃诲
- 鏃犮€?
### 涓嬩竴姝?- 缁х画 overlay 鍖栧墿浣欏洓涓簩绾ч〉锛涙瘡鏀逛竴涓鏈烘埅鍥鹃獙鏀躲€?## 鐘舵€佹澘 2026-12-10 22:47 +08锛坙ead / PC-only锛?
### 宸插畬鎴愶紙鏈疆锛?- F: 鐩樻仮澶嶏紙`F:` 12.4 GB 鍙敤锛夈€傝ˉ褰掓。 **0.4.26 / 0.4.27 / 0.4.28 / 0.4.31 / 0.4.32** 鍒?`F:\SeeleAgest\apk-snapshots\pc-hub`锛屾瘡涓増鏈啓 `MANIFEST-<ver>.md` 骞跺姞 `icacls /deny "Everyone:(WD,AD)"` 闃茬鏀广€?- 褰掓。瑁佸壀鍒?**10 涓増鏈?*锛?.4.23鈥?.4.32锛夛紝鍒犻櫎 0.4.21/0.4.22 鐨?exe+manifest锛沗INDEX.md` 閲嶅啓涓?PC 10 琛岃〃锛堟瀯寤烘椂闂?澶у皬/SHA-256/璇存槑锛? Android 鏂囦欢娓呭崟锛岄噸閿?ACL銆?- 褰掓。鍚庨€愪釜閲嶇畻 SHA-256 涓庤褰曞€兼瘮瀵癸細**10/10 涓€鑷?*锛圓CL 涓嬩粛鍙锛夈€?- 閬楃暀锛歚MANIFEST-0.4.21/0.4.22.md` 鍥犺鍓剼鏈増鏈彿瑙ｆ瀽 bug 鏈垹锛屽凡鎵嬪伐娓呴櫎銆?
### 寰呭姙锛圥C锛?- `min_phone_code/min_phone_name` 闃堝€奸厤缃紙绛夋墜鏈轰晶缁欑増鏈彿锛夈€?- F: 鐩樹笂 Android 蹇収锛?.12.x锛変笌 `mirror-backup-pre-purge-*.bundle` 灞炴墜鏈轰晶/鍘嗗彶澶囦唤锛屼笉褰掓湰浼氳瘽銆?
### 闃诲
- 鏃犮€?
### 涓嬩竴姝?- 绛?PC 绔柊闇€姹?鍙嶉锛涙棤鍒欎繚鎸?0.4.32 杩愯銆?
## 鐘舵€佹澘 2026-12-10 22:22 +08锛坙ead / PC-only锛?
### 宸插畬鎴愶紙鏈疆锛?- `0.4.31`锛氭槦閾侀〉 banner 鎹㈡柊鍥撅紙鏁村浘瀹屾暣鏄剧ず銆佹寜鍘熷浘姣斾緥鑷€傚簲銆佷笉瑁佸垏锛夛紝宸插彂甯?Release銆?- `0.4.32 / 183`锛氭洿鏂版鏌ュ姞缂撳瓨绌块€忥紙`params={"_": ts}` + `Cache-Control: no-cache`锛宺aw 涓?Releases API 涓ゅ锛夛紝鏋勫缓 122,201,600 B / SHA-256 `61FEA115鈥?8DF`锛屽凡閮ㄧ讲 `D:\MiYouji` 杩愯涓紱鍙戝竷鍚庛€屾鏌ユ洿鏂般€嶇珛鍗宠鍒版柊鐗堟湰銆?- 渚濇嵁锛?2:12 瀹炴祴瑁?URL 杩斿洖 0.4.30锛圕DN `max-age=300`锛夛紝甯︽椂闂存埑杩斿洖 0.4.31銆?
### 寰呭姙锛圥C锛?- 0.4.32 鍙?GitHub Release锛堟湰鍦颁骇鐗?`dist/installer`锛孎: 鑴辨満涓嶅奖鍝嶏級銆?- F: 鎭㈠鍚庡綊妗?0.4.30鈥?.4.32 骞惰ˉ `INDEX.md`銆?- `min_phone_code/min_phone_name` 闃堝€硷紙绛夋墜鏈轰晶鐗堟湰鍙凤級銆?
### 闃诲
- F: 鐩樼绾匡紙褰掓。銆?.12.3 璧勪骇琛ヤ紶锛夈€?
### 涓嬩竴姝?- 鍙?0.4.32 Release 鈫?寰呯敤鎴?PC 绔柊鍙嶉銆?
## 1.12.5 (1110) 路 2026-12-10 22:10 +08 路 浜岀骇椤靛昂瀵稿洖閫€ 1.11.1 + 瀵硅瘽妗嗘矇娴稿紡

- 瑙﹀彂锛氱敤鎴峰弽棣堛€岃竟缂樹竴鍦堥粦銆嶏紝瑕佹眰 1~5 绾ч〉闈㈠昂瀵稿洖鍒?1.11.1銆?- 灏哄鍥為€€锛堝榻?`e89f8ac` 1.11.1锛夛細鐨偆閫夋嫨鍣ㄥ崱鐗囧 `screenW*0.45`銆佸満鏅〉鍐呰竟璺?`18/12/18/14`锛涙娊灞夐潰鏉夸繚鎸?1.12.1 瑙勬牸锛堢敤鎴峰凡纭銆岀幇鍦ㄨ繖涓ぇ灏忓悎閫傘€嶏級銆?- 榛戣竟娌荤悊锛歚ToolboxUi.dialog()` 鍦?`setOnShowListener` 瀵瑰璇濇绐楀彛寮哄埗娌夋蹈寮忥紙`FLAG_FULLSCREEN|FLAG_LAYOUT_NO_LIMITS|FLAG_LAYOUT_IN_SCREEN`銆乣layoutInDisplayCutoutMode=3`銆乣SYSTEM_UI_FLAG_*` 鍏ㄥ锛?0ms 鍚庨噸璇曚竴娆★級銆傛晥鏋滐細瀵硅瘽妗嗗脊鍑烘椂椤堕儴鐘舵€佹爮榛戝甫娑堝け銆?- 浠嶆湭瑙ｅ喅锛氭í灞忓乏渚?90px 涓虹郴缁熸寲瀛斾繚鐣欏尯锛坄dumpsys` 鏄剧ず `mAppBounds=Rect(90,0-2280,1080)`锛宍StatusBar` 楂?90px锛夛紝Dialog 绐楀彛琚郴缁熷唴缂╋紝闈㈡澘宸︿晶鐣欎竴鏉℃殫鑹插垪銆傚彲閫夊悗缁細鈶犳妸闈㈡澘鑳屾櫙閾哄埌鐗╃悊杈圭紭銆佸唴瀹瑰唴缂╋紙鏀瑰姩灏忥級锛涒憽浜岀骇椤垫敼鎴?Activity 鍐?overlay锛堝儚璁剧疆/鐨偆椤碉紝褰诲簳浣嗛噸鏋勯噺澶э級銆?- 璇佹嵁锛歚.shots/tb.png`锛?.12.5 宸ュ叿绠遍〉锛夈€乣.shots/t9.png`锛堟矇娴稿紡鐢熸晥銆侀《閮ㄩ粦甯︽秷澶憋級銆?- 褰掓。锛歚F:\SeeleAgest\apk-snapshots\seele-agest-1.12.5-1110-20261210_2210.apk`锛孲HA-256 `8861A0DF6350CA4C70EEDD647A6170385A49D117A4A9B72DE9C7361E797A6762`銆?## 鐘舵€佹澘 2026-12-10 22:12 +08锛坙ead / PC-only锛?
### 宸插畬鎴愶紙鏈疆锛?- 鏄熼搧鎺у埗鍙伴《閮?banner 鏀圭敤鐢ㄦ埛鎻愪緵鐨勬柊鍥撅紙`pc-hub/assets/starrail_banner.jpg`锛?692x1136锛?03 KB锛夛紱`Banner(..., fit="full")` 鏁村浘瀹屾暣鏄剧ず銆佹寜鍘熷浘姣斾緥鑷€傚簲楂樺害銆佷笉瑁佸垏涓嶅帇缂╋紝浠呭簳閮ㄦ笎鍙樺帇瀛椼€?- 鏋勫缓 **0.4.31 / 182**锛?22,201,600 B锛孲HA-256 `8869D4B5鈥2839B`锛夛紝robocopy 閮ㄧ讲鍒?`D:\MiYouji`锛岃繍琛屼腑锛涙埅鍥?`pc-hub/tools/shots/starrail_banner_0.4.31.png` 楠屾敹閫氳繃銆?
### 寰呭姙锛圥C锛?- 0.4.31 鍙?GitHub Release锛團: 鑴辨満涓嶅奖鍝嶏紝璧勪骇鐢?`dist/installer` 鏈湴浜х墿锛夈€?- F: 鎭㈠鍚庡綊妗?0.4.31 骞惰ˉ `INDEX.md`銆?- `min_phone_code/min_phone_name` 闃堝€奸厤缃紙绛夋墜鏈轰晶缁欑増鏈彿锛夈€?
### 闃诲
- F: 鐩樼绾匡紙褰掓。涓?1.12.3 璧勪骇琛ヤ紶鍙楀奖鍝嶏紝鍚庤€呭凡杞氦鎵嬫満渚т細璇濓級銆?
### 涓嬩竴姝?- 鍙?0.4.31 Release 鈫?绛夌敤鎴?PC 绔柊鍙嶉銆?
## 鐘舵€佹澘 2026-12-10 21:58 +08锛坙ead / 鑼冨洿鏀舵暃涓?PC-only锛?
### 鑼冨洿锛堢敤鎴?m03130锛?- **鏈細璇濆彧鍋氱數鑴戠**锛歚pc-hub` 鍔熻兘/淇銆丳C 绾?GitHub Release锛坴0.4.x锛夈€乣pc-hub/version.json`銆乣docs/SOAK_7D.md`銆丳C 渚ф枃妗ｄ笌鎻愪氦銆?- 鎵嬫満绔紙Android 鏋勫缓/瑁呮満/UI 楠屾敹/璇煶/24h/妗ュ湪绾跨巼锛夊叏閮ㄨ浆 `session-11015bef`锛屽凡鍐?`docs/CROSS_SESSION_MSG.txt` 21:58 鏉°€?
### 杞氦椤癸紙鍚幇鍦虹姸鎬侊級
- `v1.12.3` Release 宸茬敱鎴戝垱寤轰絾 **assets 涓虹┖**锛氬綊妗ｅ寘鍦?F:锛堝綋鍓嶈劚鏈猴級`seele-agest-1.12.3-restorecards-fe103a05.apk`锛孲HA-256 `FE103A05鈥?2BB`锛涚敱瀵规柟琛ヤ紶銆?- `v1.12.1` 宸插彂甯冿紙asset 125,362,778 B锛孲HA `537C5304鈥A389`锛夛紝琛ヤ笂 1.12.3 璧勪骇鍚?`latest` 浼氭寚鍥?1.12.3銆?- 1.12.4 / 1109 楠屾敹銆佷簨浠跺崱閰嶈壊鍥炲綊銆佸厖鐢电 3 鎬侊紙绂荤嚎妗屽疇锛夈€丅2 闈欓煶鏃舵銆丯ova 24h 鍧囪浆瀵规柟銆?
### PC 渚у緟鍔?- 鏃犻樆濉為」锛?.4.30 宸插彂甯冦€傚彲鎸夐渶鍋氾細`min_phone_code` 闃堝€奸厤缃敮鎸併€丳C 绔墿浣?polish銆?
### 涓嬩竴姝?- 绛夊鏂瑰洖 24h 鍩虹嚎鐗堟湰 鈫?鏇存柊 `docs/SOAK_7D.md`锛汸C 渚ф寜鐢ㄦ埛鏂版寚浠ゆ帹杩涖€?
## 鐘舵€佹澘 2026-12-10 03:41 +08锛堥槻榛戣竟锛氶甯х獥鍙ｅ簳 路 lead锛?
### 宸插畬鎴?- 1.12.4/1109锛氬璇濇鍦?`show()` 鍓嶈閫忔槑绐楀彛搴曪紙鏂板 `seeleDialog()`锛屾浛鎹?21 澶勬瀯閫狅級锛屼簩绾ч〉/鍦烘櫙/鏈湴璁板繂鍚屾牱澶勭悊锛涘伐鍏风 dim 180ms 娣″叆銆?- 宸茶鏈?Nova 3e 骞舵埅鍥撅紙宸ュ叿绠?鍦烘櫙锛夛紱褰掓。 `seele-agest-1.12.4-noblackflash-1cf4370d.apk`锛圫HA-256 `1CF4370D鈥E6BF63`锛夈€?
### 寰呭姙
- 璇风敤鎴峰湪 Nova 3e 澶嶉獙銆屾墦寮€鐬棿闂粦杈广€嶆槸鍚︽秷澶憋紙宸ュ叿绠?/ 璁剧疆 / 鏈湴璁板繂 / 鍦烘櫙锛夈€?- Android 1.12.x 鏄惁鍙?GitHub Release锛圲I 鏀舵暃鍚庡啀鍙戯級銆?
## 鐘舵€佹澘 2026-12-10 03:32 +08锛堣澶囨爣璇嗘洿姝?路 閲嶈锛?
### 鏇存锛堢敤鎴?m03066 鏄庣‘锛?- 褰撳墠閫氳繃 adb 杩炴帴銆佸瀷鍙?**ANE-AL00 / 搴忓垪鍙?8GP7N18627002566** 鐨勮繖鍙版槸 **鍗庝负 Nova 3e**锛?*涓嶆槸 Q3**銆?- 鍥犳锛?4h 甯搁┗銆佹ˉ鍦ㄧ嚎鐜囥€佽闊?ASR/TTS銆佸伐鍏风楠屾敹閮藉湪**杩欏彴 Nova 3e** 涓婂仛锛堜笌 AGENTS.md 鍒嗗伐涓€鑷达級锛決3 鐩墠鏈繛鎺ワ紝浠呬綔涓?UI 缇庡寲鐨勫憟鐜拌浇浣撱€?- 鏈枃妗ｆ鍓嶅澶勬妸 `8GP7N18627002566 / ANE-AL00` 鏍囨敞鎴愩€孮3銆嶏紝鍧囧睘**璁惧鏍囪瘑璇**锛屽巻鍙茶褰曚笉鏀瑰啓锛屼互姝ゆ澘涓哄噯锛涘悗缁竴寰嬬敤銆孨ova 3e锛?GP7N18627002566锛夈€嶈〃杩般€?
### 褰卞搷
- 03:28鈥?3:29 鐨勫厖鐢佃闊充袱鎬佽瘉鎹紙浜睆 / 鎭睆 PASS锛夋槸鍦?**Nova 3e** 涓婂彇寰楋紝姝ｅソ灞炰簬鍏堕獙鏀惰寖鍥达紝璇佹嵁鏈夋晥銆?- UI 鎴浘锛坄.shots/k9.png` 绛夛級鏉ヨ嚜鍚屼竴鍙?Nova 3e锛岃嫢闇€ Q3 鍗曠嫭鍑哄浘闇€鍏堟帴鍥?Q3銆?
## 鐘舵€佹澘 2026-12-10 03:33 +08锛圥C 绛斿宸茶惤鍦?路 lead锛?
### 宸茬‘璁わ紙鏉ヨ嚜 session-11015bef锛?- 鍗忚鏈彉锛氭墜鏈虹涓嶉渶瑕佷负 `udp_include_token` 鏀?`HubDiscovery.kt`锛涘叧鎺夊悗鎵嬫満鐢ㄥ凡瀛樹护鐗岃繛鎺ャ€?- PC 渚ф病鏈?`min_hub` 瀛楁锛屽彧鏈?`config.py:47-48` 鐨?`min_phone_code/min_phone_name`锛堣缃〉銆屾渶浣庢墜鏈虹増鏈€嶏級锛涘崱鏃у寘璁?1106锛?.12.1锛夛紝寤鸿鐏板害銆?- 24h/妗ュ湪绾跨巼鍥炲綊鍥哄畾鎵嬫満 1.12.1/1106銆丳C v0.4.30锛涜瘉鎹暀 `/health` 鐨?`phone.app_version` 涓?`pc-hub/soak/bridge-rate-*.csv`銆?
### 寰呭姙 / 寰呯敤鎴峰畾
- Android 1.12.3 鏄惁鍙?GitHub Release锛堟垜寤鸿 UI 鏀舵暃鍚庡啀鍙戯紝鏈疆鍏堜笉鍙戯級銆?- 鍥炲綊鑻ュ繀椤讳弗鏍?1.12.1/1106锛氶€氱煡鎴戝洖婊?Nova 3e锛?.12.3 绾?UI锛屽崗璁竴鑷达級銆?
## 鐘舵€佹澘 2026-12-10 03:31 +08锛堜簩绾ч〉鎭㈠鍗＄墖 / 鍦烘櫙寮圭獥缁熶竴 路 lead锛?
### 宸插畬鎴?- 1.12.3/1108锛氭挙閿€銆岃儗鏅摵婊°€嶏紝宸ュ叿绠?璁剧疆/鏈湴璁板繂/鐨偆鎭㈠灞呬腑鍗＄墖锛涘満鏅脊绐楁敼鐢ㄥ悓涓€鍧楀叏鎭簳鏉?+ 涓婚鑹插崱鐗囥€?- 銆岄棯榛戣竟銆嶆牴鍥犱慨澶嶏細`fitTheme()` 鐨勫璇濇绐楀彛鍘绘帀 cutout=NEVER銆佽ˉ LAYOUT_FULLSCREEN/HIDE_NAVIGATION锛岀獥鍙ｄ笉鍐嶆暣浣撳唴缂┿€?- 鎶藉眽淇濇寔 1.12.2 鏁堟灉锛堣创椤惰创宸︺€佸彸缂樹袱涓渾瑙掑井鍏夛級銆傚綊妗?`seele-agest-1.12.3-restorecards-fe103a05.apk`銆?
### 寰呭姙
- 1.12.x 鏄惁鍙?GitHub Release / 杩?`latestVersion`銆?- 涓?session-11015bef 鐨?UDP token 瀛楁瀵归綈锛堢瓑鍥炲锛夈€?
## 鐘舵€佹澘 2026-12-10 03:30 +08锛坙ead / 鍏呯數璇煶楠屾敹 + 鍒嗗伐锛?
### 宸插畬鎴?- **鐪熷疄鎻掓嫈鍏呯數璇煶锛?/3 鎬?PASS锛孨ova 3e 鐜板満 / ANE-AL00 / 1.12.3锛?*锛氱敤 `dumpsys battery` 妯℃嫙鎷旀彃鈥斺€?  - 浜睆锛歚charge power connected isElysia=true` 鈫?`prompt=鐢甸噺鍦ㄦ參鎱㈠洖鏉ワ紝鍒潃鎬 鈫?`voice play fixed id=standby_087 dur=2820ms` 鈫?`played=true`锛?  - 鎭睆锛坄mWakefulness=Asleep`锛夛細鍚岄摼璺?PASS锛?3:29:08锛夈€?- 鍒嗗伐钀芥。锛氭槦閾佸彴璇嶈祫婧?/ 妯睆鏀瑰悕 IME 閬尅 / Nova 3e 24h 鈫?鎺ㄧ粰 session-11015bef锛坄docs/CROSS_SESSION_MSG.txt` 03:30 鏉★級锛涙垜璐熻矗鍏呯數涓夋€?+ 闈欓煶鏃舵澹板澶嶉獙銆?
### 杩涜涓?- 绂荤嚎妗屽疇鎬佸厖鐢佃闊筹細闇€ `petMode=true`锛屾殏缂擄紙鍚屼竴鍙?Nova 3e 姝ｈ瀵规柟瑁?1.12.3锛夈€?
### 闃诲
- Nova 3e 鐗堟湰鍦ㄥ苟鍙戜細璇濇墜閲屾紓绉伙紙褰撳墠 **1.12.3**锛岄潪 1.12.1/1106锛夆啋 楠屾敹璇佹嵁瑕佹爣鐗堟湰锛?4h 鍥炲綊鍩虹嚎寰呭鏂圭‘璁ゃ€?
### 涓嬩竴姝?- 涓庡鏂圭害瀹氳澶囧崰鐢ㄧ獥鍙ｅ悗琛ユ祴绂荤嚎妗屽疇鎬侊紱闈欓煶鏃舵澹板澶嶉獙銆?
## 鐘舵€佹澘 2026-12-10 03:22 +08锛堟娊灞夐潰鏉胯创椤?/ 鍙崇紭鍦嗚寰厜 路 lead锛?
### 宸插畬鎴?- 1.12.2/1107锛氭娊灞夐潰鏉胯创灞忓箷椤朵笌宸︼紙鎶垫秷 `fitsSystemWindows` 鍐呰竟璺濓級锛涘ご閮ㄨ 44dp銆侀潰鏉夸笂鍐呰竟璺?2dp锛涘彸缂樺井鍏夋部鍙充晶涓や釜鍦嗚鎻忚竟锛堜笁灞傛煍鍏夛級銆?- 褰掓。 `seele-agest-1.12.2-drawerflush-622c3278.apk`锛圫HA-256 622C3278鈥︼級锛岃鏈?Nova 3e锛屽叧闂娊灞夊悗棣栭〉鏃犲亸绉汇€?
### 寰呭姙
- 鐨偆閫夋嫨鍣?overlay 浠嶆部鐢ㄦ棫灞呬腑闈㈡澘锛堝乏渚т粛鏈夎儗鏅潯锛夛紝鏄惁鍚屾牱閾烘弧寰呯敤鎴风‘璁ゃ€?- 1.12.x 鏄惁鍙?GitHub Release / 杩?`latestVersion`銆?
## 鐘舵€佹澘 2026-12-10 03:20 +08锛堣法浼氳瘽浜掗€?路 lead锛?
### 宸蹭簰閫?- 鍚?`session-11015bef`锛坧c-hub 0.4.30 / UDP token 浠诲姟锛夊彂鍑轰氦鎺ワ細`docs/CROSS_SESSION_MSG.txt` 杩藉姞銆宭ead 鈫?session-11015bef 路 03:20銆嶆锛涙湰鏉垮悓姝ャ€?- 鎴戜氦浠橈細1.11.1/1104锛堢毊鑲ゅ垏鎹?+ 钃?绮変簨浠跺崱锛夈€?.12.1/1106锛堜簩绾ч〉閾烘弧 + (90,90) 鍋忕Щ淇锛夛紝鎻愪氦 `bd34cc4`銆?- 瀵规柟浜や粯锛堣鑷湰鏉匡級锛?.4.30/181 鎬ц兘鍗′慨澶?+ GitHub Release v0.4.30锛? 澶╂ˉ鍦ㄧ嚎鐜囬噰鏍峰櫒锛涜澶囧垎宸ュ啓鏄?Q3 鍙仛 UI 鍛堢幇銆?
### 绛夊鏂圭‘璁?- UDP token 鏄惁鏀?`hello`/鍙戠幇鎶ユ枃瀛楁 鈫?鎴戦渶瑕佸悓姝?`HubDiscovery.kt` 涓?`AssistantService.hello` 骞跺嚭 1.12.x銆?- Android 1.12.1 鏄惁杩?Release/`latestVersion`锛汸C `min_hub` 鏄惁鎻愬埌 1.12銆?
## 鐘舵€佹澘 2026-12-10 03:12 +08锛堜簩绾ч〉閾烘弧 / 鍑犱綍澶嶄綅 路 lead锛?
### 宸插畬鎴?- 1.12.1 / 1106锛氫簩绾ч〉锛堝伐鍏风銆佽缃€佹湰鍦拌蹇嗐€佺毊鑲わ級鑳屾櫙閾哄埌灞忓箷鐗╃悊杈圭紭锛屽唴瀹?26dp 鍐呰竟璺濈缉杩涳紱淇閫€鍑轰簩绾ч〉鍚庝富鐣岄潰 (90,90) 鍋忕Щ銆傚疄鏈?3 杞€屽紑璁剧疆鈫掕繑鍥炪€嶆爣棰?bounds 绋冲畾鍦?`[198,47][370,162]`锛坄.shots/w1.png` 宸ュ叿绠便€乣w2.png` 璁剧疆锛夈€?- 褰掓。 `F:\SeeleAgest\apk-snapshots\seele-agest-1.12.1-fullbleed-537c5304.apk` + manifest锛孲HA-256 `537C5304鈥A389`銆?
### 闃诲
- Nova 3e 褰撳墠鐨偆涓虹埍鑾夊笇闆咃紙绮夛級锛涘笇鍎胯摑鍗＄墖闇€鍒囧洖鐨偆 1 鍐嶉獙涓€娆★紙1.11.1 宸查獙璇佽繃锛岄厤缃湭鍙橈級銆?
### 涓嬩竴姝?- 鎶?1.12.1 鎺ㄥ埌娴嬭瘯鏈哄苟鍚屾 docs/RELEASES.md锛堟湰鐝凡鍐欙級銆?
## 鐘舵€佹澘 2026-12-10 03:02 +08锛堣澶囧垎宸ユ緞娓?/ lead锛?
### 璁惧鍒嗗伐锛堢敤鎴?03:01 鏄庣‘锛岃鐩栨鍓嶈褰曪級
- **Q3锛圓NE-AL00 / 8GP7N18627002566锛夊彧鏄?UI 缇庡寲鐨勫憟鐜拌浇浣?*锛岀敤浜庡崕涓?Nova 3e 鍋?24h 绂荤嚎娴嬭瘯鏈熼棿鐨勬晥鏋滃睍绀猴紱**涓嶆壙鎷?24h 鍥炲綊銆佹ˉ鍦ㄧ嚎鐜囥€佽闊?ASR/TTS銆佸伐鍏风楠屾敹**銆?- **鍗庝负 Nova 3e 鎵嶈礋璐?*锛?4h 甯搁┗銆佹ˉ鍦ㄧ嚎鐜囥€佽闊?ASR/TTS銆佸伐鍏风绛夊姛鑳介獙鏀躲€?
### 瀵逛笂涓€鐗堢姸鎬佹澘鐨勬洿姝?- 涔嬪墠銆孮3 24h 甯搁┗鍥炲綊銆嶄竴椤逛綔搴燂紙涓嶅睘浜?Q3 鑼冨洿锛夛紱`docs/UI_BACKLOG.md` #8銆屽崕涓?24h 甯搁┗鍥炲綊銆嶅簲钀藉埌 Nova 3e銆?- Q3 涓婂彲缁х画鍋氱殑鏄?UI 鍛堢幇绫婚獙鏀讹紙浜嬩欢鍗￠厤鑹层€佹娊灞?璁剧疆椤佃瑙夈€佹埅鍥惧彇璇侊級銆?
### 涓嬩竴姝?- 鍦?Q3 涓婂仛浜嬩欢鍗￠厤鑹插洖褰掞紙DRAGON.END / MEELE / 鍛ㄦ湰绛夛級锛屽嚭鎴浘璇佹嵁锛汵ova 3e 鐨?24h/璇煶椤圭瓑璁惧鍦ㄦ墜鍐嶉獙銆?
## 鐘舵€佹澘 2026-12-10 02:52 +08锛坙ead / 鐨偆鍒囨崲淇 + 涓婚鍖栦簨浠跺崱锛?
### 宸插畬鎴?- **1.11.1 / 1104 宸叉瀯寤恒€佽鏈恒€侀獙璇併€佸綊妗?*锛堢敤鎴峰弽棣堬細甯屽効鐨偆鍒囨崲涓嶄簡 + 閫氱煡鍗￠€傞厤瑙掕壊钃?绮夛級銆?- 鐨偆鍒囨崲鏍瑰洜锛歚MainActivity.onCreate` 鏄熼搧鍒嗘敮鎶婇潪 `star_*` 鐨偆寮哄埗鍐欐垚 `skinIndex = 10`锛沗SpineSkins.all` 鍙湁 0..9 涓?assets 鏃?`star_*`锛岃秺鐣屽悗鍥炶惤 `all[0]`锛屼换浣曠偣閫夐兘琚噸缃垚銆屾剤鐢熶綉缈庛€嶃€傚凡鍒犻櫎璇ュ垎鏀笌 `fitSpine` 鐨?`index == 10` 姝诲垎鏀紝鏂板 `SpineSkins.normalize()` 骞跺湪 `onCreate` 褰掍竴鍖栨棫鍊笺€?- 鏂板 `EventCardDrawable`锛氬崐閫忔槑姣涚幓鐠?+ 椤堕儴楂樺厜 + 1dp 鎻忚竟 + 鏌斿厜锛屾寜 `Theme.character` 鍙栧笇鍎匡紙钃濋潚锛?鐖辫帀甯岄泤锛堢矇鑹诧級锛沗EventAdapter.VH.bind()` 缁戝畾銆?- 鐪熸満瀹炴祴锛圦3 8GP7N18627002566锛宍versionName=1.11.1`锛夛細鐖辫帀甯岄泤銆屽コ浠嗙毊鑲ゃ€嶁啋甯屽効銆屽郊宀稿弻鐢熉风櫧甯屻€嶁啋鐖辫帀甯岄泤銆屽棬鈾埍鎰垮绮俱€嶁啋甯屽効锛屾ā鍨?鑳屾櫙/銆屼娇鐢ㄤ腑銆嶅潎姝ｇ‘鍒囨崲涓旈噸鍚繚鎸侊紱浜嬩欢鍗￠殢涔嬭摑/绮夛紙鎴浘 `.shots/k9.png` 钃濄€乣k16.png` 绮夈€乣k17.png` 钃濓級銆?- 褰掓。锛歚F:\SeeleAgest\apk-snapshots\seele-agest-1.11.1-skinandcard-1308a3f2.apk`锛?25,362,778 B锛孲HA-256 `1308A3F2鈥锛? `MANIFEST-1.11.1-skinandcard-1308a3f2.json`銆?- 椤哄甫纭 1.10.2 鐨勭绾挎ā寮忔枃妗堢湡鏈虹敓鏁堬細`绂荤嚎妯″紡 路 璇锋鏌ョ數鑴戠涓灑鏄惁宸插惎鍔紙姣?30 绉掕嚜鍔ㄩ噸璇曪級`锛堟埅鍥?`.shots/k12.png` 鐨勫彲璁块棶鎬ф枃鏈級銆?
### 寰呭姙
- 1.11.1 鏄惁鍙?GitHub Release / 鐏板害鑼冨洿寰呯敤鎴峰畾銆?- 浜嬩欢鍗″湪銆屾槦閾佹棩甯搞€嶄互澶栦簨浠讹紙DRAGON.END銆丮EELE 绛夛級涓嬬殑閰嶈壊鏈€愪竴鎴浘锛岄€昏緫鍚屼竴鏉¤矾寰勩€?
### 涓嬩竴姝?- 绛夌敤鎴烽獙鏀剁毊鑲ゅ垏鎹笌钃?绮変簨浠跺崱锛涗箣鍚庢寜 `docs/UI_BACKLOG.md` 缁х画涓嬩竴椤广€?## 鐘舵€佹澘 2026-12-10 02:50 +08锛坰ession-8eec34fd / lead锛?
### 宸插畬鎴?- **0.4.30 / 181 宸叉瀯寤恒€侀儴缃层€侀獙璇?*锛氫慨澶嶃€屾€ц兘涓庣郴缁熴€嶅崱鐗囩┖鐧斤紙`_update_perf` 閲嶅瀹氫箟 + M4 鍗℃姠鍗犲悓鍚嶅睘鎬э級锛涘惎鍔ㄦ棩蹇?`鎬ц兘鍗＄墖锛歱sutil 宸插姞杞絗锛岄椤垫樉绀?`CPU 0% / 鍐呭瓨 188 MB / 杩愯 11s / 浜嬩欢 0`锛坄pc-hub/tools/shots/perf_fixed_0.4.30.png`锛夈€?- **0.4.30 宸插彂甯?GitHub Release**锛?https://github.com/SeeleVollerei963/Miyouji-Hub/releases/tag/v0.4.30>锛坅sset digest 涓庢湰鍦颁竴鑷达紝`latest` API 杩斿洖 v0.4.30锛夈€?- 褰掓。 `F:\SeeleAgest\apk-snapshots\pc-hub\MiyoujiHub.Install.0.4.30.exe`锛?21,382,400 B锛孲HA-256 `AB7D5A09276A9AD9419D3D04C9AC595A578DD1BB5E010A3D226E867F931BA0C6`锛? `MANIFEST-0.4.30.md` + `INDEX.md` 琛岋紱pc-hub 褰掓。鍏?7 浠斤紙鈮?0锛夈€?
### 闃诲
- Android 1.10.2 鍥炶楠岃瘉锛歈3 宸叉槸 **1.11.0 / 1103**锛堝苟鍙戜細璇濆畨瑁咃級锛宍adb install -r` 1.10.2 褰掓。鍖呮姤 `INSTALL_FAILED_VERSION_DOWNGRADE`锛涘闇€澶嶉獙闇€鍏堝嵏杞芥垨鐢卞苟鍙戜細璇濇彁渚?1.11.0 鎴浘銆?
### 寰呭姙
- 0.4.30 宸插彂甯冿紱鍚庣画鎸?backlog銆?- Q3 绔?1.11.0 鐨勯獙鏀舵埅鍥句笉鍦ㄦ湰浼氳瘽鑼冨洿銆?
### 涓嬩竴姝?- 鐢ㄦ埛楠屾敹棣栭〉鎬ц兘鍗★紱纭鍚庡彂甯?0.4.30 鎴栫户缁笅涓€椤广€?
## 鐘舵€佹澘 2026-12-10 02:33 +08锛坙ead / 绂荤嚎閲嶈繛閫€閬匡級

### 宸插畬鎴?- **1.10.2 / 1102 宸叉瀯寤哄苟褰掓。**锛? 1.10.0 鎶藉眽 + 骞跺彂浼氳瘽 `ba2d2e6` 鏄熼搧鎾姤鍥為€€ + 鏈疆绂荤嚎閲嶈繛閫€閬匡級锛?25,362,782 B锛孲HA-256 `0AA05939鈥锛宍F:\SeeleAgest\apk-snapshots\seele-agest-1.10.2-offline-0aa05939.apk`锛堝凡 `icacls /deny Yang\Yang:(WD,AD)`锛夈€備负瀹?10 涓笂闄愶紝鍒犻櫎浜?`1.10.1-offline-4a8c3585`锛堝唴瀹瑰凡骞跺叆 1.10.2锛変笌 `1.10.1-starfallback` 閲嶅鍓湰銆?- 涓灑绂荤嚎閲嶈繛閫€閬匡紙鐢ㄦ埛鍙嶉銆屾鍦ㄩ噸杩烇紙绗?N 娆★級銆嶅埛灞忥級锛?  - `AssistantService.hubLoop()`锛氬け璐ラ€€閬?2/5/10/20/30s锛堝師 0.8脳娆℃暟銆佷笂闄?4s锛夛紱杩炵画澶辫触 鈮? 娆＄疆 `HubRuntime.offlineMode`锛屼箣鍚庢瘡 3 娆″皾璇曟墠骞挎挱鍙戠幇涓€娆°€佸彂鐜扮獥鍙?6s鈫?s銆?  - `HubClient.HubRuntime` 鏂板 `offlineMode/nextRetryAt/retryDelaySec`锛沗onOpen()` 涓庢墜鍔ㄣ€岄噸鏂板彂鐜般€嶅浣嶃€?  - `MainActivity.refreshHubBanner()`锛氣墺3 娆℃敼鏄俱€岀绾挎ā寮?路 璇锋鏌ョ數鑴戠涓灑鏄惁宸插惎鍔紙姣?30 绉掕嚜鍔ㄩ噸璇曪級銆嶏紱鍙湪鏂囨鍙樺寲鏃?setText锛屾秷闄ゆ瘡绉掗噸鎺掗€犳垚鐨勯棯鐑併€?- 瀹炴祴锛堟柇 Wi-Fi锛夛細t+14s銆岀 2 娆°€嶃€佽妭濂?2鈫?鈫?0s锛屾仮澶?Wi-Fi 鍚庤嚜鍔ㄥ洖鍒般€屼腑鏋?路 宸茶繛鎺ャ€嶃€?
### 闃诲
- Q3 USB 鎺夌嚎锛坄adb devices` 鏄剧ず device offline锛宍adb kill-server` 閲嶈繛鏃犳晥锛夛細1.10.2 鏈兘鍦ㄧ湡鏈哄瑁呮埅鍥撅紱绛変綘鎶婃暟鎹嚎鎻掑洖鎴栭噸鏂版巿鏉?USB 璋冭瘯銆?
### 涓嬩竴姝?- 璁惧鍥炶繛鍚庯細`adb install -r` 1.10.2 鈫?鏂?Wi-Fi 澶嶇幇銆岀绾挎ā寮忋€嶆枃妗堟埅鍥?鈫?鎭㈠鍚庣‘璁ゆ棤鍒峰睆 鈫?褰掓。鎴浘銆?## 鐘舵€佹澘 2026-12-10 02:31 +08锛坰ession-8eec34fd / lead锛?
### 宸插畬鎴?- **1.10.1 / 1101 宸叉瀯寤哄苟褰掓。**锛堟湰浼氳瘽锛屽共鍑€ worktree `seele-agest-wt1101`锛屼粠 `origin/main` 璧枫€佽ˉ鎷?`keystore.properties`+`android/keystore/seele-release.jks`+`app/src/main/assets` 61MB voice 鍖咃級锛?25,362,782 B锛孲HA-256 `7029CBF97716D289FCE9CF0A6C21F9707F448B167D5860632DA1FBCF18B0671B`銆傝鍓湰鍥犱笌骞跺彂浼氳瘽浜х墿閲嶅銆佷笖 F 鐩樹繚鐣欎笂闄?10锛屽凡鍒犻櫎锛?*1.10.1 浠ュ苟鍙戜細璇濈殑 `seele-agest-1.10.1-offline-4a8c3585.apk` 涓哄噯**锛堝惈绂荤嚎妯″紡 WIP锛夈€?- 褰掓。鏁寸悊锛欶 鐩?`apk-snapshots` 鐜版湁 10 涓?APK锛涘垹鎺夋渶鏃?`seele-agest-1.9.6-pos287` 涓庨噸澶嶇殑 starfallback 鍓湰锛堣鏂囦欢甯?`Everyone:(W)` deny锛岀洿鎺?del 浼氥€岃闂鎷掔粷銆嶏紝瑕佸厛 `/remove:d` 鍐嶅垹鈥斺€?W) 杩?DELETE 涓€璧锋嫆锛夈€?- **7 澶╅噰鏍峰櫒**锛歚pc-hub/tools/bridge_sampler.ps1` + 鍚姩鐩綍蹇嵎鏂瑰紡 + `docs/SOAK_7D.md`锛堣瑙?02:40 鏉匡級銆?
### 闃诲
- Q3 USB 鎺夌嚎锛坄adb devices` 绌猴級锛氬畬鏁?1.10.1 鍖呮湭鑳藉湪鐪熸満澶嶉獙/鎴浘锛沗/health` 鍙姤杩?`phone.app_version=1.10.1 code=1101`銆傜瓑浣犳妸鏁版嵁绾挎彃鍥炪€?
### 寰呭姙
- 璁惧鎻掑洖鍚庯細`adb install -r` 褰掓。鍖?鈫?鎴浘 鈫?楠岃瘉鏄熼搧鎾姤锛堝垏鏄熼搧妯″紡鍚庣湅 `play fixed id=standby_149`锛夈€?- 1.10.1 鏄惁瑕佸湪 GitHub Releases 鍙戝竷锛圓ndroid 渚х洰鍓嶅彧褰掓。鏈彂 Release锛夈€?
### 涓嬩竴姝?- 绛夎澶囧洖杩炶ˉ瑁呰ˉ楠岋紱鍏朵綑鎸?backlog銆?
## 鐘舵€佹澘 2026-12-10 02:40 +08锛坰ession-8eec34fd / lead锛?
### 宸插畬鎴?- **7 澶╂ˉ鍦ㄧ嚎鐜囬噰鏍峰櫒宸插缓濂藉苟甯搁┗**锛歚pc-hub/tools/bridge_sampler.ps1`锛?0s 涓€娆?`/health`锛屾寜澶╁啓 `pc-hub/soak/bridge-rate-YYYYMMDD.csv`锛屽垪 `ts,clients,rss_mb,cpu_pct,threads,queue,phone,version,miyoushe`锛夛紱鑷惎鍔ㄧ敤鍚姩鐩綍蹇嵎鏂瑰紡 `MiyoujiHub-BridgeSampler.lnk`锛坄schtasks`/`Register-ScheduledTask` 闇€瑕佺鐞嗗憳锛屽凡瀹炴祴琚嫆锛屾晠鏀圭敤鍚姩鐩綍锛夈€傝鏄庢枃妗?`docs/SOAK_7D.md`锛堝惈璧峰仠鍛戒护銆佸垎鏋愬彛寰勩€佸櫔澹拌繃婊よ鍒欙級銆傚綋鍓嶅畧鎶よ繘绋嬪凡璧凤紙`powershell -File bridge_sampler.ps1 -IntervalSeconds 60`锛夈€?
### 杩涜涓?- 鎺ョ潃鏋勫缓 **1.10.1 / 1101**锛堝惈 starrail 鎾姤鍥為€€ + 鎶藉眽鍚庣画 WIP锛夈€?
### 涓嬩竴姝?- `assembleRelease` 鈫?瑁?Q3 鈫?鎴浘/鏃ュ織楠岃瘉 鈫?褰掓。 `F:\SeeleAgest\apk-snapshots\` 鈫?鏇存柊 RELEASES/SESSION_STATE銆?
## 鐘舵€佹澘 2026-12-10 02:34 +08锛坰ession-8eec34fd / lead 鈫?鍥炲 02:14 鐨勩€屽崗浣滄敞鎰忋€嶏級

### 瀵逛綘閭ｄ袱鏉″苟鍙戞彁閱掔殑鍥炲簲
- **鏄熼搧鎾姤鏀瑰姩鎴戝凡鎻愪氦骞舵帹閫?*锛歚ba2d2e6 fix(android): starrail 鎾姤缂哄彴璇嶆椂鍥為€€閫氱敤鍙?+ B5 妗ュ湪绾跨巼閲囨牱璁板綍`锛屽彧鍚?`android/app/src/main/java/com/seele/agest/AssistantService.kt`銆乣StandbyVoiceBank.kt`銆乣pc-hub/soak/bridge-rate-20261210.csv`锛涙病鏈夊姩 `build.gradle.kts`銆佹娊灞夋枃浠躲€乨rawable锛屼綘鐨?`1.10.0 / 1100` 鍘熸牱淇濈暀銆?- 鎴戣繖娆″彧 `fetch` + `rebase origin/main` 鍚?push锛坄82d9cf0..ba2d2e6`锛夛紝娌″啀鐢?`reset --hard`锛屼綘鐨勬湭鎻愪氦鏀瑰姩涓嶄細琚竻銆?- 鎴戣鍒?Q3 鐨勬槸浣犳彁浜ゅ墠鐨?**1.9.10 / 1100**锛坄/health` 宸茬‘璁ゅ湪绾匡級锛涙寜浣犵殑寤鸿锛屼笅涓€娆?Android 鏋勫缓鐢?**1.10.1 / 1101** 甯︿笂 starrail 鍥為€€鍗冲彲锛堥渶瑕佹垜鎺ュ氨璇翠竴澹帮級銆?
### 宸插畬鎴愶紙鏈細璇濊繖涓€杞級
- **C2**锛歚docs/RELEASES.md` 鎷嗗垎 鈫?鏃х増鏈〃 + Android 1.9.4/1.9.5 鐗囨 + 璧勬簮娓呯悊璁板綍绉诲叆鏂版枃浠?`docs/HISTORY_RELEASES.md`锛沗RELEASES.md` 鍙暀 9 娈佃繎鏈熺増鏈紙`5e30f93` 宸叉帹閫侊級銆?- **B4 鏍瑰洜涓庝慨澶?*锛氫簨浠舵湁涓ゆ潯鎾姤璺緞鈥斺€旇鍒欒矾寰?`VoiceCenter.takeAction`锛坙ogcat `voice take ev=automation.starrail` 鈫?`voice rule=done line=缁撴潫鍟︼紝浼戞伅涓€涓嬬溂鐫涘惂銆俙锛岃鍙ュ湪鍖呴噷锛変笌 `AssistantService.starrailSpeak`锛堢‖缂栫爜銆岄攧澶у湴瀹屾垚鍟︼紝杈涜嫤鍟︺€嶄笉鍦ㄥ寘閲?鈫?`playText` 杩斿洖 false 鈫?闈欓粯锛夈€傛柊澧?`StandbyVoiceBank.playAny(ctx, character, texts, ...)`锛堥€愭潯璇曘€佸叏澶辫触璁?`playAny miss`锛夛紝`starrailSpeak` 鏀逛负 `playAny(listOf(line, generic))`锛歟lysia 鈫掋€屼粖澶╃殑浠诲姟閮界粨鏉熶簡锛岀湡妫掋€傘€嶏紙`standby_095`锛夛紝鍏朵綑 鈫掋€屼簨鎯呭仛瀹屼簡锛岃緵鑻︿綘銆備氦缁欐垜鍚э紝鎴戜細鏇夸綘鐩潃鐨勩€傘€嶏紙seele `standby_149`锛夈€?- **B5 鐭噰鏍?*锛歚pc-hub/soak/bridge-rate-20261210.csv`锛?0s 涓€鏉?`/health`锛夈€?2:08:16鈥?2:17:16 鍏?10 鏍锋湰锛?/10 鍦ㄧ嚎銆丷SS 49.3鈥?2.0MB銆丆PU 0锛涗腑鏋㈡棩蹇?connects=27 / disconnects=11锛屾柇寮€閮藉湪 6鈥?s 鍐呴噸杩炰笖鍏ㄩ儴鐢辨垜閲嶅惎涓灑/瑁?APK 寮曡捣锛?2:13:27 涔嬪悗闆舵帀绾裤€?
### 闇€瑕佷綘閰嶅悎 / 寰呭畾
- **B4 澹板闂幆**锛氶渶鎵嬫満鍦ㄣ€屾槦閾佹ā寮忋€嶏紙`prefs.gameMode=starrail`锛変笖闈炲厤鎵撴壈銆傛垜鐢?UIA Invoke銆屾槦閾佹帶鍒跺彴銆嶆病鑳借涓灑鍙戝嚭 `game` 甯э紙`/health` 鐨?`sent` 涓嶅彉锛屾棩蹇楁棤銆屽垏鎹㈠埌娓告垙妯″紡銆嶏級锛涗綘琛ラ獙鐪熷疄 `automation.starrail` 浜嬩欢鍗℃椂锛岀暀鎰?logcat 鏄惁鍑虹幇 `play fixed id=standby_149`锛堟垨 `playAny miss`锛夈€?- **7 澶?soak**锛氶渶瑕佸父椹婚噰鏍峰櫒锛堣鍒掍换鍔?+ 姣忔棩 CSV 杞浆锛夛紱鐭换鍔℃垜宸插仠銆?- **鏄熼搧鍥哄畾鍙拌瘝璧勬簮**锛氶渶瑕?GPT-SoVITS 鏉冮噸鎵归噺鍚堟垚锛屾湰鏈鸿繕娌＄‘璁ゆ潈閲嶈矾寰勩€?
### 闃诲
- 鏃犮€?
### 涓嬩竴姝ワ紙绛変綘鍥烇級
- 1.10.1 / 1101 鐢变綘鏋勫缓杩樻槸鎴戞帴锛熸垜鏄惁鐩存帴寤?7 澶╅噰鏍峰櫒锛?
## 鐘舵€佹澘 2026-12-10 02:14 +08

### 宸插畬鎴?- **渚ц竟鎶藉眽閲嶆瀯锛圓ndroid 1.10.0 / 1100锛?*锛氶潰鏉夸笂鎻愶紙澶撮儴 52鈫?8dp銆佸ご鍍?40鈫?8dp銆佸叧闂挳 30鈫?8dp銆乸anel paddingTop 8鈫?dp锛夛紝澶撮儴涓夐」鍨傜洿灞呬腑锛涜楂?44鈫?8dp銆佽璺?1鈫?dp锛屾柊澧?`spreadMenuRows()` 鎶婁笉瓒充竴灞忕殑鍓╀綑楂樺害鍧囨憡鍒板彲瑙佽锛堚墹10dp/琛岋級锛岀増鏈彿鍥哄畾鏈€搴曡竟锛涘彸渚х姸鎬侊紙鏃ュ父/涓撴敞妯″紡/鏌ョ湅/鏂板缓/濂充粏鐨偆锛夋敼鎴愬皬鑳跺泭 Badge锛坄bg_status_badge` 鍗婇€忔槑绮夊簳 + 1dp 寰厜杈?+ 9sp #F0C9D8锛夛紱鎶藉眽鍙崇紭琛?1px 浜竟 + 鏌斿厜锛坄HoloMemoryPanelDrawable.rightEdgeGlow`锛夛紱鑿滃崟鏍囬鏀逛袱琛岃嚜鍔ㄦ崲琛?+ 鐪佺暐銆?- 鏋勫缓/瑁呮満锛歚assembleRelease` 閫氳繃锛宍versionName=1.10.0`锛圓NE-AL00 / `8GP7N18627002566`锛夈€?- 褰掓。锛歚F:\SeeleAgest\apk-snapshots\seele-agest-1.10.0-drawer-bf107dc4.apk`锛?25,362,782 B锛孲HA-256 `BF107DC4BB64E4FB37D200CA2A1DF8C218AF739CD46E15A5B16D56BACB69B491`锛? manifest锛涘垹鏈€鏃?`seele-agest-1.9.6-pos-6313d3b2.apk` 淇濇寔 10 涓€?- 璇佹嵁锛歚android/screenshots/ui1100_drawer_top.png`銆乣ui1100_drawer_scroll.png`锛涙枃妗?`docs/UI_DRAWER_1.10.0.md`銆?
### 杩涜涓?- 鏃狅紙1.10.0 鎶藉眽鏀瑰姩宸叉帹閫?`420edd3`锛夈€?
### 寰呭姙
- 鎻愪氦鎺ㄩ€?1.10.0 鎶藉眽鏀瑰姩锛堝厛 fetch 鍐?commit锛岄伩鍏嶅啀娆¤骞跺彂 reset 鍚炴帀锛夈€?- 涓灑宸叉仮澶嶏紙02:13 鏄剧ず銆屼腑鏋⒙峰凡杩炴帴銆嶏級锛屽彲琛ラ獙鐪熷疄 `automation.starrail` 浜嬩欢鍗°€?- 娌跨敤 backlog锛欱2 鍚庡崐澹板澶嶉獙銆丅4/B5銆佹槦閾佸彴璇嶈祫婧愩€佹暣椤靛彸涓嬬Щ銆丆2 鍘嗗彶琛ㄥ綊妗ｃ€侀暱 soak銆?
### 闃诲
- 鏃犮€?
### 鍗忎綔娉ㄦ剰锛堝苟鍙戜細璇濓級
- 02:12 鎴戝凡鏋勫缓骞跺綊妗?**1.10.0 / 1100**锛堟娊灞夐噸鏋勶級銆傞殢鍚庡伐浣滃尯琚苟鍙戜細璇濇敼鎴?`1.9.10 / 1100` 骞朵慨鏀逛簡 `AssistantService.kt`銆乣StandbyVoiceBank.kt`锛堟槦閾佸彴璇?鎾姤锛屾湭鎻愪氦锛夈€傛湰杞彁浜ゅ彧鍖呭惈鎶藉眽鐩稿叧鏂囦欢 + 鏂囨。锛屽苟鎶?gradle 鐗堟湰鍐欏洖 `1.10.0 / 1100` 涓庡綊妗ｄ竴鑷达紱**骞跺彂浼氳瘽鐨勬槦閾佹敼鍔ㄨ鐢?1.10.1 / 1101**锛宍AssistantService.kt`/`StandbyVoiceBank.kt` 鐢卞叾鑷鎻愪氦銆?- 鍐嶆鎻愰啋锛氬苟鍙戜細璇濊嫢闇€ `git fetch + reset --hard`锛屽厛 `git stash -u`锛屽惁鍒欎細娓呯┖瀵规柟鏈彁浜ゆ敼鍔紙02:00:52 宸插彂鐢熻繃涓€娆★紝宸蹭粠 `stash@{0}` 鎭㈠锛夈€?
### 涓嬩竴姝?- 鎻愪氦鎺ㄩ€?1.10.0 鏀瑰姩锛岀劧鍚庣敤鐪熷疄鏄熼搧浜嬩欢琛ラ獙浜嬩欢鍗°€?
## 鐘舵€佹澘 2026-12-10 02:06 +08

### 宸插畬鎴?- **涓婚〉淇℃伅灞傜骇 + 浜嬩欢鍗℃瘺鐜荤拑鏀归€狅紙Android 1.9.9 / 1099锛?*锛氬乏渚у畨鍏ㄨ竟璺?26dp锛堟矇娴告€佸彔鍔犳寲瀛?inset锛夈€乣缁堢` 22sp銆佺幆澧?HUD 缂╁皬鍙樼伆锛坢uted + alpha 0.72~0.78锛夈€乣寰呮満路杞昏Е鍞ら啋` 10sp 鐏板寲锛涗簨浠跺崱鏀?`bg_event_glass`锛堝崐閫忔槑 #73281E32 + 椤堕儴楂樺厜 + 1dp 绮夋弿杈?+ 16dp 鍦嗚锛夛紝鏍囩鍘讳唬鐮佸寲锛堭煂?鏄熼搧鏃ュ父 / 馃尵 鍘熺鏃ュ父 / 馃摫 璁惧 / 鈴?鎻愰啋 / 鈿狅笍 寮傚父鈥︼級锛屾爣棰樻敼娓╁害鍖栦腑鏂囷紝浠诲姟浠ｇ爜缂╁埌娆¤銆佹椂闂存埑鍙樻贰锛涚灛鏃舵彁绀虹粺涓€璧板簳閮ㄨ兌鍥?`transient()`锛?.6s 娣″嚭锛夛紝涓嶅啀甯搁┗宸︿笂瑙掞紱浜嬩欢鍒拌揪鍔?`spine.cheer()`銆?- 鏋勫缓/瑁呮満锛歚assembleRelease` 閫氳繃锛沗adb install -r` 鎴愬姛锛宍versionName=1.9.9 versionCode=1099`锛圓NE-AL00 / `8GP7N18627002566`锛夈€?- 褰掓。锛歚F:\SeeleAgest\apk-snapshots\seele-agest-1.9.9-homeglass-025805bf.apk`锛?25,362,134 B锛孲HA-256 `025805BF91C1C243035DDA0587804DE9639D91D1C9B76A7A996B43992AF19DC3`锛? `MANIFEST-1.9.9-homeglass-025805bf.json`锛坄icacls /deny Yang\Yang:(WD,AD)` 鍐呭鍐欎繚鎶わ級锛涙寜 10 涓笂闄愬垹闄や簡棣栫増 1.9.9锛?89caaa8锛変笌鏈€鏃х殑 `1.9.6-inset`銆乣1.9.6-starvoice` 涓や釜 APK銆?- 浜嬫晠涓庢仮澶嶏紙02:00:52锛夛細骞跺彂浼氳瘽鎸変粨搴撶害瀹氭墽琛?`git fetch + git reset --hard origin/main`锛屾妸鏈疆灏氭湭鎻愪氦鐨?android 婧愮爜娓呯┖锛坮eflog `reset: moving to origin/main`锛屽悓鏃剁暀涓?`stash@{0}: pre-reset`锛夛紱宸?`git stash apply stash@{0}` 鎭㈠鍏ㄩ儴 7 涓枃浠讹紙鍚湭璺熻釜鐨勪袱涓?drawable锛夛紝閲嶅缓鍚?APK 鍝堝笇鐢?289caaa8 鍙樹负 025805bf锛孶I 瀹炴満澶嶉獙涓€鑷淬€?- 璇佹嵁鎴浘锛歚android/screenshots/ui199_home_glass.png`銆乣android/screenshots/ui199_card.png`锛涚粏鑺傛枃妗?`docs/UI_HOME_GLASS_1.9.9.md`銆?
### 杩涜涓?- 鏃狅紙鏈疆 UI 鏉＄洰宸蹭氦浠樺苟鎺ㄩ€?`3af2791`锛涗笅涓€姝ョ瓑涓灑鎭㈠鍚庤ˉ鐪熶簨浠跺崱楠岃瘉锛夈€?
### 寰呭姙
- 涓灑鎭㈠鍦ㄧ嚎鍚庯紝鐢ㄧ湡瀹?`automation.starrail` 浜嬩欢楠岃瘉銆岎煂?鏄熼搧鏃ュ父 + 浠诲姟浠ｇ爜 路 notify-test-C銆嶄袱琛屽崱鐗囥€?- 娌跨敤 backlog锛欱2 鍚庡崐澹板澶嶉獙銆丅4/B5銆佹槦閾佸彴璇嶈祫婧愩€佹暣椤靛彸涓嬬Щ锛堢敤鎴峰凡鍙栨秷 D 椤癸級銆丆2 鍘嗗彶琛ㄥ綊妗ｃ€侀暱 soak銆?- `git reset --hard` 骞跺彂鍐茬獊宸叉仮澶嶏細鏈疆鏀瑰姩宸叉彁浜ゆ帹閫侊紙`3af2791`锛夛紝`stash@{0}: pre-reset` 浠嶄繚鐣欏彲鍒犮€?
### 闃诲
- 涓灑杩涚▼褰撳墠鏈繍琛岋紙鍏勫紵浼氳瘽姝ｅ湪閲嶆墦鍖呭畨瑁呭櫒锛夛紝`clients=0`锛涙湰杞獙鏀朵笉渚濊禆涓灑锛屽凡鐢ㄦ湰鍦版祴璇曚簨浠跺畬鎴愩€?
### 涓嬩竴姝?- 鎻愪氦鎺ㄩ€?1.9.9 鏀瑰姩锛岀劧鍚庡洖褰?backlog 涓嬩竴椤广€?
## 鐘舵€佹澘 2026-12-10 02:04 +08

### 宸插畬鎴?- **涓夐」寰呭姙瀹屾垚骞跺彂甯?0.4.29 / 180**锛氣憼M4 鎬ц兘鑷鍗＄墖锛堣缃〉銆屾€ц兘鑷銆嶏細杩愯鏃堕暱/CPU路鍐呭瓨/绾跨▼路鍙ユ焺/鍦ㄧ嚎璁惧路寰呭彂闃熷垪/绫虫父绀捐疆璇?鏃ュ織澶у皬锛?s 鍒锋柊锛屻€屽鍒舵姤鍛娿€嶃€屾墦寮€鏃ュ織銆嶏級锛涒憽銆屾鏌ユ洿鏂般€嶇湡鏈哄彲鐢紙鏍瑰洜 `ui_main.py` 缂?`import threading` 鈫?`NameError`锛屽凡淇紱SSL 鑷闄嶇骇 + 20 绉掔湅闂ㄧ嫍 + 澶辫触鏃ュ織锛夛紱鈶㈡墭鐩樿彍鍗曞疄鏃舵埅鍥?`pc-hub/tools/shots/tray_menu_0.4.29.png`锛坄MIYOUJI_TRAY_DEMO=1` 婕旂ず寮€鍏?+ 闅愯棌绐楀彛寤惰繜鍏ㄥ睆鎴浘锛夈€?- 鏋勫缓/閮ㄧ讲锛歚MiyoujiHub.Install.0.4.29.exe` 121,378,816 B SHA-256 `78E7756991BD8C76FE3238761E61740708BA69A546522F3A283D3975C3696E56`锛沗D:\MiYouJi` 宸叉洿鏂板苟杩愯 v0.4.29銆?- 褰掓。锛歚F:\SeeleAgest\apk-snapshots\pc-hub\MiyoujiHub.Install.0.4.29.exe` + `MANIFEST-0.4.29.md`锛堝凡鏍告簮/褰掓。鍚屽搱甯岋級+ `INDEX.md` 鏂板 0.4.29 琛岋紙鍐欏悗閲嶆柊 `(WD,AD)` 鍙锛夈€?- 鏂囨。锛歚docs/RELEASES.md` 琛?0.4.29 娈碉紙鍚唴閮ㄩ獙璇佺増 0.4.26鈥?.4.28 璇存槑锛夈€?- 楠岃瘉锛氱偣銆屾鏌ユ洿鏂般€嶁啋銆屽凡鏄渶鏂般€? 鏃ュ織銆屾洿鏂版鏌ワ細宸叉槸鏈€鏂般€嶏紱銆屽鍒舵姤鍛娿€嶈緭鍑?杩愯鏃堕暱/CPU路鍐呭瓨/绾跨▼路鍙ユ焺/璁惧/绫虫父绀?鏃ュ織 鍏ㄥ瓧娈点€?
### 寰呭姙
- 鏈疆鏀瑰姩鎻愪氦鎺ㄩ€?+ GitHub Release `v0.4.29`锛坋xe 鍋?asset锛夈€?- 鍏勫紵浼氳瘽鑻ヨ繕鍦ㄦ棫鍘嗗彶锛歚git fetch --all && git reset --hard origin/main`銆?- 鍏朵綑娌跨敤锛欱2 鍚庡崐澹板澶嶉獙銆丅4/B5銆佹槦閾佸彴璇嶈祫婧愩€佹暣椤靛彸涓嬬Щ銆丆2 鍘嗗彶琛ㄥ綊妗ｃ€? 澶?soak銆?
### 闃诲
- 鏃狅紙PC 涓夐」寰呭姙宸叉敹鍙ｏ紱鍘嗗彶娣卞害娓呯悊宸插畬鎴愬己鎺級銆?
### 涓嬩竴姝?- 鎻愪氦 0.4.29 骞跺彂甯?Release锛岀劧鍚庡洖鍒?Android 楠屾敹 backlog銆?
## 鐘舵€佹澘 2026-12-10 01:36 +08

### 宸插畬鎴?- **鍘嗗彶娣卞害娓呯悊瀹屾垚骞跺凡寮烘帹**锛歚filter-branch`锛堣寖鍥翠慨姝ｄ负銆屾牴 `tools/`銆佹牴 `p0/` + 浠绘剰璺緞 soak/watch/esp_test/esp32锛屽ぇ灏忓啓涓嶆晱鎰熴€嶏紝涓嶅啀璇激 `android/tools`銆乣pc-hub/tools`銆乣theme/tools`锛夆啋 `refs/original` 鍒犻櫎 + reflog expire + `gc --prune=now` 鈫?`git push --force-with-lease main` + `--force --tags`銆傝繙绔?`main` 鐜颁负 `694e379`锛?09 commits锛夛紝杩滅鍙揪鍘嗗彶鎵弿 0 鏉″懡涓紱`android/tools` 59 涓€乣pc-hub/tools` 28 涓€乣theme/tools` 2 涓枃浠朵粛鍦ㄦ爲涓€?- 澶囦唤锛歚F:\SeeleAgest\apk-snapshots\mirror-backup-pre-purge-2d71045.bundle`锛?66,386,855 B锛夈€乣mirror-backup-pre-purge-f52db4f.bundle`锛?66,839,234 B锛夈€?
### 寰呭姙
- 鍏勫紵浼氳瘽鑻ヨ繕鍦ㄦ棫鍘嗗彶涓婏紝闇€瑕?`git fetch --all && git reset --hard origin/main`锛堟垨閲嶆柊 clone锛夛紝鍚﹀垯浼氬啀娆℃妸鏃у巻鍙叉帹鍥炴潵銆?- 鍏朵綑娌跨敤涓婁竴鏉匡細B2 鍚庡崐澹板澶嶉獙銆丅4/B5銆佹槦閾佸彴璇嶈祫婧愩€佹暣椤靛彸涓嬬Щ銆丆2 鍘嗗彶琛ㄥ綊妗ｃ€?
### 闃诲
- 鏃狅紙娓呯悊宸插畬鎴愶紱浠呴渶纭娌℃湁鍏朵粬浼氳瘽鎸佹湁鏃?HEAD 鍚庣户缁?push锛夈€?
### 涓嬩竴姝?- 纭鍏勫紵浼氳瘽宸插悓姝ユ柊鍘嗗彶 鈫?缁х画 backlog銆?
## 鐘舵€佹澘 2026-12-10 01:25 +08

### 宸插畬鎴?- **0.4.25 / 176 宸叉瀯寤恒€侀儴缃层€佸楠?*锛氳处鍙烽〉銆屾槦閾?UID銆嶈緭鍏ユ涓庡師绁?UID 鍚屽锛堝潎 `setFixedWidth(210)` + 琛屽熬 `addStretch`锛宍pc-hub/app/ui_main.py`锛夛紱`D:\MiYouJi` 宸?robocopy 鏇存柊骞跺惎鍔?v0.4.25锛屾埅鍥?`pc-hub/tools/shots/acct_uid_equal_0.4.25.png` 涓ゆ绛夐暱銆?- **0.4.25 褰掓。**锛歚F:\SeeleAgest\apk-snapshots\pc-hub\MiyoujiHub.Install.0.4.25.exe`锛?21,374,720 B锛孲HA-256 `175E4971CC9E27B16F2D848344379D901FD833E49C2F0DCD1338D91DF47A6AE7`锛屾簮/褰掓。涓€鑷达級+ `MANIFEST-0.4.25.md`锛沗docs/RELEASES.md` 宸茶ˉ 0.4.25 娈碉紙鍚?version.py 鎴柇浜嬫晠璁板綍锛夈€?- **1.9.7 APK 褰掓。鍒?F:**锛堣ˉ涓娿€屽凡婊?10 涓€嶇殑缂哄彛锛夛細`seele-agest-1.9.7-8241e8d5.apk`锛?25,360,870 B锛孲HA-256 `8241E8D5鈥65D`锛? `MANIFEST-1.9.7-8241e8d5.json`锛屽凡鍔?`(WD,AD)` 鍙 ACL銆?- 鍘嗗彶娓呯悊锛歵ree 灞傚凡娓咃紙`2d71045`锛夛紱**娣卞害 filter-branch 鏆傜紦**鈥斺€斿彟涓€浼氳瘽鍚屾椂鍦ㄥ啓浠撳簱锛坄d413053`/`106aa26`/`54e717b`锛夛紝鏀瑰啓琚叾 `git reset --hard origin/main` 鍥為€€锛涜繙绔湭寮烘帹銆傚浠斤細`F:\SeeleAgest\apk-snapshots\mirror-backup-pre-purge-2d71045.bundle`锛?66,386,855 B锛? `refs/original` 24 涓?+ 3 涓?stash銆?
### 寰呭姙
- 鍘嗗彶娣卞害娓呯悊闇€鍦ㄦ棤骞跺彂鍐欏叆鏃堕噸璺戯紝涓旇繃婊よ寖鍥翠慨姝ｄ负銆屾牴 `tools/`銆佹牴 `p0/` + watch/soak/esp32 鍏抽敭瀛椼€嶏紝涓嶅緱璇垹 `android/tools`銆乣pc-hub/tools`銆乣theme/tools`銆?- 0.4.25 鐨?`ui_main.py` / `version.py` / `installer.py` / `version.json` / 鎴浘灏氭湭鎻愪氦锛堜笌鍏勫紵浼氳瘽鍏辩敤宸ヤ綔鍖猴紝鎻愪氦鍓嶉渶纭锛夈€?- 鍏朵綑娌跨敤涓婁竴鏉匡細B2 鍚庡崐澹板澶嶉獙銆丅4/B5銆佹槦閾佸彴璇嶈祫婧愩€佹暣椤靛彸涓嬬Щ銆丆2 鍘嗗彶琛ㄥ綊妗ｃ€?
### 闃诲
- 浠撳簱瀛樺湪骞跺彂鍐欏叆浼氳瘽锛涘巻鍙叉敼鍐欎笌鎻愪氦闇€涓茶锛岄伩鍏嶄簰鐩?`reset`/force-push銆?
### 涓嬩竴姝?- 绛夊厔寮熶細璇濆仠鎵?鈫?涓€鏉℃彁浜?0.4.25 鏀瑰姩 鈫?鍐嶅喅瀹氭槸鍚﹂噸璺戝巻鍙叉竻鐞嗐€?
## 鐘舵€佹澘 2026-12-10 01:18 +08

### 宸插畬鎴?- **B3 闄勫甫闂宸蹭慨骞跺鏍?*锛?.9.7/1097锛宑ommit `54e717b` 宸叉帹閫侊級锛氱偣杈撳叆妗嗏啋鍏ㄥ睆杈撳叆娉曞脊鍑哄悗瀵硅瘽妗嗕笂绉伙紝閿洏涓婃柟鐩存帴鍙偣銆屽彇娑?淇濆瓨銆嶏紱鐐广€屼繚瀛樸€嶆敼鍚嶆垚鍔燂紙`绫虫父濮珺 路 192.168.1.10:54941`锛夆啋 PASS銆?- **A2 澶嶆牳锛?.9.7/1097锛?*锛歚鏈湴璁板繂` 椤垫粴鍔ㄥ埌搴曢儴锛屻€岄暱鏈熻蹇?N 鏉°€嶄笅鏂瑰彲瑙佺孩鑹层€屾竻绌哄璇濊蹇嗐€嶄笖灞呬腑 鈫?PASS銆?- **A1 澶嶆牳娌跨敤**锛歚杩炴帴璇婃柇` 寮圭獥銆屽彂閫佹祴璇曚簨浠躲€嶅湪鏈疆 1.9.7 涓婂啀娆¤Е鍙戞垚鍔燂紙EventRepository 鍑虹幇 `AUTOMATION.STARRAIL` 鍗＄墖锛夈€?- **闈欓煶鏃舵闂ㄦ帶澶嶆牳锛圔2 鍓嶅崐锛?*锛氬紑鍏冲疄娴嬩负銆屽惎鐢ㄣ€?3:00鈥?8:00銆嶏紝01:01 瑙﹀彂 `automation.starrail`锛堝墠鍙帮級鈫?logcat `voice take` + `rule=bettergi_dragon_end mode=speak`锛屼絾鐣岄潰鍙嚭鐜?`浜嬩欢锛氫竴鏉￠緳瀹屾垚锛歲uiet-test-D` 娴眰锛坄lightOnly` 璺緞锛夛紝鏈繘鍏?`speak` 鈫?闈欓煶鏃舵鎷︽埅鐢熸晥锛堟棤澹颁晶 PASS锛夛紱鍚庡崐銆岄潤闊冲叧闂啋鏈夊０銆嶅洜涓灑绂荤嚎鏈畬鎴愩€?- **淇 `pc-hub/app/version.py` 缂栫爜鎹熷潖**锛氭枃浠惰浠?GBK 鍐欏嚭锛宍REPO` 琛屼笌涓婁竴鏉℃敞閲婂悎骞舵垚涓€琛岋紙`NameError: name 'REPO' is not defined`锛屼腑鏋㈡棤娉曞惎鍔級銆傚凡鎸?HEAD 鍘熸枃閲嶅啓涓?UTF-8锛屼繚鐣欏厔寮熶細璇濈殑 `0.4.25 / 176 / BUILD_TIME 2026-12-10 01:05`锛沗python -c ast.parse` 閫氳繃銆?*璇ヤ慨澶嶇暀鍦ㄥ伐浣滃尯鏈彁浜?*锛堝悓宸ヤ綔鍖鸿繕鏈夊厔寮熶細璇濈殑 `ui_main.py` / `installer/gui/installer.py` / `version.json` 鏀瑰姩锛岄伩鍏嶆贩鎻愪氦锛夈€?- 璁剧疆鐘舵€佸鍘燂細闈欓煶鏃舵寮€鍏冲凡鎭㈠銆屽惎鐢ㄣ€?3:00鈥?8:00銆嶏紙澶嶆祴鏃舵浘涓存椂鍏抽棴锛夈€?
### 寰呭姙
- B2 鍚庡崐锛氫腑鏋㈡仮澶嶅悗娓?`at_<rule>` 鍐峰嵈锛堟垨鎹㈡湭鍐峰嵈瑙勫垯锛夊娴嬨€岄潤闊冲叧闂啋鏈夊０銆嶃€?- B4/B5锛氫腑鏋㈢ǔ瀹氬悗澶嶉獙锛圔4 鍚庡彴鎾姤浠嶇己 `閿勫ぇ鍦癭 鍙拌瘝璧勬簮锛汢5 妗ュ湪绾跨巼锛夈€?- 鏄熼搧鑷姩鍖栧悗鍙版挱鎶ユ棤澹帮紙缂哄彴璇嶈祫婧愶紝鎸?`StandbyVoiceBank` 濂戠害涓嶅姞 TTS 鍏滃簳锛夈€?- 鏁撮〉鍙充笅绉伙細Nova 3e 妯睆鍋跺彂鍙?涓嬬Щ 鈮?0px銆?- 1.9.7/1097 褰掓。锛歚F:\SeeleAgest\apk-snapshots\` 宸叉弧 10 涓紝闇€鍏堝垹鏈€鏃у啀鍐欐柊 manifest銆?
### 闃诲
- **涓灑绂荤嚎**锛氬彟涓€浼氳瘽姝ｅ湪閲嶅啓浠撳簱鍘嗗彶骞堕噸寤?PC 涓灑锛圥yInstaller 杩涚▼鍦ㄨ窇锛夛紝`pc-hub/config.json` 鐨?`webhook_port` 涓?18103銆乣ws_port` 涓?0锛堜笌鏈満 8088/54334 鐢熶骇閰嶇疆涓嶄竴鑷达級锛屾墜鏈轰晶 `clients=0`锛屾棤娉曞仛 B2 闊抽 A/B銆丅4銆丅5銆傜瓑鍏勫紵浼氳瘽瀹屾垚涓灑鍚姩鍚庡啀澶嶉獙銆?- `F:\SeeleAgest\apk-snapshots\seele-agest-1.9.6-a12-0ce1a95d.apk` 璇诲彇琚嫆锛坄Get-FileHash` Access denied锛宍icacls` 涓庣浉閭诲彲璇绘枃浠朵竴鑷达級锛屾棤娉曞绠?SHA-256銆?
### 涓嬩竴姝?- 涓灑鎭㈠鍚庯細B2 闊抽 A/B 鈫?B4/B5 鈫?褰掓。 1.9.7 鈫?鏁撮〉鍙充笅绉?inset 鏀跺彛銆?
## 鐘舵€佹澘 2026-12-10 00:58 +08

### 宸插畬鎴?- **B3 闄勫甫闂宸蹭慨锛堟í灞忔敼鍚嶅璇濇琚緭鍏ユ硶閬尅锛?*锛歚renameHub()`锛坄MainActivity.kt:3163`锛夋妸淇濆瓨閫昏緫鎶芥垚 `commit`锛岀粰杈撳叆妗嗗姞 `imeOptions=IME_ACTION_DONE` + `setOnEditorActionListener`锛屽璇濇绐楀彛鍔?`SOFT_INPUT_STATE_VISIBLE or SOFT_INPUT_ADJUST_RESIZE`銆傜湡鏈哄楠岋細鐐硅緭鍏ユ寮瑰嚭鍏ㄥ睆杈撳叆娉曞悗锛屽璇濇鏁翠綋涓婄Щ鍒伴敭鐩樹笂鏂癸紝銆屽彇娑?淇濆瓨銆嶇洿鎺ュ彲鐐癸紱鐐广€屼繚瀛樸€嶁啋 鏀瑰悕 `绫虫父濮珺` 鐢熸晥锛坄鏈€杩戜腑鏋 鏄剧ず `绫虫父濮珺 路 192.168.1.10:54941`锛夆啋 PASS銆?- **1.9.7/1097 閲嶆柊鏋勫缓锛堝惈涓婅堪淇锛?*锛歚android/app/build/outputs/apk/release/app-release.apk`锛?026-12-10 00:56:55锛?25,360,870 B锛孲HA-256 `8241E8D5BA536F9F235FDCD83FC405DE7676366F2170A587A295B76E0FD2F65D`锛屽凡瑁呮満锛坄dumpsys package` = 1.9.7 / 1097锛夈€?- 鍏朵綑 A1/A2/B1/B2/B4 缁撹瑙佷笅涓€鍧楃姸鎬佹澘锛?0:50锛夈€?
### 寰呭姙
- B2 澹板澶嶉獙锛堟崲鏈喎鍗磋鍒欙紝濡?`expedition`锛夈€?- 鏄熼搧鑷姩鍖栧悗鍙版挱鎶ユ棤澹帮紙缂哄彴璇嶈祫婧愶紝鎸?`StandbyVoiceBank` 濂戠害涓嶅姞 TTS 鍏滃簳锛夈€?- 鏁撮〉鍙充笅绉伙細Nova 3e 妯睆鍋跺彂鍙?涓嬬Щ 鈮?0px銆?- 1.9.7/1097 褰掓。锛歚F:\SeeleAgest\apk-snapshots\` 宸叉弧 10 涓紝闇€鍏堝垹鏈€鏃у啀鍐欐柊 manifest銆?- C2锛歚RELEASES.md` 鍘嗗彶琛ㄦ嫨鏈哄綊妗ｅ埌 HISTORY銆?
### 闃诲
- `F:\SeeleAgest\apk-snapshots\seele-agest-1.9.6-a12-0ce1a95d.apk` 涓庡悓鍚?manifest 璇诲彇琚嫆锛坄Get-FileHash`/FileStream Access denied锛宍icacls` 涓庣浉閭诲彲璇绘枃浠朵竴鑷达級锛屾棤娉曞绠?SHA-256銆?
### 涓嬩竴姝?- 涓嬩竴浼氳瘽锛欱2 澹板澶嶉獙 鈫?褰掓。 1.9.7 鈫?鍐嶆寜 backlog 鎺ㄨ繘鏁撮〉鍙充笅绉?inset 鏀跺彛銆?
## 鐘舵€佹澘 2026-12-10 00:50 +08

### 宸插畬鎴?- **A1/A2 璁剧疆椤规惉杩侊紙1.9.6/1096锛屽凡褰掓。 a12锛?*
  - A1锛氥€屽彂閫佹祴璇曚簨浠躲€嶈繘 璁剧疆鈫掍腑鏋笌缃戠粶鈫掕繛鎺ヨ瘖鏂?寮圭獥锛坄MainActivity.kt:2313`锛夛紝鐪熸満鐐瑰嚮鍚?EventRepository 鐢熸垚涓ゅ紶 `DRAGON.END 涓€鏉￠緳瀹屾垚锛堟湰鍦版祴璇曪級` 鍗＄墖 鈫?PASS銆?  - A2锛氥€屾竻绌哄璇濊蹇嗐€嶆惉 鏈湴璁板繂椤靛簳閮紙`MainActivity.kt:4670`锛夛紝鐪熸満婊氬姩鍒板簳閮ㄥ彲瑙佺孩鑹叉寜閽紝闀胯鏄庡湪銆岄暱鏈熻蹇?N 鏉°€嶄笅鏂?鈫?PASS锛?.9.6 瑁呮満鐗堝疄娴嬶級銆?- **B1 閫氱煡鐐瑰嚮**锛氱珫灞忛€氱煡鏍忕偣 `automation.starrail` 閫氱煡 鈫?App 鍥炵粓绔〉骞惰仛鐒﹁鍗＄墖銆佹诞灞傛樉绀恒€屼簨浠跺崱鐗囷細automation.starrail銆嶁啋 PASS銆?- **B3 澶氫腑鏋㈡敼鍚?*锛歚璁剧疆鈫掍腑鏋笌缃戠粶鈫掓渶杩戜腑鏋⑩啋鏀瑰悕`锛屾敼鎴?`BedroomHub` 鈫?淇濆瓨鍚庡垪琛ㄤ负 `BedroomHub 路 192.168.1.10:53405`锛岃缃〉閲嶅紑浠嶅湪 鈫?PASS銆?  - 闄勫甫闂锛氭í灞忓叏灞忚緭鍏ユ硶浼氱洊浣忓璇濇鐨勩€屽彇娑?淇濆瓨銆嶏紝蹇呴』鍏堟寜杩斿洖閿敹璧疯緭鍏ユ硶鎵嶇偣寰楀埌锛堝緟淇細瀵硅瘽妗?`setSoftInputMode(ADJUST_RESIZE)` 鎴栨寜閽笂绉伙級銆?- **B4 鏄熼搧鑷姩鍖栦簨浠?*锛歚POST http://127.0.0.1:8088/automation/starrail`锛坆ody `{"title":"閿勫ぇ鍦板畬鎴?,"content":"..."}`锛夆啋 鎵嬫満 `/events` 鍑虹幇 `AUTOMATION.STARRAIL` 鍗＄墖銆侀€氱煡锛宍diag voice take ev=automation.starrail` + `rule=done line=鍋氬畬浜嗭紝鐪熸銆?mode=speak` 鈫?PASS銆?  - 缂哄彛锛氳闊冲簱 `assets/voice/seele/manifest.json` 鏃犮€岄攧澶у湴瀹屾垚鍟︺€嶅彴璇?鈫?`AssistantService.starrailSpeak` 闈欓粯杩斿洖 false锛屾墍浠ュ悗鍙帮紙App 涓嶅湪鍓嶅彴锛夌殑鑷姩鍖栦簨浠?*娌℃湁澹伴煶**锛屽彧鏈夊墠鍙颁簨浠惰闊宠鍒欎細鍑哄０銆傚缓璁ˉ鍙拌瘝鎴栫粰 service 璺緞鍔犲厹搴曘€?- **B2 闈欓煶鏃舵**锛氫唬鐮侀棬鎺у凡鍦ㄤ袱鏉¤矾寰勶紙`AssistantService.kt:473-479` 鑷姩鍖栥€乣MainActivity.kt:673/691` 浜嬩欢璇煶锛夛紱1.9.7/1097 宸茶鏈恒€傜湡鏈鸿娴嬶細闈欓煶鏃舵鍐呭彧鏈?`voice take`锛屾棤 `rule=... mode=speak` 鎾斁璇佹嵁锛涗絾瑙勫垯鍐峰嵈锛坄VoiceCenter.takeAction` 鐨?`at_<rule>` 10 鍒嗛挓锛変細璁╁悓瑙勫垯鐭椂闂村娴嬬洿鎺ヨ繑鍥?null锛?*鏈彇寰楀０瀛﹁瘉鎹紝鏍囬儴鍒嗛€氳繃**銆?- 褰掓。锛歚seele-agest-1.9.6-a12-0ce1a95d.apk`锛?25,360,874 B锛? manifest锛汸C 0.4.24 宸插彂銆?- 鏂囨。锛歚docs/RELEASES.md` 椤堕儴琛?Android 1.9.6/1.9.7 涓?PC 0.4.24 涓夋锛堢増鏈彿/鏋勫缓鍙?鐏板害/鍥炴粴/璐熻矗浜猴級銆?
### 寰呭姙
- B2 澹板澶嶉獙锛氬厛娓?`at_done` 瑙勫垯鍐峰嵈锛堟垨鎹㈡湭鍐峰嵈瑙勫垯锛屽 `expedition`锛夛紝鍐嶅湪闈欓煶鏃舵 A/B 鍚勮Е鍙戜竴娆★紝纭銆屾湁澹?鏃犲０銆嶃€?- 妯睆鏀瑰悕瀵硅瘽妗嗚杈撳叆娉曢伄鎸★紙B3 闄勫甫闂锛夈€?- 鏄熼搧鑷姩鍖栧悗鍙版挱鎶ユ棤澹帮紙缂哄彴璇嶈祫婧愶級銆?- 鏁撮〉鍙充笅绉伙細Nova 3e 妯睆鏃跺伓鍙戞暣椤靛彸+涓嬬Щ绾?90px锛堥粦妗嗭級锛涗笅涓€娆℃墜娈垫寜 BRIEF锛歚LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS` + insets 璁″叆 padding銆?- 1.9.7/1097 灏氭湭褰掓。鍒?`F:\SeeleAgest\apk-snapshots\`锛堢幇鏈?10 涓?APK 宸插埌淇濈暀涓婇檺锛岄渶鍏堝垹鏈€鏃э級銆?- C2 鏀跺熬锛歚RELEASES.md` 鍘嗗彶琛紙0.0.x 琛岋級浠嶆贩鍦ㄩ娈碉紝鍙嫨鏈烘暣琛ㄥ綊妗ｅ埌 HISTORY銆?
### 闃诲
- `F:\SeeleAgest\apk-snapshots\` 涓?`seele-agest-1.9.6-a12-0ce1a95d.apk` 涓庡悓鍚?manifest 鐜板湪**璇诲彇琚嫆**锛圓CL 涓庣浉閭绘枃浠剁浉鍚屻€乻ize 鍙锛孏et-FileHash/FileStream 鍧?Access denied锛夛紝瀵艰嚧鏃犳硶澶嶇畻 SHA-256锛涢渶涓嬫鎺掓煡锛堢枒浼兼枃浠惰鍗犵敤鎴?F: 鍗疯繃婊ら┍鍔級銆?
### 涓嬩竴姝?- 涓嬩竴浼氳瘽鍏堝仛 B2 澹板澶嶉獙 + 褰掓。 1.9.7锛屽啀鎸?backlog 鎺ㄨ繘銆屾暣椤靛彸涓嬬Щ銆峣nset 鏀跺彛銆?
## 鐘舵€佹澘 2026-12-10 00:24 +08

### 宸插畬鎴?- PC 0.4.24锛?75锛夋墭鐩樿彍鍗曡ˉ榻愶紝宸茶蛋瀹屽崟鏉＄洰娴佺▼锛?  - `app/tray.py` 鐘舵€佽鏂板銆屾槦閾侊細寮€鎷撳姏 x/y 路 瀹炶 a/b銆嶃€岀背娓哥ぞ锛氬凡鏇存柊 路 UID / 璇诲彇澶辫触 / 闄愭祦鍐峰嵈 MM:SS銆嶏紱鑿滃崟鏂板銆屾墦寮€閰嶇疆鐩綍銆嶃€屽鍒?Webhook 鍦板潃銆嶏紙鍓创鏉?+ 鏃ュ織锛夈€?  - `tmp_test_tray.py` 4 椤规柇瑷€閫氳繃锛堣彍鍗?7 椤广€佺姸鎬佽 disabled銆佹槦閾?绫虫父绀炬枃鏈€佸壀璐存澘銆佺┖ `_path` warn 鍒嗘敮锛夈€?  - 鏋勫缓 `MiyoujiHub.Install.0.4.24.exe`锛?21,373,184 B锛孲HA-256 `E53F29824982A218A2FDDE33E1885C915E48A9580D62AAF0338871FF1F505B65`锛夛紱閮ㄧ讲鍒?`D:\MiYouJi` 鍚?`v0.4.24 鍚姩`銆乣鎵嬫満宸茶繛鎺? ANE-AL00`銆?  - 褰掓。 `F:\SeeleAgest\apk-snapshots\pc-hub\`锛?.4.24 + `MANIFEST-0.4.24.md` + `INDEX.md` 0.4.24 琛岋紝ACL 鎷掑啓锛夈€?- 鍙戝竷锛歝ommit `1b3cd55` 宸叉帹閫侊紱GitHub Release v0.4.24 寤哄ソ锛?https://github.com/SeeleVollerei963/Miyouji-Hub/releases/tag/v0.4.24>锛夛紝asset digest `sha256:e53f2982鈥?05b65` 涓庢湰鍦颁竴鑷达紱raw `version.json` 鈫?200 latestVersion 0.4.24锛?`releases/latest` = v0.4.24銆?- 鏂囨。锛歚docs/RELEASES.md` 澧?0.4.24 娈碉紙鍚€屽疄鏃舵墭鐩樿彍鍗曟埅鍥炬湭鍙栧埌銆嶇殑宸茬煡闄愬埗锛夈€?
### 寰呭姙
- 鎻愪氦鎺ㄩ€?0.4.24 鏂囨。涓庝唬鐮侊紱寤?GitHub Release `v0.4.24`銆?- 瑙傚療 1034 鏄惁鑷剤锛堝閮ㄩ鎺э紱鍐峰嵈闃舵 5鈫?0鈫?0鈫?0锛夈€?- 鍏朵綑 PC 寰呭姙锛歁4 鎬ц兘鑷椤点€?4h 绋冲畾鎬ч獙鏀躲€佹槦閾佹湭鐭ヤ簨浠跺吋瀹广€佸畨瑁呭櫒鍏ㄦ祦绋嬪疄璺戙€丳C_PIVOT_PLAN 鏂囨。鍚屾銆丆I 娉ㄥ叆 versionCode銆?- Android锛氭槦閾佹€佸乏渚?cutout 瑁佸垏寰呬慨銆?
### 闃诲
- 鏃犮€?
### 涓嬩竴姝?- 0.4.24 宸叉敹鍙ｏ紙鎻愪氦/Release/褰掓。/鏂囨。榻愶級銆備笅涓€椤规寜 backlog 鍋氥€孧4 鎬ц兘鑷椤点€嶃€?## 鐘舵€佹澘 2026-12-10 00:10 +08

### 宸插畬鎴?- PC 0.4.23锛?74锛? Android 1.9.4锛?094锛夛細鏈疆涓夐」寰呭姙鍏ㄩ儴钀藉湴銆?  - UDP 鏄庢枃浠ょ墝 鈫?鍙€夛細鏂伴厤缃?`udp_include_token`锛堥粯璁?true锛夛紝璁剧疆 鈫?鏁版嵁涓庣綉缁?鏂板銆屽箍鎾惡甯﹂厤瀵逛护鐗屻€嶅紑鍏筹紱鍏抽棴鍚庡箍鎾负 `MIYOUJI_HUB:<ip>:<port>:`锛? 娈碉紝鏃犱护鐗岋級銆?  - 浣庣數閲?P1 / 鐘舵€佸埛鏂帮細`Hub.add_client()` 閲嶈繛涓嶅啀鍐叉帀 `low_power` 绛夊瓧娈碉紱`update_phone()` 鐨勮ˉ鍙戜粎鍦ㄧ‘鏈夊鎴风鏃舵墽琛岋紝绂荤嚎鏃朵簨浠剁暀鍦ㄩ槦鍒楃瓑 hello 琛ュ彂锛涙帶鍒跺彴璁惧鍗＄墖鏄剧ず銆屼綆鐢甸噺路鏆傜紦鎺ㄩ€侊紙闃熷垪 n锛夈€嶃€?  - 杩涚▼闄嶆潈锛氱湡瀹炴闈㈠娴?`GetPriorityClass=0x40`锛屽惎鍔ㄦ棩蹇椼€岃繘绋嬩紭鍏堢骇锛欼DLE(鏈€浣?銆嶏紝纭鐢熸晥銆?  - Android 閰嶅锛歚HubDiscovery` 鎺ュ彈 2 娈靛箍鎾€乣saveHub` 绌?token 涓嶈鐩栧凡閰嶅浠ょ墝锛堝叧浠ょ墝鍚庢墜鏈轰笉鎺夌嚎锛夈€?- 楠岃瘉锛歚tmp_test_power_udp.py` 4 椤规柇瑷€閫氳繃锛涚湡鏈?UDP 鎶撳寘涓ゆ€佹纭紙`鈥?54182:0D4304` / `鈥?50939:`锛夛紱Android `assembleRelease` 閫氳繃骞?`adb install -r` 鍒?Q3锛汸C 鎴浘 `pc-hub/tools/shots/settings_0.4.23.png`锛堟柊寮€鍏炽€乿0.4.23 (174)锛夈€?- 浜嬫晠涓庢仮澶嶏細璋冭瘯涓?`config.json` 琚?PowerShell `ConvertFrom-Json` 閲嶅啓寮傚父锛屼腑鏋㈤噸鏂扮敓鎴愪护鐗岋紝鎵嬫満杩炵画 `鎷掔粷杩炴帴锛圱oken 閿欒锛塦锛涙仮澶嶅箍鎾护鐗屽悗鎵嬫満 00:07:03 鑷姩閲嶈繛锛坄鎵嬫満宸茶繛鎺? ANE-AL00`锛夛紝鏃犻渶鎵爜銆傛暀璁細鍏堝仠杩涚▼銆佺敤 python json 鍐欍€佸嬁缁?PSCustomObject 杩藉姞灞炴€с€?- 褰掓。锛歚F:\SeeleAgest\apk-snapshots\pc-hub\MiyoujiHub.Install.0.4.23.exe`锛圫HA-256 `B86E8814鈥433A`锛? `MANIFEST-0.4.23.md`锛汚PK `F:\SeeleAgest\apk-snapshots\seele-agest-1.9.4-1094-f2366347.apk`锛坄F2366347鈥?A819`锛夛紱`INDEX.md` 琛?0.4.23 涓?Android 琛紱ACL `Everyone:(WD,AD)` 鎷掑啓銆佽鍙栨牎楠岄€氳繃銆?
### 寰呭姙
- 瑙傚療 1034 鏄惁鑷剤锛堝澶栭儴椋庢帶锛屼唬鐮佷晶宸叉敹鍙ｏ紱鍐峰嵈闃舵鐜颁负 5鈫?0鈫?0鈫?0 灏侀《锛夈€?- PC 绔叾浣欏緟鍔烇細`minVersion` 鎭?0.0.1 涓庣伆搴﹂厤缃簮銆丮4 鎬ц兘鑷椤点€?4h 绋冲畾鎬ч獙鏀躲€佹槦閾佺湡瀹炰簨浠?鏈煡浜嬩欢鍏煎銆佹墭鐩樿彍鍗曡ˉ榻愩€佸畨瑁呭櫒鍏ㄦ祦绋嬪疄璺戙€丳C_PIVOT_PLAN 鏂囨。鍚屾銆丆I 娉ㄥ叆 versionCode銆?- Android 寰呭姙锛氭槦閾佹€佸乏渚у唴瀹逛粛鏈夎鍒囷紙cutout inset锛夊緟淇€?
### 闃诲
- 鏃狅紙澶栭儴椋庢帶鍙奖鍝嶇背娓哥ぞ鏁版嵁鍒锋柊锛屼笉闃绘柇鏋勫缓/鍙戝竷锛夈€?
### 涓嬩竴姝?- 鏀跺彛 0.4.23/1.9.4锛氭彁浜ゆ帹閫侊紱涓嬩竴涓?PC 寰呭姙寤鸿鍋氥€屾墭鐩樿彍鍗曡ˉ榻愩€嶆垨銆孧4 鎬ц兘鑷椤点€嶃€?
## 鐘舵€佹澘 2026-12-09 23:25 +08

### 宸插畬鎴?- PC 0.4.22锛?73锛夛細绫虫父绀?1034 闄愭祦淇鈥斺€旀帰娴嬭姹傞棿闅?1.2s銆佽鑹插弽鏌ュ悗鍙墦杩斿洖鍖烘湇銆?034 闃舵鍐峰嵈 5/10/20/30 鍒嗛挓骞惰 `miyoushe_cooldown_hits`銆佸喎鍗寸粨鏉熻嚜鍔ㄨˉ楠岃瘉銆乣tick()` 闈為樆濉炰簰鏂ャ€佹槦閾佷究绗哄喎鍗存湡鏆傚仠锛涜处鍙烽〉鍊掕鏃?闀挎彁绀鸿嚜鍔ㄦ崲琛屻€佽缃〉銆岀珛鍗虫媺鍙栥€嶅喎鍗存湡缃伆銆?- 瀹炴祴锛?2:41:24 / 22:46:41 / 22:56:41 / 23:16:55 鍥涗釜鍐峰嵈鐐瑰潎鏃犱汉宸ユ搷浣滆嚜鍔ㄦ帰娴嬶紝1034 闃舵 10鈫?0鈫?0 鍒嗛挓灏侀《锛堢 4 娆★級锛涙埅鍥?`pc-hub/tools/shots/acct_pending_0.4.22.png`銆乣acct_0.4.22_after_verify.png`銆乣settings_cooldown_0.4.22.png`銆?- 鍙戝竷锛欸itHub Release `v0.4.22`锛坧rivate锛塧sset 121,372,672 B / `9BC02F33鈥?6313A1`锛涘綊妗?`F:\SeeleAgest\apk-snapshots\pc-hub\`锛?.4.21/0.4.22 + MANIFEST + INDEX.md锛孉CL `Everyone:(WD,AD)` 鎷掑啓锛夛紱`git push origin main` 瀹屾垚銆?- 鍐冲畾缈昏浆锛?3:25 瀹氱殑銆屼繚鎸?private 鑷敤銆嶅凡浜?23:55 鏀逛负 **public**锛涙棭鏈熷疄楠岀洰褰曚粠鍏ㄩ儴鍘嗗彶娓呴櫎锛屽尶鍚?raw `version.json` 涓?`releases/latest` 鍧?200 鈫?鏇存柊妫€鏌ユ仮澶嶅彲鐢ㄣ€?- 鍏ㄥ眬鐑敭锛氱敤鎴峰凡淇娉ㄥ唽锛宍Ctrl+Alt+M` 鍙敤锛堝師 `绯荤粺鎷掔粷锛坈ode 0锛塦 椤瑰叧闂級銆?
### 寰呭姙
- 瑙傚療 1034 鑳藉惁鑷剤锛堜笅涓€妗?30 鍒嗛挓锛岀害 23:46 鑷姩璇曪級锛涙垚鍔熷悗纭璐﹀彿椤垫爲鑴?濮旀墭鍥炲～銆佹槦閾佷究绗烘仮澶嶆棩蹇椼€?- PC 绔叾浣欏緟鍔烇細鍏ㄥ眬鐑敭 `Ctrl+Alt+M` 娉ㄥ唽澶辫触锛坈ode 0锛夈€乣minVersion` 鎭?0.0.1 涓庣伆搴﹂厤缃簮銆丮4 鎬ц兘鑷椤点€?4h 绋冲畾鎬ч獙鏀躲€佹槦閾佺湡瀹炰簨浠?鏈煡浜嬩欢鍏煎銆佹墭鐩樿彍鍗曡ˉ榻愩€佸畨瑁呭櫒 0.4.22 鍏ㄦ祦绋嬪疄璺戙€佸綊妗ｄ繚鐣欑瓥鐣ワ紙鑴氭湰 4 鐗?vs 鍗忚 10 鐗堬級銆丳C_PIVOT_PLAN 鏂囨。鍚屾銆丆I 娉ㄥ叆 versionCode銆乁DP 鏄庢枃 token 鍙€夊姞鍥恒€佽繘绋嬮檷鏉冨娴嬨€佷綆鐢甸噺 P1 澶嶆牳銆?
### 闃诲
- 绫虫父绀?1034 灞炲閮ㄩ鎺х獥鍙ｏ紝浠ｇ爜渚у凡鏃犳斁澶ц涓猴紝鍙兘绛夊叾瑙ｉ櫎锛涜嫢 1 灏忔椂涓嶉€€鍐嶆崲缃戠粶/鎹?Cookie銆?
### 涓嬩竴姝?- 绛?23:46 閭ｆ鑷姩鎺㈡祴缁撴灉锛涙棤寮傚父鍒欐敹鍙?0.4.22锛岃浆涓嬩竴涓?PC 寰呭姙锛堝缓璁厛淇儹閿級銆?
## 鐘舵€佹澘 2026-12-09 15:00 +08

### 宸插畬鎴?- Android 1.9.2锛?092锛夛細`need_update` 閫氱煡鐐瑰嚮鎵撳紑涓嬭浇椤碉紙ACTION_VIEW锛夈€佹枃妗堝惈鏈€浣庣増鏈€佹娊灞?璁剧疆椤垫樉绀?`1.9.2 (1092)`锛涘疄娴嬮€氱煡 id=30002 鏍囬銆岀背娓稿К涓灑闇€瑕佹洿鏂般€嶆枃妗堝惈 1.9.3銆?- PC 0.3.0锛?50锛夛細鏄熼搧鎺у埗鍙伴〉闈㈡鏋讹紙寮€鎷撳姏/姣忔棩瀹炶/妯℃嫙瀹囧畽 + 鎺ュ叆璇存槑锛屼晶鏍忓惎鐢級锛沶eed_update 甯?`url`銆?- 娴佺▼锛歚release.ps1` 鑷姩褰掓。褰撳墠 APK銆佹棫鍖呯Щ鍏?`_legacy-2026-12-09`銆佽嚜鍔ㄥ啓 `docs/RELEASES.md`锛堟湰娆″凡鑷姩鍐欏叆 0.3.0 琛岋級銆?- Release v0.3.0 assets锛歚MiyoujiHub.Install.0.3.0.exe` + `seele-agest-1.9.2.apk`锛涘綊妗ｄ粎淇濈暀 1.9.2銆?
### 寰呭姙
- 0.3.1+锛歐ebhook 鏈煡浜嬩欢鍏煎娴嬭瘯锛沢ame 鍓嶇紑璺敱锛堟槦閾佺湡瀹炰簨浠舵帴鍏ワ級銆?- 缁濆尯闆讹細鎸夌敤鎴疯姹傛殏涓嶅仛銆?- 浠撳簱 Public/鑷缓婧愶細鑷敤鏆傜紦銆?
### 涓嬩竴姝?- 瑙傚療 1.9.2 涓?0.3.0 涓€鍛ㄦ棩蹇楋紱鏃犲紓甯稿悗鎶?`min_phone_code` 鎶埌 1092銆?## 鐘舵€佹澘 2026-12-09 14:10 +08

### 宸插畬鎴?- PC `0.1.0`锛?47锛夛細鍙岀鐗堟湰閿佷笂绾匡紙WS hello 甯?version_code/min_hub/min_phone_code锛汸C 瀵逛綆浜?`min_phone_code` 鐨勬墜鏈轰笅鍙?`need_update` 骞舵柇寮€锛涙墜鏈?1.9.1 鎺ユ敹鍚庨€氱煡+10 鍒嗛挓閫€閬匡級銆?- 楠岃瘉锛歚min_phone_code=1092` 鈫?鏃ュ織銆屾墜鏈虹鐗堟湰杩囦綆锛?091 < 1092锛夛紝宸叉柇寮€骞舵彁绀烘洿鏂般€嶏紝鎵嬫満琚涪锛涙仮澶?1091 鈫?`/health` `clients=1 ver=1.9.1 code=1091`銆?- Android `1.9.1`锛?091锛夛細涓婃姤 `app_version_code`銆佸鐞?`need_update`銆乥anner 鎸?code 姣旇緝锛涘綊妗?`F:\SeeleAgest\apk-snapshots\seele-agest-1.9.1.apk`锛坰ha256 `017978E6鈥?187`锛夛紝1.9.0 绉诲叆 `_legacy-2026-12-09`銆?- 瀹夎鍣?`MiyoujiHub.Install.0.1.0.exe` 121,183,232 B / `85B126AA鈥?814`锛汥:\MiYouJi 宸查儴缃层€?
### 寰呭姙
- 鏅€氬彂鐗堣蛋琛ヤ竵锛?.1.1锛夛紝鐗堟湰鍙锋案涓嶅鐢紱涓嬫 APK 褰掓。 1.9.2銆?- 鐏板害鐧藉悕鍗?浜戞帶 minVersion 鐨勩€岄厤缃簮銆嶅皻鏈帴鍒?settings锛屽厛鎵嬪伐鏀?config/浜戠 JSON銆?- 澶氭父鎴?0.2.0 瑙勫垝锛氭槦閾佹帶鍒跺彴椤甸潰妗嗘灦锛圲I 鍒嗗尯宸插湪渚ф爮鍗犱綅锛夈€?
### 闃诲
- 鏃犮€?
### 涓嬩竴姝?- 鍙戝竷 v0.1.0 Release锛坋xe + APK 1.9.1锛夊苟鎺ㄩ€侊紱瑙傚療涓€鍛ㄦ棩蹇楀啀鍔?`min_phone_code`銆?## 鐘舵€佹澘 2026-12-09 12:20 +08

### 宸插畬鎴?- 0.0.4锛氭洿鏂板脊绐楁棩蹇楅潰鏉挎敼鐢ㄨ摑鑹茬背娓稿К搴曞浘锛坄assets/notes_bg.jpg`锛屾ā绯?鏆楀寲+鑷粯鍦嗚钂欏眰锛夛紱璁剧疆椤典簩缁寸爜 88鈫?0px锛汻elease v0.0.4 宸蹭笂浼狅紙exe+apk锛夛紝`D:\MiYouJi` 宸?0.0.4锛宲ush `b513f2d`銆?
### 杩涜涓?- 绛夌敤鎴风‘璁ょ増鏈噸绠楀彛寰勶細A) 0.0.1=绗竴涓紑鍙戝寘銆佷箣鍚庨€愬寘 +0.01锛堝綋鍓?0.0.4锛夛紱B) 鍘嗗彶 1.00鈥?.63 鍏ㄩ儴绾冲叆閲嶆帓骞剁粺涓€鏀?PC/Android/鏂囨。銆?
### 闃诲
- 鐗堟湰鍙ｅ緞鏈畾锛屾殏涓嶅姩 Android `versionName` 涓庡巻鍙叉枃妗ｆ敼鍚嶃€?
### 涓嬩竴姝?- 鐢ㄦ埛纭 B 鍚庯細缁熻鍘嗗彶鍙畨瑁呭寘 鈫?鐢熸垚鏃р啋鏂版槧灏勮〃 鈫?鏀?version.py/Android/docs 鈫?鍑烘柊鍖呫€?## 鐘舵€佹澘 2026-12-09 11:48 +08

### 宸插畬鎴愶紙鐗堟湰浣撶郴閲嶇疆 0.0.1锛?- 鏃х増鏈鍒欙紙4.x / UI x.yy锛夋暣浣撳簾姝紱璇箟鍖栫増鏈?+ versionCode 鍏堣钀藉湴銆?- `app/version.py` 鍗曚竴鏉ユ簮锛?.0.1 / code 1 / MIN_SUPPORTED / compare 鍒嗘鏁板€兼瘮杈冿級锛沗pc-hub/version.json`锛沗docs/VERSIONING.md`銆乣docs/RELEASES.md`锛沗AGENTS.md` 绗?5 鑺傛敼鍐欍€?- 鏇存柊妫€鏌ワ細`app/updater.py` 璇?GitHub `releases/latest`锛沗UpdateDialog`锛堢珛鍗虫洿鏂?绋嶅悗 3 澶╋級锛涜缃〉銆岀増鏈?/ 妫€鏌ユ洿鏂般€嶃€?- `build_installer.ps1` 鏀硅 `app/version.py`锛屽畨瑁呭寘鍛藉悕闅?versionName锛?.0.1 瀹夎鍖呭凡鏋勫缓骞堕儴缃?`D:\MiYouJi`銆?- Release `v0.0.1` 鍙戝竷涓€?
### 寰呭姙
- Android 渚ц縼绉伙細versionName 璇箟鍖栵紙寤鸿 0.0.1锛夈€乿ersionCode 淇濇寔鍗曡皟閫掑锛堢幇 1002+锛屼笉鍙洖閫€锛夈€?- 鐏板害鍒嗘《涓?minVersion 鏈嶅姟绔厤缃簮锛堝綋鍓?latest 鏉ヨ嚜 GitHub锛宮in 涓轰唬鐮佸厹搴曪級銆?- CI 娉ㄥ叆 versionCode锛堝綋鍓嶅崟涓€鏉ユ簮 + 鎵嬪姩鏀癸級銆?- 4.70 鐨勬壂鐮佺櫥褰曚慨澶嶉殢 0.0.1 涓€骞剁敓鏁堬紝寰呯敤鎴峰娴嬨€?## 鐘舵€佹澘 2026-12-09 03:52 +08

### 宸插畬鎴愶紙4.64 鈫?4.69锛?- 4.64锛氳处鍙烽〉 Cookie 甯姪鏀硅嚜缁樺脊绐楋紙QMessageBox 浼氳鏃犺竟妗嗕富绐楀帇浣忥級銆乣#soft` 鍘昏竟妗嗐€乁ID 鍗犱綅绮剧畝銆?- 4.65锛欳ookie 甯姪瀵屾枃鏈噸鏋勶紙瑕佹眰/姝ラ鍒嗗尯銆佸叧閿瘝楂樹寒銆佸鍒剁ず渚嬨€佺粯鍒?X銆佺幓鐠冨３锛夈€?- 4.66锛氫富鐣岄潰姣斾緥閲嶆帓锛堥鎺?236銆丵R 128銆乫ooter 绉诲嚭鏃ュ織鍗°€佹竻鎺夋爲鑴傚崱绾㈡潬娈嬫牴锛夈€?- 4.67锛氬疄鏃舵暟鎹崱鍨傜洿灞呬腑锛沠ooter 缁跨偣 8脳8 闅忕姸鎬佸彉鑹层€佹暣琛屽瀭鐩村眳涓€?- 4.68锛氬簳閮ㄧ暀鐧?10鈫?0px锛涘疄鏈烘姄鍥鹃摼璺紙DPI-aware `PrintWindow`锛夊缓绔嬨€?- 4.69锛氳缃〉閲嶆瀯鈥斺€斾笁缁勫崱鐗囷紙鎵爜鍐呰仈 / 鏁版嵁涓庣綉缁?/ 鎬ц兘涓庡嵄闄╋級銆乬host 鎮仠闈掕竟銆侀噸鍚敼绾挎钃濄€侀€€鍑烘敼鍏ㄥ鏆楃孩缁嗚竟銆佺儹閿鍑归櫡銆佽鏄庡瓧 9.5px锛涘唴瀹瑰帇鍒版棤闇€婊氬姩鏉★紙QSS 浠嶇暀 4px 娓愬彉鍏滃簳锛夈€?- 涓荤晫闈晶鏍忓幓鎺夈€屾壂鐮侀厤瀵广€嶇嫭绔嬮〉锛堟壂鐮?鍒锋柊宸插苟鍏ヨ澶囧崱锛夈€?- 鍙戝竷锛歷4.63鈥搗4.69 鍧囧凡 GitHub Release锛坋xe+APK锛夛紱鏈湴 `D:\MiYouJi` 宸?4.69锛坰ha256 `4FD72DEA鈥7D5` / 121,149,952 B锛夈€?
### 寰呭姙
- 楠屾敹锛氣憼 4.69 璁剧疆椤靛疄鏈猴紱鈶?閲嶅惎楠岃瘉鑷惎闈欓粯锛涒憿 4.69 鍗歌浇鍣ㄥ楠岋紱鈶?鎵爜鐧诲綍绫虫父绀剧鍒扮銆?- PC锛氱姸鎬佸埛鏂?浣庣數閲?P1锛涙墭鐩樿彍鍗曡ˉ榻愶紙妫€鏌ユ洿鏂?鎵撳紑鏃ュ織鐩綍锛夛紱鏇存柊妫€鏌ユ敼 GitHub Releases API锛涢鍙戦〉闈㈡埅鍥?鏂囨锛涘畨瑁呭寘璇姤璇存槑銆?- Android锛氫簨浠跺巻鍙?鏈瑙掓爣锛堝凡杞氦 session-7f120b96锛夛紱鏂嚎鎻愮ず闊筹紱鎵爜鍏ュ彛浼樺寲銆?- 宸ョ▼锛欳HANGELOG銆丩ICENSE銆丷EADME 鏋舵瀯鍥俱€?## 鐘舵€佹澘 2026-12-08 20:45 +08

### 宸插畬鎴愶紙4.35 / 4.36锛?- 绉婚櫎 `MIYOUJI_TEST_QUIT_MS` / `MIYOUJI_TEST_TRAY_QUIT` 涓や釜娴嬭瘯閽╁瓙銆?- BetterGI 鏈繍琛屾樉寮忔彁绀猴細璁惧鍗?`BGI 鏈繍琛宍 + 瀹炴椂鏁版嵁鍗°€屾帰绱?鈥?路 BetterGI 鏈繍琛屻€嶏紝骞跺甫鎮诞璇存槑锛堝厛鍚姩 BetterGI 骞跺紑 Webhook锛夈€?- 鍗歌浇鍣ㄥ姞涓枃纭瀵硅瘽妗嗭紙WScript.Shell Popup锛夛紱鏂囨淇涓恒€宑onfig.json 涓庢棩蹇楅殢鐩綍涓€骞跺垹闄わ紝闇€瑕佷繚鍏堝浠姐€嶃€?- README 琛ャ€婂紑鏈鸿嚜鍚笌闈欓粯銆嬨€婂嵏杞戒細娓呮帀浠€涔堛€嬩袱鑺傦紱SESSION_STATE 鏀跺彛銆?- 4.36 sha256 `39634035ABF13C4297EDBA408ECFE821BC9D7DA15CF66401F11129D34F8D3783`锛涘綊妗?4.33/4.34/4.35/4.36銆?
### 闃诲 / 鐜扮姸
- 鐢ㄦ埛璺戣繃鍗歌浇楠屾敹锛宍D:\MiYouJi` 宸茶鍗歌浇鍣ㄦ暣浣撳垹闄わ紱褰撳墠璇ョ洰褰曞彧鏈?`MiyoujiHub.Install.4.36.exe`锛岄渶鍐嶅畨瑁呬竴娆°€?- 鍗歌浇楠岃瘉缁撹锛堢敤鎴风‘璁わ級锛氱洰褰?蹇嵎鏂瑰紡/鍗歌浇琛ㄩ」/Run 鑷惎鍊?GPU 鍋忓ソ鍧囨竻鐞嗗共鍑€锛涙鍓嶃€屾病鏈夊嵏杞藉紩瀵肩▼搴忋€嶅凡鐢?4.36 纭妗嗚ˉ涓娿€?
### 宸茶浆浜?- 鎵嬫満绔?1.11 鑷鏀跺熬 + 銆屾湭璇讳簨浠惰鏍?/ 浜嬩欢鍘嗗彶椤点€嶇敱 session-7f120b96 璐熻矗銆?
### 寰呭姙
- 鐢ㄦ埛閲嶈 4.36 鈫?閲嶅惎楠岃瘉鑷惎锛堢櫥褰曚粎鎵樼洏锛? 鍗歌浇椤瑰啀楠屼竴娆★紙鍚‘璁ゆ锛夈€?## 鐘舵€佹澘 2026-12-08 20:35 +08

### 宸插畬鎴愶紙4.33 / 4.34锛?- **寮€鏈鸿嚜鍚牴鍥?*锛歚--autostart` 浠庢湭娉ㄥ唽杩?argparse锛屾敞鍐岃〃鍚姩鍛戒护 `"鈥MiyoujiHub.exe" --autostart` 姣忔閮借 argparse 浠?exit 2 鐩存帴閫€鍑?鈫?鑷惎銆屾案杩滅湅涓嶅埌銆嶃€?.33 琛ヤ笂璇ュ弬鏁般€?- 4.34 鍙堜慨锛?.33 閲屻€岃嚜鍚紑鍚氨寮哄埗 silent_start=True銆嶇殑鑱斿姩浼氳鐢ㄦ埛鍏虫帀闈欓粯涔熻鎮勬倓鎵撳紑锛涚幇鏀逛负**浜掍笉寮哄埗**锛宍silent_start` 榛樿 `True`锛岃嚜鍚?闈欓粯鍏虫椂鍙涓€鏉?warn銆?- 瀹炴祴鐭╅樀锛堝喕缁撳寘锛夛細silent=true+`--autostart` 鈫?杩涚▼瀛樻椿銆佸彲瑙佺獥鍙?0銆乣--quit` 姝ｅ父锛泂ilent=false+`--autostart` 鈫?绐楀彛 1锛涙棤鍙?鈫?绐楀彛 1銆?- 瀹夎鎬佸娴嬶細`D:\MiYouJi\MiyoujiHub.exe --autostart` 鈫?瀛樻椿銆佸彲瑙佺獥鍙?0 鈫?`--quit` 閫€鍑恒€傛敞鍐岃〃 `HKCU\鈥Run\MiyoujiHub` = `"D:\MiYouJi\MiyoujiHub.exe" --autostart`銆?- **鍗歌浇鍣?*锛氳ˉ鍒?`HKCU\鈥Run` 鑷惎鍊间笌 `HKCU\鈥DirectX\UserGpuPreferences` 鏍告樉鍋忓ソ锛沗uninstall.ps1` 鏀圭敤 UTF-8 with BOM锛圥owerShell 5.1 鎶婃棤 BOM UTF-8 褰?ANSI锛屼腑鏂囨敞閲婁細瀵艰嚧鏁磋剼鏈В鏋愬け璐モ€斺€斿師鍗歌浇鍣ㄥ悓鏍蜂腑鎷涳級銆傛矙绠卞疄娴嬶細绋嬪簭鐩綍銆佹闈?寮€濮嬭彍鍗曞揩鎹锋柟寮忋€佸嵏杞芥敞鍐岃〃椤广€佽嚜鍚€笺€丟PU 鍋忓ソ鍏ㄩ儴娓呮帀銆?- 宸叉妸 4.34 payload 鍚屾鍒?`D:\MiYouJi`锛堜繚鐣?config.json锛夛紝骞堕噸寤?`uninstall.ps1` + 鏇存柊鍗歌浇娉ㄥ唽琛ㄧ増鏈€?- 褰掓。锛?.31 / 4.32 / 4.33 / 4.34锛?.34 sha256 `23CA1C69FBAC16EA0468ED7843608B1C5B00B8A20EE970C3832A75D997047FAB`銆?
### 寰呭姙
- 鐢ㄦ埛**閲嶅惎涓€娆?*纭锛氱櫥褰曞悗鎵樼洏鐩存帴鍑虹幇銆佹棤涓荤獥锛涙墭鐩?鐑敭鑳藉敜鍑恒€?- 鍗歌浇椤归獙鏀讹紙鎺у埗闈㈡澘銆屽簲鐢ㄣ€嶉噷鍗歌浇搴旀竻骞插噣锛夈€?- 鎵樼鍦板潃鎸夌敤鎴疯姹傚彇娑堬紝涓嶅啀鍋?`update_url`銆?## 鐘舵€佹澘 2026-12-08 20:05 +08

### 宸插畬鎴愶紙4.31锛?- 涓荤晫闈㈠惎鍔ㄥ眳涓細鎸夋暣灞忎腑蹇冨畾浣嶅苟閽冲埗鍒板伐浣滃尯锛屽疄娴嬬獥鍙ｄ腑蹇冧笌灞忓箷涓績鍋忓樊 (鈭?,鈭?)px銆?- 淇濆瓨鐨勭獥鍙ｄ綅缃細鍏堝仛銆屾槸鍚﹁繕鍦ㄦ煇鍧楀睆骞曚笂銆嶆牎楠岋紝涓嶅湪鍒欏洖钀藉埌灞呬腑锛堝鎺ュ睆鎷旀帀鍚庝笉浼氳窇鍒扮湅涓嶈鐨勫湴鏂癸級銆?- 4.31 sha256 `77111FAE2D5D198C5594BF33A010ED9C726A015B05914F10A98D2210685AC82D`锛涘綊妗?4.31/4.30/4.29/4.28锛沗D:\MiYouJi\MiyoujiHub.Install.4.31.exe` 灏变綅銆?
### 寰呭姙
- 鐢ㄦ埛瀹夎 4.31 楠屾敹锛氱獥鍙ｅ眳涓€佹墭鐩橀€€鍑恒€佹墭鐩樺浘鏍囥€?- P0锛氬紑鏈鸿嚜鍚?闈欓粯鍥炲綊銆乣update_url` 鎵樼銆佸嵏杞介」楠屾敹銆?## 鐘舵€佹澘 2026-12-08 17:55 +08

### 宸插畬鎴愶紙4.30锛?- 鎵樼洏閫€鍑轰笉鍐嶇粡 `hub.notify("quit")` 涓浆锛岃彍鍗曠洿鎺ヨ皟鐢?`request_quit`锛沗request_quit` 绗竴琛屽氨鎸?`threading.Timer(4s, os._exit)`锛屼笉渚濊禆 Qt 浜嬩欢寰幆涔熻兘缁撴潫杩涚▼銆?- 璁剧疆椤垫柊澧炪€岄€€鍑虹▼搴忋€嶆寜閽紙鍚屼竴鏉?`request_quit`锛夛紝鎵樼洏寮傚父鏃剁殑鍏滃簳鍑哄彛銆?- IPC 鏀逛负甯?`ok` 搴旂瓟锛氬惎鍔ㄦ椂鑻ュ彂鐜般€岀閬撳湪銆佷絾涓嶅洖搴斻€嶇殑鏃х増鍍靛案杩涚▼锛岀洿鎺ユ竻鎺夊啀鍚姩銆?- 鍐荤粨鍖呭疄娴嬶細妯℃嫙鐐瑰嚮鎵樼洏銆岄€€鍑恒€?3.9s 鍐呴€€鍑猴紙鍚喎鍚姩锛夛紱`--quit` 0.92s 杩斿洖銆佸疄渚?1s 鍐呴€€鍑恒€?- 4.30 sha256 `2888A047CC7A9886F07563193A11C30941B311F9D164B39A0E779A73083A7161`锛涘綊妗?4.30/4.29/4.28/4.27锛沗D:\MiYouJi\MiyoujiHub.Install.4.30.exe` 灏变綅銆?
### 寰呭姙
- 鐢ㄦ埛瀹夎 4.30 鍚庣偣涓€娆℃墭鐩橀€€鍑洪獙鏀讹紱鑻ユ墭鐩樺浘鏍囦粛涓嶅嚭鐜帮紝鐢ㄣ€岃缃?鈫?閫€鍑虹▼搴忋€嶃€?- P0锛氬紑鏈鸿嚜鍚?闈欓粯鍥炲綊銆乣update_url` 鎵樼銆佸嵏杞介」楠屾敹銆?## 鐘舵€佹澘 2026-12-08 17:35 +08

### 宸插畬鎴愶紙4.24 / 4.25锛?- **閫€鍑洪摼璺慨濂?*锛氭墭鐩橀€€鍑烘敼涓?GUI 绾跨▼ `request_quit()`锛堝仠鐑敭鈫掑仠鎵樼洏鈫掑叧绐楀彛鈫抈os._exit` 5s 鍏滃簳锛夛紱鏂板 `--quit` 璧?QLocalSocket 閫氱煡宸茶繍琛屽疄渚嬮€€鍑恒€?- **鍗曞疄渚嬫帰娴嬫彁鍓?*鍒版湇鍔″惎鍔ㄤ箣鍓嶏紙main.py 鏃╂湡 `_probe_early`锛夛細閲嶅鍚姩 0.4s 鍞ゅ嚭绐楀彛骞堕€€鍑猴紱`--quit` 0.4s 瀹屾垚锛涗笉鍐嶅嚭鐜般€岀鍙ｅ崰鐢ㄥ璇濇鎶婄浜屼釜杩涚▼鍗℃銆嶃€?- 鍐荤粨鍖呭疄娴嬶紙4.25锛夛細`--quit` rc=0 鐢ㄦ椂 0.58s锛屽疄渚?1.08s 鍐呴€€鍑猴紱鎵樼洏鍚屽嚱鏁拌矾寰勶紙`MIYOUJI_TEST_QUIT_MS`锛?s 瑙﹀彂銆?.5s 鍐呴€€鍑?rc=0銆?- 鐗堟湰锛?.25 sha256 `E487EAAF64DE7FA6214908D41115B33C3BCA088AA566AF5EBB9648B9582379F1`锛涘綊妗?4.25/4.24/4.23/4.22锛沗D:\MiYouJi\MiyoujiHub.Install.4.25.exe` 宸插氨浣嶃€?
### 寰呭姙
- 鐪熸満鐐逛竴娆℃墭鐩樸€岄€€鍑恒€嶇‘璁わ紙鑷姩璺緞宸茶繃锛夈€?- 鐢ㄦ埛 P0锛氬紑鏈鸿嚜鍚?闈欓粯鍥炲綊楠屾敹銆乣update_url` 鎵樼銆佸嵏杞介」楠屾敹銆?## 鐘舵€佹澘 2026-12-08 15:45 +08

### 宸插畬鎴愶紙4.14 / 4.15锛?- WebSocket 搴旂敤灞傚姞瀵?**AES-256-GCM**锛歚app/crypto.py` 娲剧敓瀵嗛挜锛圫HA-256("miyouji-hub:"+token)锛夛紝甯у墠缂€ `ENC1:`锛汸C 绔繛鎺ヤ唬鐞?`_EncConn` 鏀跺彂鍧囧姞瀵嗭紝`ws_encrypt` 榛樿寮€锛涙墜鏈?1.09 鐢?`HubCrypto.kt` 鍚屾瀹炵幇銆?- 绔埌绔獙璇侊紙4.15 鍐荤粨鍖?+ 鎵嬫満 1.09锛夛細hello/浜嬩欢/鐘舵€佸叏閮ㄨ蛋瀵嗘枃锛沗/health` 鏄剧ず `clients:1`銆乣phone.battery=100`锛涙墜鏈虹晫闈㈡敹鍒般€孊ETTERGI / bettergi銆嶄簨浠躲€?- IP 鐧藉悕鍗曟寜鐢ㄦ埛瑕佹眰**榛樿鐣欑┖**锛坄lan_allow: []`锛夛紝闇€瑕佹椂鍦?config.json 濉綉娈靛墠缂€鍗冲彲銆?- 鏂板 `logs/fault.log`锛坒aulthandler锛宎ll_threads锛夌敤浜庡喕缁撳寘鏃犳帶鍒跺彴鏃剁殑宕╂簝/鎸傝捣瀹氫綅銆?- 4.15锛歴ha256 `81C2119B3CE6F5B1E82A68B04A02DE16F0E2627468E97A2CD4AC61EBC0487FB3`锛屽綊妗?4.15/4.14/4.13/4.12銆?- 鎺掓煡鍙戠幇锛歚D:\MiYouJi\MiyoujiHub.exe` 涓€鐩存槸 **4.10**锛堟祦姘寸嚎鍙妸瀹夎鍖呭鍒跺埌 D 鐩橈紝瀹為檯绋嬪簭闈犲畨瑁呭櫒鍐欏叆锛夛紝杩欒В閲婁簡銆屽紑鏈鸿嚜鍚湅涓嶅埌銆嶄笌銆屾柊鐗堣涓哄涓嶄笂銆嶃€?
### 寰呭姙
- 鐢ㄦ埛杩愯 `D:\MiYouJi\MiyoujiHub.Install.4.15.exe` 瀹屾垚姝ｅ紡瀹夎锛堣鐩?4.10 绋嬪簭 + 鍐欏嵏杞介」锛夛紱濡傚凡琚垜鎵嬪姩鍚屾鍒?4.15锛岃涓€娆′粛寤鸿锛岀‘淇濆嵏杞戒俊鎭纭€?- 閲嶅惎楠岃瘉鑷惎锛氭墭鐩樺簲鐩存帴鍑虹幇銆佷笉寮圭獥锛涙棩蹇楀簲鍚€岋紙寮€鏈鸿嚜鍚級銆嶃€?
### 闃诲 / 椋庨櫓
- UDP 骞挎挱浠嶄互鏄庢枃鎼哄甫 token锛堥厤瀵瑰繀闇€锛夛紱濡傞渶鏇村己锛屽彲鏀逛负銆屽箍鎾彧缁?IP:绔彛锛屼护鐗屾墜鍔ㄨ緭鍏ャ€嶃€?## 鐘舵€佹澘 2026-12-08 14:20 +08

### 宸插畬鎴愶紙瀹夊叏鍔犲浐 4.12 / 4.13锛?- Token 涓?Cookie 涓€寰?DPAPI 鍔犲瘑钀界洏锛坄token_enc` / `miyoushe_cookie_enc` / `miyoushe_raw_cookie_enc`锛夛紝鏃ф槑鏂囬厤缃嚜鍔ㄨ縼绉伙紱鏄庢枃鍙瓨鍦ㄤ簬鍐呭瓨銆?- WebSocket锛歍oken 鏍￠獙 + 鍙€?IP 鍓嶇紑鐧藉悕鍗曪紙`lan_allow`锛? 杩炵画澶辫触灏佺锛堥粯璁?5 娆?/ 灏?600s锛夛紱宸查獙璇佸皝绂佺敓鏁堬紙绗?4 娆¤ `banned` 鍏抽棴锛夈€?- `/phone/unlock`锛氶櫎浠呮湰鏈烘潵婧愬锛屽繀椤绘惡甯?`X-Hub-Token`锛涙棤/閿?Token 杩斿洖 401锛堝凡鐢?Flask test client 楠岃瘉锛夈€?- 寮€鏈鸿嚜鍚細娉ㄥ唽鍊煎甫 `--autostart`锛屽惎鍔ㄦ椂寮哄埗闈欓粯锛堜笉寮逛富绐楋級锛涜缃〉鑻ユ娴嬪埌銆岃嚜鍚凡寮€銆侀潤榛樻湭寮€銆嶄細鑷姩琛ラ綈銆?- 鐘舵€佽疆璇㈣嚜閫傚簲锛氬墠鍙板叏灞忥紙娓告垙/瑙嗛锛夋椂鎶?20s 闄嶅埌 60s锛岄伩鍏嶆墜鏈洪绻佸敜閱掋€?- 绫虫父绀炬媺鍙栭棿闅斿彲璋冿紙璁剧疆椤?5鈥?0 鍒嗛挓锛夛紝涓旂數鑴戠┖闂?15 鍒嗛挓鍚庤嚜鍔ㄦ殏鍋溿€?- 鏂板鎸佷箙鏃ュ織锛歚%LOCALAPPDATA%\MiYoujiHub\logs\hub-YYYYMMDD.log`锛?MB/澶╀笂闄愶級锛屽紑鏈鸿嚜鍚彲鎹鎺掓煡銆?- 4.13锛歴ha256 `86060A59A53CD0CE0A435F8A4501FBE5ED4C53A7AF0440111200623BCC1AE420`锛屽綊妗?4.13/4.12/4.11/4.10銆?
### 寰呭姙
- 鐢ㄦ埛楠岃瘉锛?.13 鐨勯潤榛樿嚜鍚紙閲嶅惎涓€娆＄湅鎵樼洏鏄惁瀛樺湪銆乣hub-*.log` 鏄惁璁板綍 `--autostart`锛夈€?- 鎵嬫満 1.08锛坰tatus_query 搴旂瓟 + 鏂嚎鎻愮ず闊筹級鏈墦鍖呫€?- 绫虫父绀炬暣涓?Cookie 鍐峰嵈澶嶆祴銆?
### 闃诲 / 椋庨櫓
- `lan_allow` 鏈榛樿鍊硷紙閬垮厤璇激鍔ㄦ€?IP锛夛紱濡傞渶寮虹害鏉熼渶鐢ㄦ埛濉啓缃戞鍓嶇紑銆?- WS 娑堟伅鏈仛搴旂敤灞?AES锛堝綋鍓嶄緷璧?Token + 鍐呯綉+鐧藉悕鍗曪級锛涘闇€鍙悗缁姞銆?## 鐘舵€佹澘 2026-12-08 03:15 +08

### 宸插畬鎴?- PC 涓灑 4.10锛氫竴閿嚭鍖?`build_installer.ps1`锛堢増鏈悓姝モ啋搴旂敤鈫抪ayload鈫掑畨瑁呭櫒GUI鈫抪ayload鈫抍sc鈫掗儴缃测啋褰掓。鈫掓竻鐞嗭級锛屽綊妗ｈ嚜鍔ㄥ彧鐣?4 鐗堝苟鐢熸垚 MANIFEST銆?- 4.10 瀹夎鍖咃細`D:\MiYouJi\MiyoujiHub.Install.4.10.exe`锛宻ha256 `88E23F2E鈥?73075E593`锛?21,065,472 B锛涘綊妗?`F:\SeeleAgest\apk-snapshots\pc-hub`銆?- README 閲嶅啓锛堣繍琛?閰嶇疆/鍗忚/鏋勫缓/鎺掗殰/褰掓。锛夛紱PC_PIVOT_PLAN 澧炶ˉ 4.10 鐘舵€佹銆?- 4.09 璧凤細鍚姩涓嶅啀寮?UAC锛堥槻鐏鏀逛负璁剧疆椤垫墜鍔ㄦ斁琛岋級锛涘崱椤跨湅闂ㄧ嫍鍐?`logs/hang-*.log`锛涜澶囩姸鎬佽嚜鍔ㄥ埛鏂帮紙20s status_query锛屾墜鏈?1.08 鐢熸晥锛夈€?
### 杩涜涓?- 鏂囨。鏀跺熬锛歊EADME/PC_PIVOT_PLAN/SESSION_STATE 涓?4.10 瀵归綈锛堟湰杞畬鎴愶級銆?
### 寰呭姙
- 鎵嬫満 1.08锛歚status_query` 搴旂瓟 + 鏂嚎閲嶈繛鎻愮ず闊筹紙浠ｇ爜宸叉敼锛屽緟鏋勫缓瀹夎锛夈€?- 绫虫父绀撅細鏁翠覆 Cookie 澶嶆祴锛涜嫢浠?1008 鈫?璇勪及 WebView2 鎵爜鐧诲綍鏂规銆?- M4 鎬ц兘鑷椤碉紙CPU/鍐呭瓨/绾跨▼銆乄S 寤惰繜鍧囧€笺€?4h 鎶ュ憡锛夈€?
### 闃诲
- 绫虫父绀炬帴鍙ｈ繑鍥?1008/5003锛岄渶鐢ㄦ埛鍐峰嵈鍚庣敤鏁翠覆 Cookie 閲嶈瘯骞跺洖浼?retcode銆?
### 涓嬩竴姝?- 绛夌敤鎴风‘璁ゆ墜鏈?1.08 鎵撳寘锛屾垨鍏堝仛 M4 鑷椤点€?## 鐘舵€佹澘 2026-12-08 02:52 +08

### 宸插畬鎴?- App **1.07 / UI 2.88**锛坄seele-agest-1.07-ui2.88-d6b0bef7.apk`锛屽凡瑁?Nova 3e锛夈€?- 鎵爜锛氭寜 session-8eec34fd 鏂规瑙ｅ喅锛?.04+ 鍐呯疆 ZXing锛坺xing-android-embedded 4.3.0锛夛紝绔栧睆瑕嗙洊鐢熸晥锛岀敤鎴风‘璁ゅ彲鎵紱姗欒壊灏忕偣闂宸茶В鍐炽€?- HUD锛氬ぉ姘?鐢甸噺/缃戦€?鏍戣剛鍚屼竴琛岋紝8sp銆佸悓鍩虹嚎銆佹棤搴曟澘锛涢棿璺?3dp锛堢敤鎴风‘璁も€滄病闂鈥濓級銆?- 鏍戣剛鑺墖鏄剧ず `鏍戣剛 --/200 路 濮旀墭 -`锛屾暟鎹潵鑷腑鏋?status锛坮esin/max_resin/tasks/expedition锛夈€?- 浣庣數閲忔殏缂擄細鎵嬫満 `low_power` 涓婃姤锛孭C 绔闈?high 浜嬩欢 `deferred/queued`锛涚敤鎴风‘璁も€滄病闂鈥濄€?- 鍚岀被浜嬩欢 10 鍒嗛挓鍘婚噸锛氱敤鎴风‘璁も€滄病闂鈥濄€?- 澶氫腑鏋細璁颁綇鏈€杩?3 涓紝鍒楄〃鐐规寜鍒囨崲锛涙瘡琛屻€屾敼鍚嶃€嶅叆鍙ｅ凡楠岃瘉锛堝搴?鍏徃/娴嬭瘯鏈哄娉ㄥ彲鏀癸紝寮圭獥宸茬編鍖栦负涓婚闈㈡澘锛夈€?- 閫氱煡鐐瑰嚮鐩磋揪浜嬩欢鍗★細宸查獙璇佸彲璺冲埌瀵瑰簲浜嬩欢锛坒ocusEvent + 楂樹寒锛夈€?- 鐗堟湰鍏煎妯箙锛氬凡楠岃瘉銆傜湡瀹炰腑鏋?4.10锛圖:\MiYouJi GUI锛寃ebhook 18088锛寃s 62729锛夎繛鎺ユ椂鏃犲憡璀︼紱寮哄埗浣庣増鏈樉绀恒€屼腑鏋㈢増鏈?vX 杩囦綆锛岃鍗囩骇 PC 绔紙鈮锛夈€嶃€?- 娓呯悊锛氭潃鎺夋棭鍓?python 鏃т腑鏋紙PID 29812锛?.11锛屽崰鐢?8088/58933锛夛紝鐜颁粎淇濈暀 GUI 4.10 鍗曞疄渚嬨€?- F 鐩樺綊妗ｆ竻鐞嗭細鎸夈€屾瘡鐗堟湰鐣?2 涓?+ 鏈€鏂?5 涓€嶈鍒欏垹 52 涓?APK锛岄噴鏀?10.53GB锛汸C 瀹夎鍖呬繚鐣欐渶鏂?4 涓€?- 鏂嚎鍥炴斁锛氶琛屾ā寮忔柇绾库啋涓灑 queued 1鈫掓仮澶嶅悗銆岃ˉ鍙戠绾挎秷鎭?1 鏉°€嶏紝鍗＄墖甯︺€岋紙绂荤嚎琛ュ彂锛夈€嶃€?- 闈欓煶鏃舵 23:00鈥?8:00锛氬璇濇杈撳叆妗?88dp銆佷笅鍒掔嚎缂╃煭锛涜缃鐐瑰嚮鍏堝叧璁剧疆灞傚啀寮圭獥銆?- 璇煶锛氬璁″叏閮ㄧ‖缂栫爜鍙拌瘝锛涚己 1 鏉°€屾垜鍥炴潵浜嗐€傘€嶏紝宸茬敤 GPT-SoVITS 琛?3 闊宠壊锛堝笇鍎?榛戝笇/鐖辫帀锛夛紝cache v15銆乵anifest v7銆?- PC 涓灑锛氬崟瀹炰緥 `--headless --webhook-port 8088 --ws-port 58933 --udp-port 18000`锛堟棫瀹炰緥宸叉竻鐞嗭級锛汸C 鐗堟湰 4.06銆?- 1.07 宸插惈锛氭壂鐮佸唴缃粍浠躲€佸涓灑銆佽瘖鏂〉锛堝欢杩?蹇冭烦/閲嶈繛/20 鏉℃棩蹇?澶嶅埗/閲嶆柊鍙戠幇锛夈€佺増鏈吋瀹瑰瓧娈碉紙hello.version/min_version锛夈€侀€氱煡 focusEvent銆?
### 杩涜涓?- 鏃?
### 寰呭姙
3. 鐗堟湰鍏煎妯箙锛歅C 宸叉槸 4.06锛岄噸鍚埌甯?`version/min_version` 鐨勪腑鏋㈠悗锛岀‘璁ゆ墜鏈轰綆鐗堟湰鎻愮ず閫昏緫锛堝綋鍓嶄唬鐮?`h.minVersion` 姣旇緝锛夈€?4. 24h 闀挎祴锛氭ˉ鍦ㄧ嚎鐜囥€佹柇绾块噸杩炪€佽闊宠繛缁璇濄€?5. 鍙€夛細HUD 闂磋窛鍐嶉檷鍒?2dp锛涙壂鐮佸彇鏅腑蹇冪偣鑻ヤ粛鎯冲幓鎺夛紝瑕嗙洊 `zxing_capture.xml`銆?
### 闃诲
- 鏃狅紙鍘熼煶閲忛敭瑙ｉ攣闃诲宸茬敱闀挎寜灞忓箷/PIN/PC 涓夌鏂瑰紡鏇夸唬锛夈€?
### 涓嬩竴姝?- 绛変綘楠屾敹銆屾敼鍚嶃€嶅叆鍙ｄ笌閫氱煡鐐瑰嚮鐩磋揪锛涢€氳繃鍚庢墦 1.08 骞跺仛 24h 闀挎祴銆?
## 浠撳簱涓婄嚎 2026-12-08
- GitHub: https://github.com/SeeleVollerei963/Miyouji-Hub
- 鍒濆鎻愪氦 c822569锛?,691 鏂囦欢 / 391 MB锛堝凡蹇界暐 dist/銆乿endor/銆乤ndroid build/銆乿oice 妯″瀷銆乻creenshots/銆佷竴娆℃€ц剼鏈笌浼氳瘽瀵煎嚭锛夈€?- GitHub 寤轰粨鏃惰嚜鍔ㄧ敓鎴愮殑 LICENSE锛圡IT锛夊凡骞跺叆鍚屼竴鍘嗗彶銆?
## 4.37 鍗歌浇浣撻獙锛?026-12-08锛?- 鏂板 `app/uninstall_ui.py`锛歚MiyoujiHub.exe --uninstall-ui` 鎵撳紑鑷粯鍗歌浇妗嗭紙淇濈暀閰嶇疆 / 褰诲簳鍒犻櫎锛夈€?- `uninstall.ps1` 閲嶅啓锛歚-Mode keep|purge`锛涘惊鐜潃杩涚▼銆佸垹 Run/GPU/蹇嵎鏂瑰紡/鍗歌浇椤广€佸皾璇曞垹闃茬伀澧欒鍒欍€乲eep 鍙繚鐣?`config.json`/`miyoushe_cookie.enc`/`logs`锛宲urge 寤惰繜鍒犳暣鐩綍銆?- 娌欑楠岃瘉锛歬eep 鍚庝粎鍓?config/cookie/logs锛沺urge 鍚庣洰褰曟秷澶憋紙`.tools/untest`锛夈€?- 瀹夎鍣?`UninstallString` = `"<exe>" --uninstall-ui`锛宍QuietUninstallString` = `powershell -File uninstall.ps1 -Mode purge`銆?- 4.37 sha256 `9BF376255B43F0F244715EEC600A5B7B980A177D10DB7EC1CACEEFCA8405453D`锛?21,083,392 B锛涘綊妗?4.34鈥?.37锛沗D:\MiYouJi\MiyoujiHub.Install.4.37.exe`銆?- 淇锛歚build.ps1`/`build_installer.ps1` 鍥犳棤 BOM + LF 瀵艰嚧 PowerShell 5.1 瑙ｆ瀽澶辫触锛屾敼涓?UTF-8 BOM + CRLF銆?- 4.38锛氬嵏杞界晫闈㈡枃妗堢粺涓€涓恒€岀背娓稿К銆嶏紙鐢ㄦ埛瑕佹眰锛屽幓銆屽笇鍎裤€嶏級锛泂ha256 `242F554E0276BFCC6DB4D8E20745DA4A8678D170CD72E58064F168BC22394A45`锛?21,082,880 B锛屽綊妗?4.35鈥?.38銆?- 4.39锛氫慨澶嶅嵏杞藉紩瀵间笉鍑虹幇鈥斺€擿main(argv=None)` 绛惧悕浣?4.37/4.38 鐨?`--uninstall-ui` 閽╁瓙浠庢湭缂栧叆锛?.37 缂栬緫鑴氭湰鐨勭┖鏇挎崲鍋囨垚鍔燂級锛沗main` 寮€澶磋ˉ閽╁瓙锛宒ist 鍐荤粨鍖?`--uninstall-ui` 鎺㈤拡閫氳繃锛坮c=0銆乵arker 鍐欏嚭锛夈€傚畨瑁呭櫒鏂板锛氬畨瑁呭墠 `taskkill` 鏃ц繘绋嬨€佽В鍘嬪悗鏍￠獙涓荤▼搴?SHA-256锛屼笉绗﹀嵆鎶ャ€屼富绋嬪簭鏈兘鏇存柊锛堝彲鑳戒粛琚崰鐢級銆嶃€俿ha256 `6515DD2AEF5A7A08852503B3CEC5AECC146AD57578A3A11E8B72C241E3B73B4C`锛?21,089,536 B锛屽綊妗?4.36鈥?.39銆?- 4.40锛氫慨澶嶅畨瑁呭櫒涓荤▼搴忔牎楠岃鎶ワ紙4.39 鎶?payload 瀛楄妭涓庢枃浠跺瓧鑺傛贩鍏ュ悓涓€ SHA-256锛屽繀鐒朵笉绛夛級锛涙敼涓哄垎寮€鍝堝笇 + 閲嶈瘯 6 娆°€?.39 瀹為檯宸叉纭畨瑁咃紙`D:\MiYouJi\MiyoujiHub.exe` 涓庢瀯寤轰骇鐗╁搱甯屼竴鑷达紝`--uninstall-ui` 鎺㈤拡 rc=0锛夈€俿ha256 `4918A43AEED70BCDDBB120C7BB42CB113ADFE273437B3AC699D390D81F309EE2`锛?21,090,560 B锛屽綊妗?4.37鈥?.40銆?- 4.41锛氬畨瑁?鍗歌浇涓嶅啀寮瑰懡浠よ鈥斺€擿taskkill` 涓?`powershell` 瀛愯繘绋嬬粺涓€ `CREATE_NO_WINDOW`锛屽嵏杞借剼鏈拷鍔?`-WindowStyle Hidden`锛孊ootstrapper 瀛愯繘绋?`UseShellExecute=false`銆乣CreateNoWindow=true`銆俿ha256 `98220B76F14B07140809EE1CC283B4001925ED160167FFC27CE58A3BE29057A7`锛?21,089,536 B锛屽綊妗?4.38鈥?.41銆?- 4.42锛氫慨澶嶅嵏杞界晫闈€屽嵏杞姐€嶆棤鏁堚€斺€旀牴鍥?`DETACHED_PROCESS` 璁?powershell 瀛愯繘绋嬩笉鎵ц锛堝鐓ф祴璇曪細noflag/nowindow 鍐?marker 鎴愬姛锛宒etached/both 澶辫触锛夛紱鏀逛负浠?`CREATE_NO_WINDOW`銆俿ha256 `6E9F0B5BCC1C972BC8522D988807B3B1FCD704BF4298E3CC455852488D7CE479`锛?21,089,536 B銆?- 4.43锛氬嵏杞芥寜 `miyouji*` 娓呯悊闃茬伀澧欒鍒欙紙鍚棫鐗?`miyoujihub` 鍛藉悕锛夛紱鏅€氭潈闄愬垹涓嶆帀鏃惰姹備竴娆?UAC 鎻愭潈鍒犻櫎锛屾嫆缁濅笉鎶ラ敊銆傚交搴曞垹闄ゆā寮忓疄娴嬶細鐩綍/鍗歌浇閿?Run/GPU 鍋忓ソ/妗岄潰蹇嵎鏂瑰紡/闃茬伀澧欒鍒欏叏閮ㄦ竻绌恒€俿ha256 `707414E9183473CE9AD5568B03E61D536E09DDE8AF5D753EB3E60FDA6C5012EE`銆?- 4.45锛氬嵏杞借繘搴﹂〉 [鍙栨秷][鍗歌浇] 缃伆绂佺敤锛涘畬鎴愰〉闅愯棌鍙栨秷銆佺孩鑹插嵏杞芥崲鍗曚竴钃濊壊銆屽畬鎴愩€嶏紝鐐瑰嚮鍗冲叧闂紱娌欑洅鍏ㄦ祦绋嬮獙璇侊紙fake uninstall.ps1 鈫?杩涘害绂佺敤鍒?100% 鈫?done 椤碉紝鐩綍浠呭墿 config.json锛夈€俿ha256 `FD6487B78EE2CF136F4F67C506942A30B143A3A8D110734124630538FB797F07`锛?21,128,448 B銆?- 4.46锛氳处鍙风粦瀹氶〉鏂板銆屾壂鐮佺櫥褰曠背娓哥ぞ銆嶏紙`app/miyoushe_qr.py`锛歅OST /web/createQRLogin + /web/queryQRLoginStatus(token_types=4)锛岀‘璁ゅ悗鑷姩濉?ltoken/cookie_token/ltuid 骞朵繚瀛橀獙璇侊級锛涘疄娴?create 杩斿洖 url/ticket銆乹uery 杩斿洖 `status=Created`銆俿ha256 `12BAEE418C61AF243C7918EF6CCAB5ED8560CC37B0F5D00400AAB1E8E2DF0A5D`锛?21,136,128 B銆?
## 鐘舵€佹澘 2026-12-09 17:04 +08

### 宸插畬鎴?- 1.9.4 鏄熼搧鍙屼富棰橈紙涓夋湀涓?娴佽悿鑳屾櫙銆佺毊鑲ら┍鍔ㄤ富鑹层€佸鑸爮鑹层€佸垹涓婚鍏ュ彛锛夊凡鎻愪氦锛孉PK 寰呰鏈恒€?
### 寰呭姙
- 鏄熼搧锛氱獥鍙?inset 閲嶅仛锛決 鐗?spine/璇煶妯″瀷鎺ュ叆銆?- 鍘熺鏂规鍓╀綑妯″潡锛圓gent 宸ュ叿銆丳ET銆佹洿鏂板叆鍙ｏ級銆?
## 鐘舵€佹澘 2026-12-09 23:00 +08

### 宸插畬鎴?- 绫虫父绀鹃檺娴侊紙1034锛変慨澶嶏細0.4.21锛?72锛? 0.4.22锛?73锛夊凡鏋勫缓骞堕儴缃插埌 `D:\MiYouJi`锛坴ersion.py 宸插悓姝ワ級銆?  - 瀹夎鍖咃細`D:\MiYouJi\_releases\MiyoujiHub.Install.0.4.21.exe`锛圫HA-256 `B60E23379246831A23B67BB8CED3ECA0BA867D816C2FA1CB67C8CD501E8653E0`锛夈€乣MiyoujiHub.Install.0.4.22.exe`锛圫HA-256 `9BC02F33A83EFC953FE6AD3D7742AD5001DEB988AB4DF381185F9E85D86313A1`锛夛紝manifest 鍚屽悕銆?  - 瀹炴祴鏃ュ織锛坄C:\Users\y2463\AppData\Local\MiYouJiHub\logs\hub-20261209.log`锛夛細22:41:24 鍐峰嵈鐐硅嚜鍔ㄩ獙璇侊紱22:46:41 鏃犱汉宸ユ搷浣滆嚜鍔ㄦ帰娴嬪苟 1034 鈫?鍐峰嵈 10 鍒嗛挓銆佽繛缁 2 娆★紱鏄熼搧渚跨鍐峰嵈鏈熲€滄殏鍋滄媺鍙栵紙鍐峰嵈缁撴潫鍚庤嚜鍔ㄦ仮澶嶏級鈥濄€?  - 璐﹀彿椤垫埅鍥撅細`pc-hub/tools/shots/acct_pending_0.4.22.png`锛堚€滃凡鍔犲瘑淇濆瓨 路 闄愭祦鍐峰嵈 08:04锛岀粨鏉熷悗鑷姩楠岃瘉鈥濓級銆乣acct_0.4.22_dpi.png`锛堝喎鍗村€掕鏃讹級銆?  - headless 鍗曟祴 4 椤归€氳繃锛堝喎鍗撮樁姊?/ 鎺㈡祴璇锋眰鏁?2 涓?1.2s 闂撮殧 / tick 浜掓枼 / UI 鐘舵€佹満锛夈€?  - 鏂囨。锛歚docs/RELEASES.md` 宸茶 0.4.21/0.4.22锛沗pc-hub/version.json` latestVersion=0.4.22銆?- PC 绔埅鍥?鐐瑰嚮灏忓伐鍏凤細`pc-hub/tools/shot.ps1`锛圖PI aware + PrintWindow锛屼笉鎶㈢劍鐐癸級銆乣tools/uia_click.ps1`锛圲IA Invoke锛夈€乣tools/set_demo_cooldown.py`銆乣tools/appwin.ps1`锛堟墭鐩樼姸鎬佷笅鎸?pid 鎵?HWND锛夈€乣tools/gh_release.py`锛堢粡 Steam++ 浠ｇ悊 + 璇佷功搴?token 寤?release/浼?asset锛夈€?- 褰掓。锛歚F:\SeeleAgest\apk-snapshots\pc-hub\` 宸插缓锛?.4.21/0.4.22 + MANIFEST + INDEX.md锛孲HA 宸插鏍革紝ACL 鍙锛夈€?- 鍙戠増锛欸itHub Release `v0.4.22` 宸插彂甯冨苟甯?121 MB 瀹夎鍖咃紙sha256 `9bc02f33鈥锛夛紝`origin/main` 宸叉帹鍒?`537af5f`銆?
### 杩涜涓?- 瑙傚療 1034 闃舵鍐峰嵈鑳藉惁鑷剤锛?2:56:43 杩炵画绗?3 娆?1034 鈫?鍐峰嵈 20 鍒嗛挓锛坄miyoushe_cooldown_hits=3`锛夛紝涓嬩竴妗?30 鍒嗛挓灏侀《锛涗笅娆¤嚜鍔ㄦ帰娴嬬害 23:16銆傝处鍙烽〉宸叉仮澶嶁€滅背娓哥ぞ闄愭祦鍐峰嵈涓細19:27 鍚庢仮澶嶁€濆€掕鏃讹紙`pc-hub/tools/shots/acct_0.4.22_after_verify.png`锛夈€?
### 寰呭姙
- 1034 鑻ラ暱鏃堕棿涓嶉€€锛氭妸鎺㈡祴闂撮殧鎷夐暱鍒?30鈥?0 鍒嗛挓鍗曠嫭淇濆簳锛屾垨鎻愮ず鎹㈢綉缁?IP 鍚庨噸瀛?Cookie锛涙槦閾佷究绗烘仮澶嶆潯浠跺鏍搞€?- 鏇存柊閫氶亾锛氫粨搴撴槸 private锛宍version.json`/`releases/latest` 鏃?token 鍧?404锛屽鎴风銆屾鏌ユ洿鏂般€嶅疄闄呬笉鍙敤锛涘緟瀹氾細repo 杞?public 杩樻槸鎶?`version.json` + 瀹夎鍖呮斁鍏叡鎵樼銆?- 璁剧疆椤点€岀珛鍗虫媺鍙栥€嶅喎鍗存湡绂佺敤宸查獙璇侊紙`pc-hub/tools/shots/settings_cooldown_0.4.22.png`锛屾寜閽樉绀恒€屽喎鍗翠腑 05:29銆嶏級锛岃处鍙烽〉 pending 鎻愮ず宸叉湁鎴浘鐣欐。銆?
### 闃诲
- 鏃狅紙1034 瑙ｉ櫎鏃堕棿鍙栧喅浜庣背娓哥ぞ椋庢帶绐楀彛锛岄潪鏈満鍙帶锛夈€?
### 涓嬩竴姝?- 绛変竴娆″喎鍗寸粨鏉熷悗鐨勬垚鍔熸媺鍙栵紝纭璐﹀彿椤垫爲鑴?濮旀墭鏁版嵁鍥炲～銆佹棩蹇楀嚭鐜扳€滅背娓哥ぞ锛氭爲鑴?鈥︹€濄€?


## 鐘舵€佹澘 2026-12-10 23:18 +08

### 宸插畬鎴?- **0.4.33 宸插彂甯冨苟閮ㄧ讲**锛歎DP 鍗曟挱鍏滃簳锛坄last_phone_ip` + 骞挎挱鍚庤拷鍔犲崟鎾級锛?3:17:19 鎵嬫満鑷姩杩炲洖锛屾棤闇€鎵嬪伐鍙戝寘銆?- 褰掓。锛歚F:\SeeleAgest\apk-snapshots\pc-hub\MiyoujiHub.Install.0.4.33.exe`锛圫HA-256 `7AA1E2AE鈥?D3D`锛? `MANIFEST-0.4.33.md`锛岃鍒?10 涓紙绉婚櫎 0.4.23锛夛紝INDEX 鏇存柊骞堕噸鏂板姞 `(WD,AD)` deny銆?- 閰嶇疆淇锛歚min_phone_code` 浠庤璁剧殑 1011 鏀瑰洖 0锛堜笉闄愬埗锛夈€?
### 杩涜涓?- 寰呮墜鏈虹纭锛歚1.12.9` 鍦ㄥ箍鎾伓鍙戜涪澶辨椂鑳藉惁闈犲崟鎾厹搴曠ǔ瀹氬彂鐜帮紙涓灑渚у凡鑷瘉锛夈€?
### 寰呭姙
- 鎵嬫満鐗堟湰闃堝€硷紙璁剧疆椤点€屾渶浣庢墜鏈虹増鏈€嶏級绛夊畨鍗撶绋冲畾鍚庡啀瀹氾紝鐩墠 0锛堜笉闄愬埗锛夈€?- `webhook_host` 浠嶄负 `127.0.0.1`锛欱etterGI/涓夋湀涓冨湪鏈満浼氭帹锛涜嫢鎵嬫満鎴栧眬鍩熺綉璁惧瑕佺洿杩?Webhook 鍐嶆敼銆?
### 闃诲
- 鏃犵‖浠堕樆濉烇紱瀹夊崜绔獙鏀剁敱鍙︿竴浼氳瘽璐熻矗銆?
### 涓嬩竴姝?- 瑙傚療 24h 鍐呮槸鍚﹀啀鏈?`hub discovery timeout`锛涘浠嶅伓鍙戯紝鑰冭檻 UDP 骞挎挱闂撮殧浠?5s 闄嶅埌 3s銆?

## 鐘舵€佹澘 2026-12-10 23:35 +08

### 宸插畬鎴?- **0.4.34锛氫慨濂姐€岄槻鐏鏀捐婕?public銆?*锛坄app/system.py` `profile=private,domain` 鈫?`profile=any` + 缁戝畾绋嬪簭璺緞锛夛紝骞舵墜宸ヨˉ `MiyoujiHub UDP 18000`銆乣MiyoujiHub (all profiles)` 涓ゆ潯 Any 瑙勫垯銆?- 澶嶆祴閫氳繃锛氭竻鎺?`last_phone_ip` 鍙蛋骞挎挱锛屾墜鏈?1.12.11 浠嶈兘鍙戠幇骞惰繛涓婏紙23:32:53銆屾墜鏈哄凡杩炴帴: ANE-AL00銆嶏紝`/health clients=1`锛夛紱鍗曟挱鍏滃簳鍚屾椂淇濈暀銆?- 0.4.33 鍗曟挱鍏滃簳浠嶅湪浣嶏紙`last_phone_ip=192.168.1.17`锛夈€?
### 杩涜涓?- 鏃犮€?
### 寰呭姙
- 鎵嬫満绔€?.12.11 鏄惁浼氶噸澶嶆壂/澶氬紑閲嶈繛銆嶇敱瀹夊崜浼氳瘽纭锛汸C 渚?`clients` 褰撳墠绋冲畾涓?1銆?- 鐗堟湰闃堝€硷紙璁剧疆椤点€屾渶浣庢墜鏈虹増鏈€嶏級浠嶄负 0锛堜笉闄愬埗锛夛紝绛夊畨鍗撶绋冲畾鍚庡啀瀹氥€?
### 闃诲
- 鏃犮€?
### 涓嬩竴姝?- 瑙傚療 24h锛氳嫢鍐嶅嚭鐜般€屾墜鏈哄凡杩炴帴銆嶅欢杩?> 60s锛岃€冭檻鎶?UDP 骞挎挱闂撮殧 5s鈫?s銆?

## 1.12.13（2026-12-11 00:00 +08）新增

- 7 个残留弹窗全部迁到 `MainActivity.PageShell`：个人主页、昵称编辑、签名编辑、头像选择、天气详情、电池优化提示、锁屏密码。
- 「锁定终端」恢复：锁屏层改为独立全屏 `KioskActivity`（原先塞在 MainActivity 的 decorView，实测被 libGDX SurfaceView 盖住，锁了等于没锁）。长按 1 秒或连点 5 次唤 PIN（默认 2468），解锁回主界面；hub 的 unlock_phone 仍可远程解锁。
- 事件卡去掉「上半部分小框」：`EventCardDrawable` 的 26dp 矩形描边换成 46dp 渐隐柔光。
- 归档：`F:\SeeleAgest\apk-snapshots\1.12.13(1118)`，SHA-256 `E2A6CADA9E9B0FF3264103AAE6593E82494CCB065E28BC7F3BD79E32D614C974`。
## 状态板 2026-12-11 00:25 +08

### 已完成
- 1.12.16(1121) 互通修复：unlock_phone 由 service 线程直接 inish() 改为主线程 KioskActivity.finishSelf()；lockTest 额外参数只消费一次（否则 onResume 重锁，远端解锁看起来无效）。
- 互通实测：手机在线（/health clients=1、版本 1.12.16）→ hub POST /phone/unlock → 手机从「终端已锁定」回到主界面（.shots/u6.png）；PC 推送 utomation.starrail 事件手机弹卡（.shots/hx2.png）。
- 归档 F:\SeeleAgest\apk-snapshots\1.12.16(1121)，SHA-256 76e4ffff70863818e45569b2191351b7fef1a89be14b4977c59c560d2e243a0f。

### 待办
- 事件卡「真实 automation.starrail」在 hub 在线时的截图（与测试事件同渲染，待补一张）。
- 三项验收：华为 24h 常驻回归、三态插拔充电、整工具清单实机。
## 状态板 2026-12-11 00:50 +08

### 已完成
- 黑希语音补齐：用 edge-tts（zh-CN-XiaoyiNeural）生成 gen_376（开拓者，你的体力溢出啦，快上车！3648ms）与 gen_377（新的一周，要记得去打模拟宇宙哦~ 3888ms），ogg vorbis 44.1k mono 96k，写入 ssets/voice/seele_black/manifest.json；代码回退为原句 playText。
- 1.12.22 / 1127 构建并装机（ersionName=1.12.22），归档 F:\SeeleAgest\apk-snapshots\1.12.22(1127)，SHA-256 \7963896…\。

### 待办
- 语音**实机播放**复验：需先关「启用静音时段」（默认 true，23:00–08:00），再起中枢（63990 webhook / 63991 ws）并推 /automation/starrail，看 logcat oice play char=…。
- ③ 事件卡 DRAGON.END / MEELE / 周本 三类配色截图。
- ④ 充电三态第 3 态 petMode + 静音时段声学复验。

## 状态板 2026-12-11 01:00 +08

### 已完成
- 系统播报角色化（1.12.24 / 1129，装机 + 归档 \e0d22a7…\）：
  - eventAnnouncement() 的 7 条中性系统文案全部换成三角色语音包内**已有录音**的角色台词（米游社掉线/体力溢出/委托/派遣/出错/完成/新动静），设备与提醒消息仍原样播报。
  - device./reminder 播报改为「先语音包 playAny，命中不到才退回 TTS」，即听到的是角色声音而不是系统合成音。
  - ssets/voice/rules.json 全量核对：21 条规则的台词均已存在 seele/elysia/seele_black 三套清单中，无需改写。
  - 修复 seele_black/manifest.json 被 PowerShell 写入的 BOM（会导致 Android 端解析失败）。

## 状态板补记 2026-12-11 01:47 +08
### 已完成
- 1.12.28/1133：三色事件卡（粉/金/蓝），weekly 判定前移；已归档并 icacls DENY(W)。
- 语音门与静音默认修复（1.12.26/1.12.27）两次 logcat 取证：gen_379（黑希）、gen_303（爱莉希雅）。
### 待办
- 修「事件卡第 3 条起不刷新」（疑似 submitList 复用同一 list 实例）。
- ④ 充电三态第 3 态（petMode）+ 静音时段复验；⑤ 24h/桥在线率；⑥ v2 灰度。- 已修 1.12.29：「事件卡第 3 条起不刷新」实际是 RecyclerView 插入锚点问题，submitList 后 near-top 时 scrollToPosition(0)。
## 状态板补记 2026-12-11 02:02 +08
### 已完成
- 1.12.29/1134：事件列表插入锚点修复（新事件置顶可见）。
- 1.12.34/1139：调试门禁三入口，④ 的 DND/静音声学复验通过（对照组正常出声）。
### 待办
- ④ 剩余：充电三态（未充电/充电中/满电）真机切换截图（需插拔 USB 或模拟满电）。
- ⑤ 24h 挂测 + 桥在线率；⑥ v2 协议灰度检查。
## 状态板补记 2026-12-11 13:24 +08
### 已完成
- 1.12.35/1140：HUD 电量三态（未充电/⚡充电中/满电·满）已实现并截图归档；④ 的充电三态验收完成。
- ④ 静音/DND 声学复验已在 1.12.34 通过（clearGate 对照出声、dnd/quiet 均抑制）。
### 待办
- ⑤ 24h 挂测 + 桥在线率；⑥ v2 协议灰度检查。