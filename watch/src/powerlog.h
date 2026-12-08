#pragma once
// 功耗记录：AXP2101 没有电流 ADC（XPowersLib 里没有放电电流接口），
// 所以用"电量百分比 + 电池电压随时间下降"来反推平均电流，并记下当时的运行状态。
#include <Arduino.h>

namespace powerlog {

void begin();          // 挂载后调用，若 /power.csv 不存在会写表头
void tick();           // 每 30 秒记一行（状态变化时立即记）
void set_interval(uint32_t ms);
uint32_t interval();
uint32_t lines();      // 已记录行数
void dump(uint32_t max_lines = 200);  // 串口打印最近若干行
void clear();
void marker(const char *tag);
void flush();  // SD 恢复后立即补写环形缓冲

}  // namespace powerlog
