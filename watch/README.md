# 希儿手表端固件 v2（ESP32-S3-Touch-AMOLED-2.06）

按 `../docs/watch-v2-plan.md` 落地的固件：全板 13 个元件都有职责、BLE 与 WiFi 同时在线、
四套 Q 版皮肤各有像素小人。

> **状态**：已在真机上跑通——六个 I2C 器件全部在线、开机自检 8 项全绿、五页 UI 全部出图、
> 中文点阵字体正常、触摸能报点。当前 `pio run`：RAM 57.8% / 189KB，Flash 30.5% / 1.92MB。
> 仍待真机确认：触摸边缘映射、翻页/点击手感、亮度曲线（55% 室内 / 12% AOD 已定）。

---

## 0. 串口调试台（不用改代码重烧）

串口 115200，命令以回车结尾：

| 命令 | 作用 |
|---|---|
| `?` | 帮助 |
| `b 55` | 亮度百分比（0–100） |
| `w` | 亮度扫描 0→100%，每档 5%、1.2 秒 |
| `d` | 开关触摸调试（串口打印 + 屏上回显坐标） |
| `c` | 四点标定（左上/右上/左下/右下） |
| `p 0..4` | 跳页：0 表盘 1 树脂 2 事件 3 语音 4 皮肤 |
| `a` | 亮屏 / AOD 切换 |
| `s` | 打开开机自检页 |
| `h` | 回到表盘并关掉所有浮层 |
| `o` | 打开/关闭设置页 |
| `i` | 打印状态（内存/自检/电量/连接） |
| `tr` | 硬复位触摸：TP_RST 脉冲 + 总线探针 + 必要时 `Wire.begin()` 重挂驱动 |
| `g` | 帧缓冲降采样成 64×40 ASCII 打串口 |
| `G` | 导出整帧：`[fbraw] 410 502` 头 + 410×502×2 字节 + `[fbraw] end` |
| `t` | 弹一个测试悬浮窗（1.4 秒自动消失） |
| `n <ssid> <pwd>` | 配 WiFi：写入 NVS 并立刻连接（2.4G） |
| `H <host:port>` | 设置 PC 桥地址，如 `192.168.1.13:8088` |
| `K <token>` | 设置桥 token |
| `m` | 打印 AXP2101 各路 ALDO/BLDO 状态，并把 ALDO1/2 拉到 3.3V |
| `say <文本>` | 控制台对话：文本进语音页，按关键词回本地答复 + 提示音 |

配套脚本（PC 端，`python` 需装 pyserial）：

```powershell
cd seele-agest
python tools\grab_pages.py COM3     # 逐页抓帧到 docs/v2/pages/*.png
python tools\pages_contact.py       # 拼成 docs/v2/pages-contact.png 对比图
```


## 1. 构建与烧写

```powershell
cd seele-agest\watch
pio run                          # 编译
pio run -t upload                # USB 烧写（COM 口自动识别）
pio device monitor -b 115200     # 看串口日志
```

产物：`dist\seele-watch-2.06-v2.bin`（本仓库已附带一份编译好的）。

离线依赖：`lib_extra_dirs` 指向 `esp/amoled206/examples/arduino/libraries`
（lvgl 9.3 / Arduino_GFX / Arduino_DriveBus / SensorLib / XPowersLib），
只有 `NimBLE-Arduino` 和 `ArduinoJson` 从 PlatformIO 仓库拉，所以**首次构建需要联网一次**。

分区表 `partitions.csv`：A/B 双 OTA 各 6MB + 3.9MB LittleFS（`storage` 分区，留给皮肤包/背景/日志）。
> Windows 上 PlatformIO 用 GBK 读 `partitions.csv`，因此该文件**不能写中文注释**（已改成英文，别改回去）。

---

## 2. 目录

