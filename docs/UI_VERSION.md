# UI 美化线版本规则

> 2026-12-09 版本体系重置：本文件仅作历史记录；当前版本以 `pc-hub/app/version.py`（PC）与 `versionName=1.9.0`（Android）为准。


- 应用版本仍按 `x.xx` 严格规则（当前 `1.01`；整数位无上限、无前导零，小数 `00`–`20`），UI 美化线单独从 **UI 1.0** 起算。
- UI 版本号只用于美化迭代：`UI 1.0`、`UI 1.1`……不改变 APK 的 `versionName` / `versionCode`。
- 每次 UI 美化交付递增一个小版本；当前最新为 **UI 2.23**。
- 版本号规则：`UI x.y` 每个交付 APK 严格 +0.01，不跳号；1.14 为未产出 APK 的保留空号，从 1.15 起连续。
- UI 1.0 / 1.1 / 1.2 / 1.3 / 1.4 / 1.5 / 1.6 / 1.7 / 1.8 / 1.9 / 1.10 / 1.11 / 1.12 / 1.13 / 1.15 / 1.16 / 1.17 / 1.18 / 1.19 / 1.20 / 1.21 / 1.22 / 1.23 / 1.24 / 1.25 / 1.26 / 1.27 / 1.28 / 1.29 / 1.30 / 1.31 / 1.32 先在 Q3 上验证；Nova 3e 离线 24h 于 2026-12-03 通过后合并到 Nova 3e，合并应用版本 **1.01**（versionCode 1001）。
- 正式版发布时，APK 仍使用应用版本号；UI 版本写入 CHANGELOG 和归档 manifest 的备注。
- 24h 通过后，UI 美化版合并到功能机 Nova 3e；Q3 继续作为 UI 验证样机。合并采用同包名/same signature `adb install -r`，保留数据。
- 合并必须按 `VERSION_POLICY.md` §7.1 递增应用版本（1.00 → 1.01），并同步 `build.gradle.kts`、更新日志标题、`UI_VERSION.md`/归档 manifest、关于页四处；UI 版本取非 Q3 专属变更中的最高版本（本次 UI 1.32）。

## 已归档

