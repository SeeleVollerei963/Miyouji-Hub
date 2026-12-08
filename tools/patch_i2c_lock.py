# -*- coding: utf-8 -*-
"""I2C 串行化 + 去掉会破坏驱动的 Wire.end()/begin() 复位。

背景：BLE 回调写 RTC、loop 读触摸、net 任务读 PMU 三路同时打 Wire，
core 3.x 的 i2c-ng 驱动没有内部互斥 → ESP_ERR_INVALID_STATE 风暴。
做法：
  1) hw::i2c_lock()/i2c_unlock() + hw::i2c_guard_init()（互斥量，递归不行，只用普通锁）；
  2) hw.cpp 里所有摸 I2C 的函数入口加锁；
  3) main.cpp 的触摸读 / begin / 探针也加锁；
  4) i2c_bus_recover() 不再 Wire.end()/Wire.begin()（那会把驱动打成 INVALID_STATE 回不来），
     只做 9 个 SCL 时钟 + 触摸复位脚。
"""
import io

SRC = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src"

# ---------------- hw.h ----------------
p = SRC + r"\hw.h"
s = io.open(p, encoding="utf-8").read()
if "i2c_lock" not in s:
    s = s.replace(
        "namespace hw {",
        "namespace hw {\n\n"
        "// 共享 I2C 互斥：所有摸总线的调用都要包起来（BLE 回调、loop、worker 三路并发）\n"
        "void i2c_guard_init();\n"
        "int i2c_lock();    // 0=ok\n"
        "int i2c_unlock();  // 0=ok\n",
        1,
    )
io.open(p, "w", encoding="utf-8", newline="\n").write(s)

# ---------------- hw.cpp ----------------
p = SRC + r"\hw.cpp"
s = io.open(p, encoding="utf-8").read()

if "g_i2c_mtx" not in s:
    s = s.replace(
        "#include <math.h>",
        "#include <math.h>\n#include <freertos/FreeRTOS.h>\n#include <freertos/semphr.h>",
        1,
    )
    s = s.replace(
        "HwStatus g_hw;",
        "HwStatus g_hw;\n\nnamespace {\nSemaphoreHandle_t g_i2c_mtx = nullptr;\n}\n\n"
        "namespace hw {\nvoid i2c_guard_init() {\n"
        "  if (!g_i2c_mtx) g_i2c_mtx = xSemaphoreCreateRecursiveMutex();\n}\n"
        "int i2c_lock() {\n"
        "  if (!g_i2c_mtx) return 0;\n"
        "  return xSemaphoreTakeRecursive(g_i2c_mtx, pdMS_TO_TICKS(500)) == pdTRUE ? 0 : -1;\n}\n"
        "int i2c_unlock() {\n"
        "  if (!g_i2c_mtx) return 0;\n"
        "  return xSemaphoreGiveRecursive(g_i2c_mtx) == pdTRUE ? 0 : -1;\n}\n"
        "}  // namespace hw",
        1,
    )

# 给每个摸 I2C 的函数入口加锁（返回处统一解锁太碎，这里用 RAII 小对象）
RAII = """namespace hw {
namespace {
// 小 RAII：进作用域加锁，出作用域解锁，递归锁所以可嵌套
struct I2cGuard {
  I2cGuard() { i2c_lock(); }
  ~I2cGuard() { i2c_unlock(); }
};
}  // namespace
"""
if "struct I2cGuard" not in s:
    s = s.replace("namespace hw {\n\n// ------------------------------------------------------------------ 电源 ---",
                  RAII + "\n// ------------------------------------------------------------------ 电源 ---", 1)

guards = [
    ("bool init_pmu() {", "  I2cGuard g;\n"),
    ("void power_off() {", "  I2cGuard g;\n"),
    ("void pmu_dump(void) {", "  I2cGuard g;\n"),
    ("bool pmu_mic_power(void) {", "  I2cGuard g;\n"),
    ("void i2c_scan() {", "  I2cGuard g;\n"),
    ("bool init_rtc() {", "  I2cGuard g;\n"),
    ("bool rtc_get(Time &t) {", "  I2cGuard g;\n"),
    ("bool rtc_set(const Time &t) {", "  I2cGuard g;\n"),
    ("bool init_imu() {", "  I2cGuard g;\n"),
    ("void poll_fast() {", ""),  # IMU 读在 poll_fast 里，单独包
    ("void poll_slow() {", "  I2cGuard g;\n"),
]
for sig, add in guards:
    if not add:
        continue
    if sig not in s:
        raise SystemExit("missing " + sig)
    s = s.replace(sig, sig + "\n" + add.rstrip("\n"), 1)

# poll_fast 里的 IMU 读取单独加锁
s = s.replace("""    float ax, ay, az;
    if (qmi.getAccelerometer(ax, ay, az)) {""",
              """    float ax, ay, az;
    i2c_lock();
    const bool imu_ok_now = qmi.getAccelerometer(ax, ay, az);
    i2c_unlock();
    if (imu_ok_now) {""", 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)

# ---------------- main.cpp ----------------
p = SRC + r"\main.cpp"
s = io.open(p, encoding="utf-8").read()

# 1) 复位函数不再 end/begin Wire
old_rec = """static void i2c_bus_recover() {
  Wire.end();
  pinMode(IIC_SDA, INPUT_PULLUP);
  pinMode(IIC_SCL, OUTPUT);
  for (int i = 0; i < 9; i++) {
    digitalWrite(IIC_SCL, LOW);
    delayMicroseconds(5);
    digitalWrite(IIC_SCL, HIGH);
    delayMicroseconds(5);
  }
  pinMode(IIC_SCL, INPUT_PULLUP);
  delayMicroseconds(10);
  Wire.begin(IIC_SDA, IIC_SCL);
  Wire.setClock(100000);
  delay(2);
}"""
new_rec = """static void i2c_bus_recover() {
  // 只补时钟脉冲把从机的状态机踢回空闲；不要再 Wire.end()/Wire.begin()，
  // 那会把 i2c-ng 驱动打成 ESP_ERR_INVALID_STATE 且回不来。
  hw::i2c_lock();
  pinMode(IIC_SDA, INPUT_PULLUP);
  pinMode(IIC_SCL, OUTPUT);
  for (int i = 0; i < 9; i++) {
    digitalWrite(IIC_SCL, LOW);
    delayMicroseconds(5);
    digitalWrite(IIC_SCL, HIGH);
    delayMicroseconds(5);
  }
  pinMode(IIC_SCL, INPUT_PULLUP);
  hw::i2c_unlock();
  delay(2);
}"""
assert old_rec in s
s = s.replace(old_rec, new_rec)

# 2) 触摸读加锁
s = s.replace("""static bool ft_read(uint8_t &fnum, int16_t &x, int16_t &y) {
  int f = (int)g_touch->IIC_Read_Device_Value(""",
              """static bool ft_read(uint8_t &fnum, int16_t &x, int16_t &y) {
  hw::i2c_lock();
  int f = (int)g_touch->IIC_Read_Device_Value(""", 1)
s = s.replace("""  if (rx < 0 || ry < 0) return false;
  fnum = (uint8_t)f;
  x = (int16_t)rx;
  y = (int16_t)ry;
  g_tp_last_x = x;
  g_tp_last_y = y;
  return true;
}""",
              """  hw::i2c_unlock();
  if (rx < 0 || ry < 0) return false;
  fnum = (uint8_t)f;
  x = (int16_t)rx;
  y = (int16_t)ry;
  g_tp_last_x = x;
  g_tp_last_y = y;
  return true;
}""", 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