| 文件 | 作用 |
|---|---|
| `src/main.cpp` | 显示初始化、LVGL 接线、触摸/手势、按键、AOD 状态机、整帧 blit |
| `src/hw.cpp` / `hw.h` | 13 个元件的驱动：PMU / RTC / IMU / SD / ES8311+I2S 录音放音 / 按键 |
| `src/ui.cpp` / `ui.h` | 5 个页面 + 设置层 + 开机自检层，像素小人解码与显示 |
| `src/link.cpp` / `link.h` | BLE NUS（常连）+ WiFi STA（常关联）+ HTTP 事件/语音/TTS |
| `src/ui_strings.h` | 全部中文文案。**新增中文必须写这里**，否则 16px 点阵字体缺字 |
| `src/zh_font_cn16.c` | 生成物：16×16 1bpp 中文点阵（回退 Montserrat 显示数字英文） |
| `src/skins_data.h` | 生成物：4 皮肤 × 6 表情的 4bpp 像素小人 + 每皮肤 16 色调色板 |
| `include/board_pins.h` | 全部引脚，与厂商 `pin_config.h` 对齐 |
| `include/lv_conf.h` | LVGL 配置（RGB565、128KB 内存池、DIRECT 渲染） |
| `../tools/gen_watch_assets.py` | 生成上面两个 `src/*.c/h` 资源 |

资源重新生成（改了文案或小人画法之后必须跑）：

```powershell
cd seele-agest
python tools\gen_watch_assets.py
```

---

## 3. 元件 → 代码映射

| 元件 | 引脚 / 地址 | 固件里干什么 | 代码位置 |
|---|---|---|---|
| CO5300 AMOLED 410×502 | QSPI 4/5/6/7、11/12/8、col_offset 22 | 5 页 UI + AOD，30fps 整帧 blit | `main.cpp` `g_gfx` |
| FT3168 触摸 | I2C 0x38，INT=38 | 滑动翻页、点按、长按说话、双击回表盘 | `main.cpp` `touch_read_cb` |
| QMI8658C IMU | I2C 0x6B，INT=21 | 抬腕亮屏（z>0.55g）、峰值检测计步、睡眠判定 | `hw.cpp` `poll_fast` |
| PCF85063ATL RTC | I2C 0x51 | 断网走时；BLE 下发时间时写入 | `hw.cpp` `rtc_*` |
| AXP2101 PMU | I2C 0x34 | 电量/充电/VBUS、开机轨、关机 | `hw.cpp` `init_pmu` |
| Micro SD | SDMMC 1-bit 2/1/3 | 已挂载（皮肤包/日志落盘留给下一步） | `hw.cpp` `init_sd` |
| ES8311 codec | I2C 0x18 + I2S | 放 TTS WAV、提示音 | `hw.cpp` `play_wav` / `play_tone` |
| ES7210 双麦 | I2S RX（DIN=42） | "按住说话"录 3 秒 16k PCM 上行 | `hw.cpp` `rec_*` |
| NS4150B 功放 | PA_CTRL=46 | 放音拉高、静音/录音拉低 | `hw.cpp` `pa_ctrl` |
| BOOT 键 | GPIO0 | 短按翻页、长按说话 | `hw.cpp` `button_poll` |
| PWR 键 | GPIO10 | 短按灭屏/亮屏、长按进设置 | 同上 |
| USB native | 19/20 | 烧写 + 串口日志 | `platformio.ini` |
| WiFi/BLE 射频 | — | 同一颗 2.4G，coex 分时双待 | `link.cpp` |

板子上**没有**的东西：震动马达、环境光、心率、GPS、NFC。方案里的替代做法已写进
`docs/watch-v2-plan.md` 第 1.1 节（声音"嗒"代替触感、IMU+时间推场景亮度、呼吸节律代替心率）。

---

## 4. 交互

| 操作 | 位置 | 结果 |
|---|---|---|
| 左滑 / 右滑 | 任意页 | 下一页 / 上一页（表盘→树脂→事件→语音→皮肤→闹钟） |
| **上滑** | 任意页 | 直接跳到「事件」页 |
| 下滑 | 非表盘页 | 回表盘 |
| **双击** | 任意页 | 回表盘 |
| **长按 >700ms** | **表盘** | 打开设置层 |
| 长按 >700ms | 其它页 | 开始录音（松手结束并上传） |
| 点按小人 | 表盘 | 随机动作 + 轻音效 |
| 点电量区 / 铃铛区 | 表盘 | 打开/关闭设置层 |
| BOOT 短按 | 任意 | 下一页 |
| BOOT 长按 1.2s | 任意 | 语音（按住说话） |
| PWR 短按 | 亮屏时 / AOD 时 | 进 AOD / 亮屏 |
| PWR 长按 1.2s | 任意 | 打开设置层 |