| UI 版本 | APK | SHA-256 |
| --- | --- | --- |
| UI 1.0 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-d9b06bad.apk` | `D9B06BADDE1445C0646D97B6F0CBA738FCCFB80CE470374F2D70495A5E693F22` |
| UI 1.1 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-7c9e6e41.apk` | `7C9E6E410B9524B4DC4BCD2330047D9DBDCDD5A5B94A58D6207F01A8E1E02D93` |
| UI 1.2 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-530fab53.apk` | `530FAB5342A15F2E8F132FB7DA6C68CEF0000CE3E6A30A6693114B30E5DDAD87` |
| UI 1.3 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-ae9d2ab2.apk` | `AE9D2AB208F860C5E545A804E426467F690D1428292102174176C760646CECDE` |
| UI 1.4 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-0eb05bb6.apk` | `0EB05BB6D4574B013137EBB085A5BDA9AF0F0F12917EAE215E8D97DA6A65B3A6` |
| UI 1.5 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-601b0af6.apk` | `601B0AF6266E7F0AB38EEF49FBECDD3BEB0F4720A00BA1CBAF3C7E5295B146D2` |
| UI 1.6 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-05cf5267.apk` | `05CF526741B496D74C1A8653EF1F215EE5070A653E160F55F7CF66A0DE23ECF6` |
| UI 1.7 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-7912d379.apk` | `7912D379A5EF81BB239958776D95A5EBB78AE50C93F021AE7F57CC5646D2AAA2` |
| UI 1.8 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-d0420182.apk` | `D042018285F6F5B1BB388308CA4DDD2256C2BFC103F2CF0B42A5543DC2B94C2D` |
| UI 1.9 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-fee544e2.apk` | `FEE544E2DDA33CB8D67EE23F9E3EEDFAA918BBBA9DEE67B2193ED3A008A73807` |
| UI 1.10 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-85c2927b.apk` | `85C2927B2FF73BFF416C3B5CE8823EE34588D45C35E07D5906FA997C0CFCAE5F` |
| UI 1.11 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-d49354cf.apk` | `D49354CF1F8861D546C14A459718E9539EA7529633708D1737B1B42B35B3A707` |
| UI 1.12 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-2a6b5b80.apk` | `2A6B5B803915ED7EBFF720AF5A6422AF53A7DA081E610AE559FC586AFA95D36A` |
| UI 1.13 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-3e14685e.apk` | `3E14685ED0DADD2FDAC8FBF4B84801AF65218A1072CDC9A7CDBA273471B90729` |
| UI 1.15 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-ed99be00.apk` | `ED99BE0056B350CC09FB8EF3EDB1426D89CF681223C51EEBAAB871441D96C46C` |
| UI 1.16 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-623b3f3d.apk` | `623B3F3D43319D8F79D05C88C39B7DB4141B4380A842A7DBE11224213676ABD3` |
| UI 1.17 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-bb791fe6.apk` | `BB791FE63F2EACC002099D720FE18D7D6D070C5EE798ECDB8674C68B314AECC8` |
| UI 1.18 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-8e6afa94.apk` | `8E6AFA946E3E505B0CE44BB786CF2629E544236F7AD214C3C1907919FDB72408` |
| UI 1.19 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-84e44831.apk` | `84E44831803DCCB6A6AA067191DF209EA580407F60DC39AE8BA8C52D52F83384` |
| UI 1.20 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-7b33d446.apk` | `7B33D44691B44B30FEFC622C640BA5AF3BF43BF97F9832AA2A4FA9408BA439F6` |
| UI 1.21 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-82e1fb15.apk` | `82E1FB157A4E29A26EFE0A21AEFDFF12815E2288D803B495CFB84B5AB38BD5ED` |
| UI 1.22 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-7175880d.apk` | `7175880DAD88FC44A69AD19776E1101EBD7D5380DEE0A5F424EB24F51D81392F` |
| UI 1.23 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-e3c9abbc.apk` | `E3C9ABBCD5A04B1D06DC081B4E3A85EFAFEEB30ECCF52A08C5D7555CF9D40769` |
| UI 1.24 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-c7b26aba.apk` | `C7B26ABA360B5BB37DDF1849BDB7E85CA8A813ECB44BA4D4FADC78F5C85C3307` |
| UI 1.25 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-5c98b0d5.apk` | `5C98B0D5D27497EA374A5CB1C68D8DB0CB2C56030A68EF60DD26D0F7D88D9DFD` |
| UI 1.26 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-2081b21b.apk` | `2081B21B2BE82C39D8B20F02FEBC944C6A1213B32E2173973D98CC9137C4393F` |
| UI 1.27 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-4d36d3ee.apk` | `4D36D3EEC1AAE3CDE168F182BFE5925E5F0B0048797C3092C3AFF392C83CE756` |
| UI 1.28 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-2a093b83.apk` | `2A093B83F037F1F1F8B1EE09E1038468B0E264B5F5F6DA2A7B83613BC82ED7FC` |
| UI 1.29 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui-2c729909.apk` | `2C7299097ECFC197684D5F62F7A6901ED1388CC6BA611FE43993495065827C47` |
| UI 1.30 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui1.30-992344b2.apk` | `992344B23D8E75289B80E890885E9864939180A802343F8A1843896F11BE012A` |
| UI 1.31 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui1.31-3b6c0c5c.apk` | `3B6C0C5CC43225D586341099525387E2F58281F7E59483D1FC376EA5577C2F57` |
| UI 1.32 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.00-ui1.32-7cf91327.apk` | `7CF91327A9174B5BF60803929612A6014E347511CFFE2084BF9FA4E58E4FE16B` |
| UI 1.32（合并版 1.01） | `F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui1.32-b8dbd722.apk` | `B8DBD7227158FAE67260986E20F6C00F45A23A3CAEA69BF2A35FE7AEBFB429C4` |
| UI 1.33 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui1.33-e9f57ae5.apk` | `E9F57AE5F6F7854BC064BC493F89A9815AF16C4D6604FB335F64CEDA00106B7A` |
| UI 1.34 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui1.34-9dd88b3b.apk` | `9DD88B3B035F13B4BCD44B68925FA000B4AAFBDA4DAC92DEA117148EEEE5190E` |
| UI 1.35 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui1.35-de322b00.apk` | `DE322B0095DF8C7A1CCA7599936BE7422DF4AED2D148B780486A562C7066AA0A` |
| UI 1.36 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui1.36-e32430dc.apk` | `E32430DC448A46BB54D7AE1CD1C4A6EFAF5CF783F1A51BDA0E0D66EC8AA171DA` |
| UI 1.37 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui1.37-a34d8b0b.apk` | `A34D8B0B061B5156744A61E9669463977582448697AD78226C914856B077785D` |
| UI 1.38 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui1.38-60cec231.apk` | `60CEC231C9ED89AE8576FC55E11BB590305A8C05B672C282222D254B7CCC5EBA` |
| UI 1.39 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui1.39-32a06b4a.apk` | `32A06B4A83235FA80A400A3DB2CDD7BEEC34B49F885558009727B0B6B08DA3F3` |
| UI 1.40 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui1.40-21f74486.apk` | `21F7448678AE15223D6350F5E15813A3D678C488C5098C6E844C73DEDAA60D0F` |
| UI 1.41 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui1.41-829f2582.apk` | `829F25823AA79E7B36656D80BDC4BFCA53EC694E53ACAB980026AFB08E1A87F8` |
| UI 1.43 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui1.43-f7daeff4.apk` | `F7DAEFF45EBEDD9C9CB5A13BA7A3BD3BF8D4C1628B7649B773FBB9A51CB6B1C6` |
| UI 1.44 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui1.44-f3dfded7.apk` | `F3DFDED706E63F88298693DD951B1F606A1AE840EEC67D01273C260CD4D2FA65` |
| UI 1.45 | `F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui1.45-2e483568.apk` | `2E4835684FB2BC762E89BC735C9EE51B8D070CF9E568EBF9FC8BEBFE221F9AEF` |

| UI 1.88 | 2026-12-05 | 浅色主题全量适配：设置/抽屉/帮助/文档/天气/场景/本地记忆 | `seele-agest-1.01-ui1.86-ef3a66d9.apk` | `EF3A66D9…29BF` | 2026-12-05 20:19 |

## 合并记录

- 2026-12-03 16:44：UI 美化线 24h 通过后正式合并到功能机 Nova 3e。
  - `appVersion` 1.01（versionCode 1001）+ `uiVersion` UI 1.32；`check_version.py --merge 1.00 1.00` → 1.01。
  - APK：`F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui1.32-b8dbd722.apk`，manifest `MANIFEST-1.01-ui1.32-b8dbd722.json`。
  - 装机：Nova 3e `adb install -r` 16:44:27 成功，数据保留；证据 `android/screenshots/merged101_main.png`、`merged101_menu.png`。
- 2026-12-03 17:15：UI 1.33「体验重构」交付（主界面 60:40、左侧抽屉菜单、帮助四 Tab、弹窗统一右上 ✕、危险操作二次确认、发光滚动条）。
  - `appVersion` 1.01（versionCode 1001）+ `uiVersion` UI 1.33；APK `F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui1.33-e9f57ae5.apk`，manifest `MANIFEST-1.01-ui1.33-e9f57ae5.json`。
  - 装机：Nova 3e `adb install -r` 17:15:59 成功，数据保留；证据 `android/screenshots/ui133_final_main.png`、`ui133_final_drawer.png`、`ui133_help_connect.png`、`ui133_help_trouble.png`、`ui133_help_safety.png`、`ui133_confirm.png`。
- 2026-12-03 18:06：UI 1.34「布局与交互打磨」交付（抽屉贴边+18dp 圆角+10% 刘海缩进、单列 60dp 行、自定义玻璃 Toast、二级 X / 三级 ‹、去掉弹窗底部保存）。
  - `appVersion` 1.01（versionCode 1001）+ `uiVersion` UI 1.34；APK `F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui1.34-9dd88b3b.apk`，manifest `MANIFEST-1.01-ui1.34-9dd88b3b.json`。
  - 装机：Nova 3e `adb install -r` 18:08 成功，数据保留；证据 `android/screenshots/ui134_final_main.png`、`ui134_final_drawer.png`、`ui134_final_settings.png`、`ui134_back_toast.png`、`ui134_toast.png`、`ui134_scene.png`。
- 2026-12-03 18:57：UI 1.35「紧凑与毛玻璃」交付（46dp 细长行、半透明毛玻璃+极细发光描边、头部单行对齐、底部版本小字、隐藏滚动条）。
  - `appVersion` 1.01（versionCode 1001）+ `uiVersion` UI 1.35；APK `F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui1.35-de322b00.apk`，manifest `MANIFEST-1.01-ui1.35-de322b00.json`。
  - 装机：Nova 3e `adb install -r` 18:56:46 成功，数据保留；证据 `android/screenshots/ui135_main.png`、`ui135_drawer.png`、`ui135_drawer_bottom.png`。
- 2026-12-03 19:07：UI 1.36「贴边与紧凑」交付（内容贴近刘海 8dp、四角统一 18dp、场景卡片瘦身）。
  - `appVersion` 1.01（versionCode 1001）+ `uiVersion` UI 1.36；APK `F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui1.36-e32430dc.apk`，manifest `MANIFEST-1.01-ui1.36-e32430dc.json`。
  - 装机：Nova 3e `adb install -r` 19:06:28 成功，数据保留；证据 `android/screenshots/ui136_main.png`、`ui136_drawer.png`、`ui136_scene.png`。
- 2026-12-03 19:18：UI 1.37「玻璃与层级精修」交付（自绘近不透明玻璃、仅上/右/下发光边、头部发光圈、44dp 渐变行卡、青色状态字）。
  - `appVersion` 1.01（versionCode 1001）+ `uiVersion` UI 1.37；APK `F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui1.37-a34d8b0b.apk`，manifest `MANIFEST-1.01-ui1.37-a34d8b0b.json`。
  - 装机：Nova 3e `adb install -r` 19:17:53 成功，数据保留；证据 `android/screenshots/ui137_main.png`、`ui137_drawer.png`。
- 2026-12-03 19:23：UI 1.38「头部比例重排」交付（头像 40dp、名字 17sp、主页移到名字下方 9sp、头像与列表图标对齐）。
  - `appVersion` 1.01（versionCode 1001）+ `uiVersion` UI 1.38；APK `F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui1.38-60cec231.apk`，manifest `MANIFEST-1.01-ui1.38-60cec231.json`。
- 2026-12-03 19:53：UI 1.39「断网陪伴模式」交付（断网 10s 进入陪伴模式·本地、呼吸角标、背景压暗、降帧 24fps、两种离线台词、恢复补发面板、PET 文案更名）。
  - `appVersion` 1.01（versionCode 1001）+ `uiVersion` UI 1.39；APK `F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui1.39-32a06b4a.apk`，manifest `MANIFEST-1.01-ui1.39-32a06b4a.json`；装机 19:53；证据 `ui139_offline.png`/`ui139_sync.png`/`ui139_back7.png`。
- 2026-12-03 20:00：UI 1.40「工具箱重组 · 智能架构」交付（9→4 分组、二三级 ‹ 返回上级、删除配装分享、DeepSeek 思考呼吸动画、角色化报错文案）。
  - `appVersion` 1.01（versionCode 1001）+ `uiVersion` UI 1.40；APK `F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui1.40-21f74486.apk`，manifest `MANIFEST-1.01-ui1.40-21f74486.json`；装机 19:59；证据 `ui140_toolbox.png`/`ui140_group.png`/`ui140_dashboard.png`/`ui140_back_to_group.png`/`ui140_root_back.png`。
  - 装机：Nova 3e `adb install -r` 19:22:59 成功，数据保留；证据 `android/screenshots/ui138_main.png`、`ui138_drawer.png`。

## 近期版本（1.92 / 1.93）

| UI 版本 | APK | SHA-256 | 说明 |
| --- | --- | --- | --- |
| UI 1.92 | F:\\SeeleAgest\\apk-snapshots\\seele-agest-1.01-ui1.92-b1a632dc.apk | B1A632DC3EBCBEDA1E03AA19FF03AC39A8523859A8CD8B40C20B9CF2A58F043D | 设备联动：低电量/低温/降雨提醒 |
| UI 1.93 | F:\\SeeleAgest\\apk-snapshots\\seele-agest-1.01-ui1.93-dafaf0fa.apk | DAFAF0FA55E6ABAF4942D308770D7984B8BEF660D5DA8C19D51D59906894A08C | 语音台词扩写（487 条 ≥11 字） |
| UI 1.94 | F:\\SeeleAgest\\apk-snapshots\\seele-agest-1.01-ui1.94-85520bd1.apk | 85520BD162F29A8CA35457EB980041DF576BD10495C03DC0209DDC4D903D4496 | 希儿台词清理「。，好」+尾巴打散 |
| UI 2.16 | F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui2.16-d5ec591b.apk | D5EC591B81D924CE5567558E048F682AA49788B2AE77EB4E8AF11ADD1C5CE1CC |
| UI 2.17 | F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui2.17-64f0e3d6.apk | 64F0E3D66177ECB8853FA75495F0B95BC19F51BE735BE0376FA94B8B2C808ED7 |
| UI 2.18 | F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui2.18-42f28f7b.apk | 42F28F7B1AE72EBE25B65D267C96BD5346AF368ED11D4C8CCD7E02C5FB52602D |
| UI 2.19 | F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui2.19-bf633b7e.apk | BF633B7E57B1A2DCFF58537C82A291309280D60C6235ACF00A09AB0FFE332297 |
| UI 2.20 | F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui2.20-d85e586b.apk | D85E586BA26BF3B54DE6EDA49ABDDC5E0583F8A8CF73580B3372964B545E1C68 |
| UI 2.21 | F:\SeeleAgest\apk-snapshots\seele-agest-1.01-ui2.21-5a480fd7.apk | 5A480FD7895A7231D0A7FE8AB37BDBB7A4FD510F53BFCE147361C170AF66CA22 |

## 最近版本

- **UI 1.96**（2026-12-06）：爱莉希雅语音语气优化（98 条陪伴台词重写、fixed 去重复尾、全文标点）。
- **UI 1.97**（2026-12-06）：本地对话策略（夜间助眠池、白天四池加权、防连池、最近 8 条防连发）。
- **UI 1.98**（2026-12-06）：本地行为统计——互动反馈提升对应语气池权重。
- **UI 1.99**（2026-12-06）：低落负反馈——learn_low 高时降低主动开口频率与俏皮权重。
- **UI 2.00**（2026-12-06）：学习值回落——连续 3 天不增长每 3 天 -1。

**当前**：App 1.01 · **UI 2.05**

- **UI 2.05**（2026-12-06）：离线一期——「系统与诊断」置灰、设置→对话与系统→导出记忆与设置（seele-backup-*.json）、断网 4 分钟待机时钟。

- **UI 2.05**（2026-12-06）：资料页重构（删除抽屉资料入口、左右 30/70 分栏、分层文案、头像青色光环、极简返回、Holo 面板统一）。

- **UI 2.05**（2026-12-06）：WebDAV 加密同步（AES-GCM PUT + 上次同步时间）、导出补好感度/本地记忆、离线树脂与委托按缓存时间戳估算、设置页全部可滚动。

- **UI 2.05**（2026-12-06）：资料页排版精修（严格左对齐、24/14/16/14/10sp 层级、行距 12–18dp、版本右下角、返回圆钮）。
| 2.06 | 2026-12-06 | 语音规则一期：rules.json + VoiceCenter + 勿扰开关 + 播报可打断 | `seele-agest-1.01-ui2.06-cee04107.apk` |
| 2.07 | 2026-12-06 | 资料页签名栏：可编辑名字/签名、引号斜体签名、本地持久化 | `seele-agest-1.01-ui2.07-d143a1df.apk` |
| 2.08 | 2026-12-06 | 动态主题（希儿蓝/爱莉希雅粉）+ 语音剧场好感度解锁 + 节日祝福 + 早晚感知 | seele-agest-1.01-ui2.08-b6b94f12.apk |
| 2.09 | 2026-12-06 | 设置·中枢与网络：家里 Wi-Fi SSID 选填项右侧新增「查找填入」按钮（读取当前 SSID） | seele-agest-1.01-ui2.09-c6e4ff3f.apk |
| 2.10 | 2026-12-06 | BetterGI 联动：规则动作、悬浮事件卡、震动/冒汗/蓝光、体力满/委托/断连台词 | seele-agest-1.01-ui2.10-cf0e6dd0.apk |

| UI 2.22 | 1.01 | GPT-SoVITS 角色声线(380x3, manifest v5) | 408CBE88 | 2026-12-06 20:55 |

| UI 2.23 | 1.01 | 黑希 black e10/e100_s1900，380 条；elysia 379；cache v6 | 698735EA | 2026-12-06 21:20 |

| UI 2.24 | 1.01 | 音量解锁轮询/充电3h去重/抽屉滚动 | 4A16D5F0 | 2026-12-06 21:40 |

| UI 2.25 | 1.01 | 天气实时刷新（2min/前台/网络恢复）·图标状态统一 | 1BA4EC79 | 2026-12-06 21:46 |

| UI 2.26 | 1.01 | 充电语音改为按插电事件播报 | 5B8C1CBC | 2026-12-06 21:52 |

| UI 2.27 | 1.01 | 充电静态接收（进程死也能播）·按次去重10s | C5A92C47 | 2026-12-06 21:57 |

| UI 2.28 | 1.01 | 充电检测：静态广播+15s轮询兜底 | 6335BB0B | 2026-12-06 22:04 |

| UI 2.29 | 1.01 | 充电轮询独立10s定时器·前台/后台/息屏验证 | 1C2D1C5F | 2026-12-06 22:12 |

| UI 2.39 | 1.01 | 充电播报 media 通道+爱莉啦放慢 | EA8DB0A9 | 2026-12-06 23:08 |

| UI 2.40 | 1.01 | 充电播报抢占+爱莉啦回退GPT | 76CD65A1 | 2026-12-06 23:19 |

| UI 2.43 | 1.01 | 充电语音独立播放器 | F84DB75C | 2026-12-06 23:29 |

| UI 2.48 | 1.01 | 充电播报改系统TTS+探针修复 | 66DB3336 | 2026-12-07 00:10 |

| UI 2.49 | 1.01 | 充电恢复角色语音 | 82DFA1D7 | 2026-12-07 00:20 |

| UI 2.50 | 1.01 | 试听充电语音生效+台词补匹配 | CCDC15E7 | 2026-12-07 00:25 |
| UI 2.53 | 1.01 | 关于页+5连点进说明；锁定页长按2秒唤醒密码 | B3B316E8 | 2026-12-07 00:30 |
| UI 2.54 | 1.01 | 关于与使用说明独立：关于页、说明改回原 4 页标签 UI | C0E17465 | 2026-12-07 00:38 |
| UI 2.55 | 1.01 | 抽屉重排：听我说→工具箱→场景→专注→提醒；外观区 皮肤→背景→待机动作→待机语音→深夜语音→陪伴→勿扰 | AE5B541F | 2026-12-07 00:40 |
| UI 2.56 | 1.01 | 使用说明滚动修复：弹窗高 80% 屏、滚动区填满剩余高度，滑动生效 | 16A9679F | 2026-12-07 00:43 |
| UI 2.57 | 1.01 | 关于可点击（修复监听嵌套）；听我说去掉 5 秒后缀；使用说明隐藏右滚动条 | 1AFDBD65 | 2026-12-07 00:46 |
| UI 2.58 | 1.01 | 抽屉「锁定终端」文字改红（paintRow 之后覆盖） | 626208AC | 2026-12-07 00:50 |
| UI 2.59 | 1.01 | 语音包44.1k/帮助文案/长按解锁/260ms续听 | 689102D6 | 2026-12-07 01:20 |
| UI 2.60 | 1.01 | 续听时保留对话文字，不被'请说话'提示顶掉 | 9FCC8FA1 | 2026-12-07 01:26 |
| UI 2.61 | 1.01 | 使用说明页去掉全部 emoji 图标/折叠箭头 | D13E25BF | 2026-12-07 01:25 |
| UI 2.62 | 1.01 | 接入 Sherpa-ONNX Paraformer（离线，Vosk 兜底）+ 角色名纠错 | 38A2805B | 2026-12-07 01:52 |
| UI 2.63 | 1.01 | Sherpa 识别+角色名纠错（12/12）；帮助页说明离线 ASR | EA61C1E0 | 2026-12-07 02:03 |
| UI 2.64 | 1.01 | 手机端接中枢：UDP发现+WS直连+状态三态+术语统一 | 2C920221 | 2026-12-07 02:40 |
| UI 2.64 | 1.01 | 去桥化：删除旧桥轮询与兼容区设置，仅保留中枢/Wi-Fi | 2C920221 | 2026-12-07 02:45 |
| UI 2.65 | 1.03 | 补齐 7 条缺失固定台词（希儿/黑希「我在这里。」，爱莉 5 条） | CE51D653 | 2026-12-07 22:36 |
| UI 2.66 | 1.03 | 米游社数据卡(树脂/委托/探索/更新时间+离线标记)+事件语音开关/静音时段+重连横幅(第N次)与离线补发标记 | 6056B16A | 2026-12-08 10:49 |
| UI 2.67 | 1.03 | 扫码配对(ZXing)+连接诊断(延迟/心跳/重连/20条日志/复制)+手动重新发现中枢 | 113B0B86 | 2026-12-08 10:58 |
| UI 2.68 | 1.03 | 多中枢最近3个(切换/长按改名)+事件10分钟去重+通知点击深链+夜间静音通知+中枢版本过低横幅+低电量暂缓推送(PC配套) | EC61F46B | 2026-12-08 11:05 |
| UI 2.69 | 1.03 | 待机动作/待机语音/深夜分级语音移入设置对话与系统；删除试听充电语音；删除中枢管家工具 | DC0223AA | 2026-12-08 11:12 |
| UI 2.70 | 1.03 | 树脂/委托芯片右上角、静音输入框收窄、补『我回来了。』×3音色（cache v15） | 6259F069 | 2026-12-08 11:27 |
| UI 2.71 | 1.03 | 中枢/对话页选项 2x2 网格、手动配对码、树脂芯片胶囊显隐修复 | A813AE98 | 2026-12-08 11:32 |
| UI 2.72 | 1.03 | 架构清理：删除18个无入口函数与临时脚本/生成音频 | 7F329F0E | 2026-12-08 11:36 |
| UI 2.73 | 1.03 | 二轮清理：删除 8 个未引用 drawable | 39EBF0A0 | 2026-12-08 11:40 |
| UI 2.75 | 1.03 | 树脂芯片移到网速右侧、上限默认200、对话开关间距收紧、删除手动配对 | E571A758 | 2026-12-08 11:50 |
| UI 2.76 | 1.03 | 对话页开关行高24dp、PillSwitch44x24、行间距为0 | 72E91F15 | 2026-12-08 11:55 |
| UI 2.77 | 1.03 | 扫码改竖屏锁定+解码提示音 | 19C8932E | 2026-12-08 11:58 |
| UI 2.78 | 1.03 | 树脂芯片再左移至网速右侧 330dp | FE476AD0 | 2026-12-08 12:00 |
| UI 2.79 | 1.03 | 树脂芯片与网速同排左对齐 300dp/4dp | 7B39BBC3 | 2026-12-08 12:02 |
| UI 2.80 | 1.03 | CaptureActivity 强制竖屏(manifest tools:replace) | 61865C48 | 2026-12-08 12:04 |
| UI 2.81 | 1.03 | 树脂芯片与网速垂直对齐 marginTop 8dp | B6B203CE | 2026-12-08 12:06 |
| UI 2.82 | 1.03 | 树脂芯片 8sp、去背景黑框 | 08CDE21E | 2026-12-08 12:08 |
| UI 2.83 | 1.03 | 去除天气/电量/网速HUD底板，树脂与网速同线 11dp | E5698835 | 2026-12-08 12:12 |
| UI 2.84 | 1.03 | 树脂并入HUD行内，严格同基线、右移8dp | 0A41DE25 | 2026-12-08 01:04 |
| UI 2.84 | 1.03 | 树脂并入HUD行，严格同基线 | 1C46C87A | 2026-12-08 01:06 |
| UI 2.85 | 1.03 | HUD三组间距统一8dp | C754BAA9 | 2026-12-08 01:06 |
| UI 2.86 | 1.03 | HUD间距收紧至5dp | DFA7920C | 2026-12-08 01:08 |
| UI 2.87 | 1.03 | HUD间距收紧至3dp | F4D3C586 | 2026-12-08 01:10 |

- 2026-12-08：应用 1.02→1.05（桥拆除、中枢 WS 直连/UDP 发现/45s 看门狗、息屏后台通知+播报分级、离线横幅），UI 2.23 随 1.05 归档 `SeeleAgest-v1.05-ui2.23-hub-ws.apk`。
- 2026-12-08：应用 1.06（UI 2.23）补齐内置扫码：zxing CaptureActivity 已在包内，新增 CAMERA 运行时权限申请与授权后自动重入；归档 `SeeleAgest-v1.06-ui2.23-hub-ws.apk`（240,268,920 B，sha256 5D587B08…520FBA）。
| UI 2.88 | 1.07 | 最近中枢每行新增「改名」入口；状态板重写 | D6B0BEF7 | 2026-12-08 02:53 |
| UI 2.89 | 1.07 | 改名弹窗主题化；通知直达/改名验收通过 | C8E75755 | 2026-12-08 02:59 |
| UI 2.90 | 1.07 | 版本横幅(min_hub)接入并验收；F盘归档清理 | 4DE61CD8 | 2026-12-08 03:20 |
| UI 2.99 | 1.07 | 撤销设备管理员（clearAdmin hook）；保持 START_STICKY+常驻通知 | 37291C4E | 2026-12-08 13:30 |

## 1.12.28 (1133) — 2026-12-11 01:45
- 事件卡三色：🌸 星铁日常（PINK）/ 🌾 原神日常（GOLD）/ 🗡️ 周本（ICE）；EventAdapter.gameOf 把 weekly 判定提到 genshin 之前，修 GENSHIN.WEEKLY 被吞成「原神日常」。
- 归档 F:\SeeleAgest\apk-snapshots\1.12.28(1133)，SHA-256 528edfa9253ecdd77ea63c42b6a2f1f9721a9381afec86b836b4198dfca60324。
- 已知问题：同一进程里第 3 条起事件不再刷新到列表（logcat 有 hub event，UI 不更新），疑似 submitList 复用同一 list 实例导致 DiffUtil 无变化。
## 1.12.29 (1134) — 2026-12-11 01:52
- 修「第 3 条起事件不进列表」：根因不是列表不更新，而是 RecyclerView 插入 index 0 时保持“原首条”锚点，新卡被顶到视口上方。MainActivity 的 EventRepository collector 在 submitList 回调里，若当前 indFirstVisibleItemPosition() <= 1 则 scrollToPosition(0)。
- 验证：连续推 3 条 /bettergi 事件，最新一条（01:48:22）出现在最上方（	op1.png）。
- 归档 F:\SeeleAgest\apk-snapshots\1.12.29(1134)，SHA-256 13714614244cb16742434d228df4dd09fbcd95aa72efd1d0b9f4270be2549959。
## 1.12.30–1.12.34 (1135–1139) — 2026-12-11 02:02
- 加调试门禁入口（MainActivity.debugVoiceGate）：--ez clearGate true 清 dnd/quiet/petMode；--ez dndTest true 置 dnd；--ez quietTest true 置静音 00:00–23:59。三者都会 2.8s 后经真实事件路径连发两条星铁事件（首条被 firstEventScan 吞掉）。
- ④ 声学复验结论（logcat 03 条）：
  - clearGate：oice evt gate → oice lookup char=elysia → standby playing gen_303（正常出声）
  - dndTest：只有 oice evt gate，无 lookup/playing（勿扰抑制）
  - quietTest：quiet=true，只有 gate，无播放（静音时段抑制）
- 归档 F:\SeeleAgest\apk-snapshots\1.12.34(1139)，SHA-256 108dba701522258d12823bef3690f4e086b9d251b533150f262a0fa223914b43。
- 踩坑记录：petMode=true 时事件根本不进列表，会让「静音/DND 复验」假阴性；调试入口必须同时清 petMode。
## 1.12.35 (1140) — 2026-12-11 13:24
- HUD 电量三态可辨：未充电 = 60%；充电中 = ⚡60%；满电 = 100%·满。
- DeviceStatus.Snapshot 新增 ull（BATTERY_STATUS_FULL）；MainActivity 的 	vBatteryStatus 按 full/charging 分支渲染。
- 真机复现方法：dumpsys battery set ac 0|1、set status 3|2|5、set level N，复位用 dumpsys battery reset。
- 截图：charge-A-final.png / charge-B-final.png / charge-C-final.png。
- 归档 F:\SeeleAgest\apk-snapshots\1.12.35(1140)，SHA-256 8b6cfb4eb1658c63ff217323d8cd9ac03c4499d8133511cd6b8dd0c4d8ec13f6。