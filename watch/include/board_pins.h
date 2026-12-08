// 板级引脚定义 —— Waveshare ESP32-S3-Touch-AMOLED-2.06
// 与厂商 examples/arduino/libraries/board_config/pin_config.h 一致，
// 这里自己维护一份，避免依赖 board_config 这个"只有头文件"的伪库。
#pragma once

// ---------- 显示 CO5300 410x502 QSPI ----------
#define LCD_SDIO0 4
#define LCD_SDIO1 5
#define LCD_SDIO2 6
#define LCD_SDIO3 7
#define LCD_SCLK 11
#define LCD_CS 12
#define LCD_RESET 8
#define LCD_TE 13
#define LCD_WIDTH 410
#define LCD_HEIGHT 502
#define LCD_COL_OFFSET1 22  // CO5300 关键偏移，少了会整屏右移

// ---------- I2C 总线（六个从机共用） ----------
#define IIC_SDA 15
#define IIC_SCL 14

// ---------- 触摸 FT3168 ----------
#define TP_INT 38
#define TP_RESET 9

// ---------- PMU AXP2101 ----------
#define PMU_I2C_ADDR 0x34

// ---------- IMU QMI8658C ----------
#define IMU_INT1 21

// ---------- RTC PCF85063 ----------
#define RTC_INT 39

// ---------- SD 卡（SPI 模式：CLK/CMD=SCK/MOSI，DATA=MISO，CS） ----------
const int SDMMC_CLK = 2;
const int SDMMC_CMD = 1;
const int SDMMC_DATA = 3;
const int SDMMC_CS = 17;

// ---------- 音频 ----------
#define AUDIO_MCLK 16
#define AUDIO_DOUT 40  // DSDIN：ESP32 -> ES8311
#define AUDIO_BCLK 41
#define AUDIO_LRCK 45
#define AUDIO_DIN 42   // ASDOUT：ES7210/ES8311 -> ESP32
#define AUDIO_PA_CTRL 46

// ---------- 按键 ----------
#define BTN_BOOT 0   // 低有效，启动脚
#define BTN_PWR 10   // 高有效，长按 6s 硬件关机

// ---------- 外接（方案预留，本固件不用） ----------
#define PIN_MOTOR 18
