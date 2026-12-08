# -*- coding: utf-8 -*-
"""读代码后修掉 4 个明确的缺陷（不改设计）：
1) push_event 只移位 2 格且上限 3，导致 5 行事件页永远只有 3 条；
2) strncpy 没补 NUL，超长文案会读出越界；
3) 表情（happy/blink/think）设上去后永不回落；
4) main.cpp 头行把 #include <Arduino.h> 吞进注释、标定 printf 丢了 `%`、文件尾重复声明。
"""
import io

SRC = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src"

# ---------------- ui.cpp ----------------
p = SRC + r"\ui.cpp"
s = io.open(p, encoding="utf-8").read()

# 1) + 2) 事件入栈：5 槽、补 NUL
old = """void push_event(const char *text, uint8_t kind) {
  for (int i = 2; i > 0; i--) m.events[i] = m.events[i - 1];
  strncpy(m.events[0].text, text, sizeof(m.events[0].text) - 1);
  m.events[0].kind = kind;
  m.events[0].ts = millis();
  if (m.event_count < 3) m.event_count++;"""
new = """void push_event(const char *text, uint8_t kind) {
  constexpr int N = (int)(sizeof(m.events) / sizeof(m.events[0]));
  for (int i = N - 1; i > 0; i--) m.events[i] = m.events[i - 1];
  snprintf(m.events[0].text, sizeof(m.events[0].text), "%s", text ? text : "");
  m.events[0].kind = kind;
  m.events[0].ts = millis();
  if (m.event_count < N) m.event_count++;"""
assert old in s
s = s.replace(old, new)

# 2b) 语音文案补 NUL
old2 = """  if (q) strncpy(m.voice_q, q, sizeof(m.voice_q) - 1);
  if (a) strncpy(m.voice_a, a, sizeof(m.voice_a) - 1);"""
new2 = """  if (q) snprintf(m.voice_q, sizeof(m.voice_q), "%s", q);
  if (a) snprintf(m.voice_a, sizeof(m.voice_a), "%s", a);"""
assert old2 in s
s = s.replace(old2, new2)

# 3) 表情自动回落
s = s.replace("uint32_t g_toast_until = 0;   // 悬浮窗到期时间（ms）",
              "uint32_t g_toast_until = 0;   // 悬浮窗到期时间（ms）\nuint32_t g_expr_until = 0;    // 临时表情到期时间（ms）")

old3 = """void set_expr(int e) {
  m.expr = e % EXPR_COUNT;
  chibi_decode(g_face_chibi, m.skin, m.expr);
}"""
new3 = """void set_expr(int e) {
  m.expr = e % EXPR_COUNT;
  // happy/blink/think 这类临时表情 2.5 秒后自己回 idle；listening 保持到松手
  if (m.expr == EXPR_IDLE || m.expr == EXPR_LISTEN) {
    g_expr_until = 0;
  } else {
    g_expr_until = millis() + 2500;
  }
  chibi_decode(g_face_chibi, m.skin, m.expr);
}"""
assert old3 in s
s = s.replace(old3, new3)

old4 = """  if (g_toast && g_toast_until && (int32_t)(lv_tick_get() - g_toast_until) >= 0) {"""
new4 = """  if (g_expr_until && (int32_t)(millis() - g_expr_until) >= 0) {
    g_expr_until = 0;
    set_expr(EXPR_IDLE);
  }
  if (g_toast && g_toast_until && (int32_t)(lv_tick_get() - g_toast_until) >= 0) {"""
assert old4 in s
s = s.replace(old4, new4)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)

# ---------------- main.cpp ----------------
q = SRC + r"\main.cpp"
m = io.open(q, encoding="utf-8").read()
lines = m.split("\n")

# 4a) 第一行注释吃掉 include：重写这一行
if lines[0].startswith("//") and "#include <Arduino.h>" in lines[0]:
    lines[0] = "// 希儿手表端主程序：显示 + 触摸 + LVGL + 硬件自检 + 按键/手势 → UI。\n#include <Arduino.h>"
m = "\n".join(lines)

# 4b) 标定 printf 的 `%` 在乱码事故里丢了
m = m.replace('Serial.printf("[cal] 涓嬩竴涓偣锛?s\\n", CAL_PROMPT[g_cal_step]);',
              'Serial.printf("[cal] 下一个点：%s\\n", CAL_PROMPT[g_cal_step]);')
m = m.replace('Serial.printf("[cal] 宸﹁竟 x鈮?d 鍙宠竟 x鈮?d\\n", l, r);',
              'Serial.printf("[cal] 左边 x≈%d 右边 x≈%d\\n", l, r);')
m = m.replace('Serial.printf("[cal] 涓婅竟 y鈮?d 涓嬭竟 y鈮?d\\n", t, b);',
              'Serial.printf("[cal] 上边 y≈%d 下边 y≈%d\\n", t, b);')
m = m.replace('Serial.printf("[cal] 缁撹锛歑 %s锛孻 %s\\n", r > l ? "姝ｅ悜(涓嶇敤缈?" : "闀滃儚(闇€瑕?409-x)",',
              'Serial.printf("[cal] 结论：X %s，Y %s\\n", r > l ? "正向(不用翻)" : "镜像(需要 409-x)",')
m = m.replace('                b > t ? "姝ｅ悜(涓嶇敤缈?" : "闀滃儚(闇€瑕?501-y)");',
              '                b > t ? "正向(不用翻)" : "镜像(需要 501-y)");')

# 4c) 文件尾重复声明
m = m.rstrip("\n")
while m.endswith("static void audio_selftest();"):
    m = m[: -len("static void audio_selftest();")].rstrip("\n")
m += "\n"

io.open(q, "w", encoding="utf-8", newline="\n").write(m)
print("ok")