判定细节：滑动位移到 **45px 立即触发**（不等抬手）；抬手时若位移 <30px 且按压 <260ms 记一次"轻点"，两次轻点间隔 <340ms、位置差 <46px 判为双击。

30 秒无操作自动进 AOD（只留时间与日期，亮度 0x18）；抬腕 200ms 内恢复。

---

## 5. 连接层

**BLE**：服务 `6E400001-B5A3-F393-E0A9-E50E24DCCA9E`，RX `…0002`（手机→表，写）、
TX `…0003`（表→手机，notify）。广播名 `Seele-Watch`，MTU 247，换行分隔 JSON。

手表 → 手机：

```json
{"t":"hello","fw":"1.0.0"}
{"t":"state","batt":78,"chg":false,"resin":118,"steps":3421,"wifi":true}
{"t":"voice","state":"start"}
{"t":"ack","ok":true}
```

手机 → 手表：

```json
{"t":"time","ts":1763730000,"tz":8}
{"t":"status","resin":118,"max":200,"daily":4,"daily_max":4,"full_in":252,"skin":"yusheng"}
{"t":"event","kind":"resin","text":"树脂已满"}
{"t":"skin","idx":2}
{"t":"tts","text":"今天先把树脂清一下"}
{"t":"wifi","ssid":"Seele","pwd":"******"}
```

**WiFi**：STA + `WIFI_PS_MIN_MODEM`，60s 轮询一次 `/events?since=`，语音走 `POST /voice`，
TTS 走 `GET /tts?text=`。全部 HTTP 都带 `&token=`（默认 `seele`，PC 桥 `/events` 认这个）。
配网走 BLE 下发 SSID/密码，存 NVS（命名空间 `seele`，键 `ssid`/`pwd`/`host`/`token`）。

> 双待是"两条链路都保持连接"，不是同时跑满带宽：BLE 管控制和状态（几十字节），
> WiFi 管体积（语音 PCM、TTS、皮肤包、OTA）。

---

## 6. 首次上电验证清单

1. 串口应打印 `[pmu] … [rtc] … [imu] ok [sd] ok [audio] ok`，开机自检页 8 行全绿；
2. 屏若显示雪花/偏移 → 先核对 `LCD_COL_OFFSET1=22` 与 `Arduino_CO5300` 构造参数；
3. 触摸不动 → 打印原始 `TOUCH_COORDINATE_X/Y`，确认是否需要 `x = 409 - x` 翻转；
4. 亮度调到 `0x18` 若黑屏，说明该面板低亮度会灭，改 `0x28`；
5. BLE 用 nRF Connect 连 `Seele-Watch`，往 RX 写一行 JSON 看 TX 是否回 `ack`；
6. 录音：按住说话后串口看 `rec_len`，再用手机放回放确认没有底噪自激（功放必须关）。

## 7. 已知限制 / 下一步

- 中文只有 16px 一档（大字标题靠 Montserrat 数字）；要 24px 中文标题得再生成一套点阵；
- 皮肤目前编进固件（`skins_data.h` 215KB），SD 卡热更新 `skin.bin` 还没接；
- OTA 分区已切好，`/ota` 下载写 `Update` 的流程留空（怕没验证就断电变砖）；
- 24 小时长跑、功耗实测（方案估算 AOD 20~24h）、AMOLED 烧屏偏移都还没做；
- `docs/watch-v2-plan.md` 里的 40 帧动画表目前只实现 6 个表情的静态帧，动作帧留待第二步。
- **板载麦克风仍是静音**：ES7210 已按参考序列初始化（复位、16bit I2S、MIC1/2 上电、0dB），AXP2101 六路 ALDO 实测都是 3.3V 且已使能，但 `r` 命令录音峰值只有 1/32767。因此语音输入先走**控制台**：串口 `say <文本>` 把话送进语音页并按关键词回本地答复；中文点阵已扩到 GB2312 全字库（6877 字，Flash 34.9%），任意常用汉字都能显示。

