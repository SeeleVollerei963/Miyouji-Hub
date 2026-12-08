# 手表固件绿屏/花屏/文字丢失：根因与修复

适用：Waveshare ESP32-S3-Touch-AMOLED-2.06（CO5300 410×502 QSPI）
文件：`watch/src/main.cpp`

## 现象

- 官方 `01_HelloWorld` 一切正常（红/绿/蓝/白全对），但自己的固件一加 SD/背景就绿屏、花屏、黑块。
- 有时只剩几个白色矩形/白色小人，文字全部不显示。
- 换 GFX 驱动 1.4.9/1.6.0、降 QSPI 到 20MHz、改 `0x3A=0x55`、canvas 都试过，仍反复。

## 三个根因

### 1. QSPI 数据线 D2/D3 顺序写反

```cpp
// 错误
new Arduino_ESP32QSPI(CS, SCLK, D0, D1, D3, D2)
// 正确（官方 HelloWorld 同款）
new Arduino_ESP32QSPI(CS, SCLK, D0, D1, D2, D3)
```

四线 QSPI 下 D2/D3 对调会让半个字节走错线，表现就是偏色/花屏/时好时坏。

### 2. SD 初始化抢走屏幕的 SPI2 总线（后修正：SD 实际是 SDMMC）

- `Arduino_ESP32QSPI` 内部用 `SPI2_HOST`（FSPI）。
- 原代码 `SD.begin(..., SPI, ...)` 用的全局 `SPI` 也是 `SPI2_HOST`。
- `SPI.begin(2,3,1,17)` 会把 SPI2 的 IOMUX 引脚重映射到 SD 的 1/2/3/17，屏幕随即失去总线。
- 但看官方 `07_LVGL_SD_Test` 和 `pin_config.h`：这块板的 SD 走 **SDMMC 1-bit**（CLK=2、CMD=1、D0=3、CS=17），不是 SPI；继续用 SPI 版 SD 本身也挂不上。

**修复**：改用 `SD_MMC`，与 QSPI 的 SPI2 主机彻底分开。

```cpp
#include <SD_MMC.h>
...
SD_MMC.setPins(PIN_SD_SCLK, PIN_SD_MOSI, PIN_SD_MISO); // 2,1,3
SD_MMC.begin("/sdcard", true, false, 5);                // 1-bit
```

这也解释了“官方 HelloWorld 正常”：它从不初始化 SD。

### 3. CO5300 的局部填充不可靠，必须整帧一次 blit

原代码的 `bufFill/bufRect/bufGlyph` 直接调 `gfx->fillRect/drawRect/drawBitmap`，属于局部写。CO5300 QSPI 上这种碎片写会丢命令/错位，表现为只有部分形状、文字全没。

**修复**：所有绘制先写 PSRAM `canvas`，最后一次性 `draw16bitRGBBitmap`。

```cpp
// bufFill/bufRect/bufPixel/bufGlyph 全部写 canvas[...]
// drawUi() 末尾：
gfx->draw16bitRGBBitmap(0, 0, canvas, SCREEN_W, SCREEN_H);
```

同时 `drawUi()` 改为只在 `pageDirty` 时重绘，避免每 5ms 整屏刷。

## 双槽烧录

该板 OTA 分区 app0=0x10000、app1=0x410000，实际可能从 app1 启动。只烧 app0 会出现“烧了没变化”。两个都写：

```powershell
esptool.py --chip esp32s3 -p COM3 -b 921600 write_flash `
  0x10000 .pio\build\esp32-s3-devkitc-1\firmware.bin `
  0x410000 .pio\build\esp32-s3-devkitc-1\firmware.bin
```

## 验证

串口：

```text
[watch] boot
[watch] display ready
[watch] sd=ready
[watch] touch=ready
[watch] ble advertising
[watch] ready
```

屏幕应显示时间、日期、树脂/委托/事件卡、按住说话、右侧像素小人、底部页点。

## 仍未处理

- SD 初始化返回 `sdmmc_init_ocr: send_op_cond (1) returned 0x107`（超时=卡没响应）：已改用 `SD_MMC` 1-bit（CLK=2/CMD=1/D0=3），GPIO17 拉高/拉低都试过仍失败；下一步需确认卡在 PC 上可读、卡座接触，或换一张卡。
- 颜色已换成设计稿色板（深蓝黑卡 #12141E、蓝 #5B8CFF、粉 #FF6B81、文字 #F2F3FF）。
- 动态背景仍被 `if (false && bgReady...)` 关闭，确认 UI 稳定后再打开整帧 blit。
- 像素小人已嵌入 `chibi_data.h`（96×120，0xF81F 透明键），待上屏确认缩放/位置。
