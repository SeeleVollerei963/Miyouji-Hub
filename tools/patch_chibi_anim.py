# -*- coding: utf-8 -*-
"""给表盘加"活着"的动作：
   · 呼吸：每 620ms 让小人上下挪 1px
   · 眨眼：每 3.6~5s 切一次 EXPR_BLINK，140ms 后回 idle
   · 动作只在表盘页、非 AOD 时跑，省 CPU
"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

# 1) 动作状态
s = s.replace("uint32_t g_expr_until = 0;    // 临时表情到期时间（ms）",
              "uint32_t g_expr_until = 0;    // 临时表情到期时间（ms）\n"
              "uint32_t g_breath_next = 0;   // 下一次呼吸位移时间（ms）\n"
              "uint32_t g_blink_next = 0;    // 下一次眨眼时间（ms）\n"
              "uint32_t g_blink_until = 0;   // 眨眼结束时间（ms）\n"
              "int8_t g_breath_off = 0;      // 当前呼吸位移（0/1）", 1)

# 2) tick 里驱动
old = """  if (g_expr_until && (int32_t)(millis() - g_expr_until) >= 0) {"""
new = """  // --- 小人动作：呼吸 + 眨眼（只在表盘亮屏时跑） ---
  if (g_face_chibi.img && m.page == PAGE_FACE && !m.aod) {
    uint32_t now = millis();
    if ((int32_t)(now - g_breath_next) >= 0) {
      g_breath_off = g_breath_off ? 0 : 1;
      g_breath_next = now + 620;
      int h = g_face_chibi.h;
      lv_obj_set_y(g_face_chibi.img, 146 + (240 - h) / 2 + g_breath_off);
    }
    if (g_blink_until && (int32_t)(now - g_blink_until) >= 0) {
      g_blink_until = 0;
      set_expr(EXPR_IDLE);
    }
    if (!g_blink_until && (int32_t)(now - g_blink_next) >= 0) {
      if (m.expr == EXPR_IDLE) {
        set_expr(EXPR_BLINK);
        g_expr_until = 0;  // 眨眼自己管回归，别走 2.5s 的通用回退
        g_blink_until = now + 140;
      }
      g_blink_next = now + 3600 + (esp_random() % 1400);
    }
  }

  if (g_expr_until && (int32_t)(millis() - g_expr_until) >= 0) {"""
assert old in s
s = s.replace(old, new, 1)

# 3) set_page 切回表盘时重排一下呼吸基准
s = s.replace("""void set_page(int p) {
  if (p < 0 || p >= PAGE_COUNT) return;""",
              """void set_page(int p) {
  if (p < 0 || p >= PAGE_COUNT) return;
  g_breath_next = millis() + 400;
  g_blink_next = millis() + 2500;""", 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