## 8. 背景与主题（v2.1）

- 背景图层三层：g_bg_img（src/bg_default.h，410×502 RGB565，取自 docs/bg-pack/tree30/f_000030.jpg，压暗 0.82）→ g_bg_tint（皮肤色调渐变：上 accent → 下 0x05040A）→ g_bg_veil（黑 60%）；AOD 时压罩加深到 90%、tint 降到 20%，保留时间/日期/在线，状态栏整条隐藏。
- 五套皮肤换的是 g_bg_tint 的颜色与浓度（愈生佑翎 40% / 彼岸双生 50% / 死之律者 70% / 死生之律者 60% / 爱莉希雅 40%），卡片 90% 不透明，按钮跟随 accent。
- 切皮肤：串口 k 0..4，或点皮肤页（3 列 2 行五宫格）。grab_skin_themes.py 一次抓五套主题拼对比图。
- Flash 41.5%（2.61MB / 6.29MB），背景头文件 2.08MB 源码会让增量编译变慢（改 bg_default.h 要 ~4.5 分钟）。

## 9. 动态背景（v2.3：SD 优先）
- **帧源优先级**：SD 卡 `/bg/f_000001.jpg`、`f_000002.jpg`…（连号，缺号即止）→ 没有 SD 帧时退回固件内嵌的 `src/bg_frames.h`（10 帧、369KB，`tools/gen_bg_frames.py` 生成）。
- **首次上卡自动播种**：SD 里没有 `/bg/` 或帧损坏时，把内嵌的 10 帧写进去（每帧写完回读 size 校验，最多重试 3 次；扫描时用 JPEG 的 `FF D8` / `FF D9` 判完好，坏帧删掉重写）。日志：`[bg] 已把 10/10 帧种子写入 SD /bg/`。
- **开机预载**：`preload_sd()` 把 SD 上的帧一次性读进 PSRAM（单帧上限 200KB、总量上限 4MB ≈ 100 帧），运行期完全不碰 SD —— 之前逐帧读卡会撞 `diskio_sdmmc: sdmmc_read_blocks failed (0x101)` 直接解码失败。
- **播放**：`bgplay` 独立 FreeRTOS 任务（core 0、优先级 1）用 JPEGDEC 解到 `g_frame`（411KB PSRAM），只置 `g_new_frame`；**换图由 UI 线程做**（`loop()` 里 `bgplay::take_frame(&fb)` → `ui::set_bg_frame(fb)`），AOD 不换图（冻结在进 AOD 的那一帧）。
- 实测（SD 源）：`[bg] 预载 10 帧到 PSRAM，共 361KB` → `[bg] SD 16~17 帧/2s 平均解码 106ms 实测 8.0fps`。106ms/帧已吃掉 8fps 预算（125ms）的 85%，再高会掉帧。
- 换更多帧：直接把 410×502 JPEG 按连号丢进 SD 的 `/bg/`，重启即生效（≤100 帧、单帧 ≤200KB）。
- 调频：串口 `v <fps>`（默认 8）。
- **LittleFS 仍不可用**：`pio run -t uploadfs` 的镜像与固件里的 joltwallet/esp_littlefs 不兼容（`Corrupted dir pair` / `mount failed (-84)`），所以帧走 SD / flash，不再走 LittleFS。


## 10. 皮肤包（v2.4：SD 热更新）

- 包路径：SD `/skins/skin_pack.bin`；存在就用它，不存在继续用固件内嵌的 `skins_data.h`（同一份数据源）。
- 格式（小端）：`"SKN1"` + `u8 ver=1` + `u8 skins` + `u8 exprs` + `u8 rsvd` + `u16 cw` + `u16 ch`，之后每套皮肤：`char name[8]` + `u16 pal[16]`（RGB565）+ `exprs × (cw*ch/2)` 字节 4bpp（索引 0 = 透明）。
- 生成：`python tools/make_skin_pack.py` → `assets/pixel/skin_pack.bin`（5 套 × 7 表情 = 49.4KB）。
- 推送：`python tools/push_skin_pack.py COM3`（串口 921600，**128 字节分块 + 每块 ACK**；块必须 ≤128B，因为 HWCDC 的 RX FIFO 只有 256B，2048B 的块会丢字节）。50KB 约 17 秒。
- 设备侧串口命令：`u <len>` 开始收（回 `READY`）、`c <n>` 收一块（回 `OK got/len`）、收满自动写 SD + 重载 + `ui::reload_skins()`；`P` 手动重载包。
- 日志：`[skin] SD 皮肤包已加载：5 套 × 7 表情，49KB` / `[skin] 皮肤已重载（SD 包）`。
- 已验证：把包里 yusheng 的 `pal[1]`（描边/主色）改成 0x07E0 再推上去，表盘小人的头发立刻变绿 —— 说明 SD 包确实在驱动渲染。

## 11. 两段式 OTA（v2.5：先下载后确认）

不自动刷机，分两步，避免"下到一半变砖"：

1. **下载到 SD**：`o <url> [md5]`
   - 例：`o http://192.168.137.1:8099/ota-test.bin 336267b335e516b14aa59d8f25b025cf`
   - 边写边算 md5，落到 SD `/ota/fw.bin`；校验不通过就删文件并报 `[ota] 下载失败`。
   - 成功打印 `[ota] 下载完成 3038384 字节，md5=...` 与 `[ota] 已下载，串口 oy 确认升级 / on 取消`。
2. **用户确认后才写 flash**：`oy`
   - 打印 `[ota] 开始写 flash，3038384 字节` + 每 8% 一条进度，成功后删掉 SD 包并重启。
   - `on` 取消并删除已下载文件；开机若发现 SD 上还有包会提示 `[ota] SD 上有已下载的固件：串口 oy 升级 / on 取消`。

实测（本机 `python -m http.server 8099` + 手机热点 `192.168.137.1`）：3.0MB 包下载约 40 秒、md5 一致、`oy` 写 flash 后 `rst:0xc (RTC_SW_CPU_RST)` 正常启动，开机不再提示待升级。

> ⚠️ 内存坑（踩过）：后加 `JPEGDEC` + 背景预载后，内部堆只剩 ~13KB，`WiFi.mode()`/`WiFi.begin()` 会报 `esp_wifi_init 0x101: ESP_ERR_NO_MEM`、`STA enable failed`，表现是"WiFi 永远连不上"。修法两条同时做：`LV_MEM_SIZE` 128KB→64KB，并在 `net::init()` 之前先 `WiFi.persistent(false); WiFi.mode(WIFI_STA);`（早初始化，堆还有 ~58KB）。

## 12. 低功耗与自愈（v2.5）

屏幕熄灭（AOD）之后做的事：

| 措施 | 说明 |
|---|---|
| 分钟级重绘 | AOD 只在"分钟变了"时才 `ui::tick() + lv_timer_handler() + draw16bitRGBBitmap`，不再 30fps 空转 |
| 纯黑底 | 隐藏背景图与色罩，只留时间/日期/在线状态（AMOLED 黑像素不发光） |
| 停动态背景 | `bgplay::stop()`；唤醒再 `bgplay::start_fps(8)` |
| 卸载 SD | `SD_MMC.end()`；采样转 PSRAM 环形缓冲（640 条≈5 小时），唤醒后 `powerlog::flush()` 补写 `/power.csv` |
| 降 CPU | `setCpuFrequencyMhz(80)`；唤醒回 240 |
| WiFi 关射频 | `net::set_low_power(true)`（`WiFi.mode(WIFI_OFF)`），30 秒重连一次 |
| BLE 广播变慢 | `adv->setMinInterval/MaxInterval(1600)` = 1 秒一次 |
| light sleep | 灭屏且无 BLE 连接、**且没插 USB** 时，每 2 秒 `esp_light_sleep_start()`，靠 TP_INT 低电平唤醒 |

串口相关命令：`sl 0/1` 开关 light sleep、`hz <秒>` 强制灭屏 N 秒、`tr` 手动硬复位触摸。

**功耗实测口径教训**：AXP2101 没有电池电流 ADC，只能用 500mAh 电芯按"电量百分比速率"反推；但电量计 1% 一格，在 10 分钟窗口上量化误差可达 ±50%，且拔线初期有电压弛豫。**看 mV/min 比看百分比可靠**（基线 12.9 mV/min ≈ 370mA）。实测：纯黑 AOD 约 130–165mA（≈3 小时），大头是面板 GRAM 以 60Hz 刷新 + 驱动 IC，与画面内容无关。

> ⚠️ I2C 自愈的坑（踩过两次）：core 3.x 的 i2c-ng 驱动一旦碰到 `Wire.end()`，或有人 `pinMode()` 抢 SDA/SCL，就会永久 `ESP_ERR_INVALID_STATE`，表现为每 250ms 刷 `i2cWrite(): i2c_master_transmit failed: [259]`，同时 PMU/RTC/触摸全挂。所以复位路径只允许：拉 `TP_RESET` 脉冲 → 用 `Wire.beginTransmission(0x34)` 探总线 → 必要时 `Wire.begin()` 重挂（**绝不 `Wire.end()`、绝不 `pinMode(IIC_SDA/IIC_SCL)`**）。
## 13. 像素小人（v3.0：模型直出）

- 数据来源：`assets/spine/{seele,elysia}`（RAR 解包后的 Spine 工程），取其 `封面.png`（模型默认姿态的 Q 版渲染）逐角色抠图。
- 管线：`tools/spine_sprite5.py`（128×160、面积均值缩放、15 色中位切分、1px 描边、提亮一档）→ `assets/pixel/spine128/*.png`。
- 表情：`tools/anchors.py` + `assets/pixel/anchors.json`（每套皮肤的眼框/嘴位）→ `tools/face_parts3.py` 生成 `assets/pixel/spine128_expr/<skin>_<expr>.png`；希儿 happy 贴模型自带「卖萌-眼睛」（><），blink 画闭眼线；爱莉希雅用同风格弧线。
- 表情部件（`assets/spine/parts/seele/`）：`卖萌_眼睛`、`疑惑_眉毛/嘴巴`、`认真_眉毛`、`微笑_嘴巴`、`眼线`、`瞳孔`、`高光`…爱莉希雅只有 `L/R_闭眼`。
- 表情映射：`blink` 闭眼线、`happy` >< 眼 / ^^ 弧、`think` 疑问眉+小圆嘴、`listen` 认真眉+短横嘴、`sleepy` 闭眼+横嘴（`tools/face_parts3.py`）。
- 清单：`SKIN_COUNT=10`（希儿 4 + 爱莉希雅 6），`EXPR_COUNT=7`（idle/blink/happy/think/sleepy/listen/wave）。
- 串口命令：`k <0-9>` 切皮肤、`ex <0-6>` 锁定表情（抓图用，`ex 0` 解锁）。
- 新增皮肤：把一个 128×160 PNG 丢进 `assets/pixel/spine128/`，在 `tools/anchors.json` 补 eye/mouth，跑 `python tools/face_parts3.py` + `python tools/gen_watch_assets.py`，再 `pio run`。

## 14. 语音播报：已放弃（v2.6 回滚）

- 链路本身是通的：`p0/bridge/server.py` 有 `GET /tts?text=`（Windows SAPI，返回 16k 单声道 WAV），手表能下载完整字节并"播放完毕"。
- **但没有声音**：喇叭/功放/ES8311 硬件正常（烧官方 `08_ES8311` 例程能听到音乐），而我们固件里 `i2s.write` 返回满额、ES8311 寄存器与官方例程逐字节一致（`docs/vendor_regs.txt` vs `docs/watch_regs.txt` 80 个寄存器全同）、功放 GPIO46 常开，仍然静音 —— 根因未定位。
- 决定：**放弃并删除手表端 TTS/音频调试脚手架**（`request_tts`、`tts` 命令、`beep/pa/patest/esw/esr/esdump/airedo`、`audio_selftest` 与 `r` 命令）。保留 `hw::play_tone`（界面点击/闹钟/通知用），但同样听不到。
- 桥端 `/tts` 保留未删，将来若换板子或定位到时钟问题可直接复用。
