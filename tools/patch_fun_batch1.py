# -*- coding: utf-8 -*-
"""功能三连（第一批）：
1) 点表盘小人 -> 随机动作 + 提示音
2) 左右翻页加滑动过渡动画
"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

# ---------- 1) 点小人：随机动作 ----------
if "act_random" not in s:
    old = "void build_face() {"
    assert old in s
    helper = """// 点小人：随机挑一个动作演一遍（动作会自己回到 idle）
static void act_random() {
  static const Expr pool[4] = {EXPR_HAPPY, EXPR_WAVE, EXPR_THINK, EXPR_BLINK};
  const Expr e = pool[esp_random() % 4];
  set_expr(e);
  ui_sound_tap();
}

void build_face() {"""
    s = s.replace(old, helper, 1)

# 在表盘人像容器上加点击
old2 = "  lv_obj_set_style_border_width(g_face_frame, 0, 0);"
if old2 in s and "act_random();" not in s.split("build_face")[1][:4000]:
    s = s.replace(
        old2,
        old2 + "\n  lv_obj_add_flag(g_face_frame, LV_OBJ_FLAG_CLICKABLE);\n"
        "  lv_obj_add_event_cb(\n"
        "      g_face_frame,\n"
        "      [](lv_event_t *) { act_random(); },\n"
        "      LV_EVENT_CLICKED, nullptr);",
        1,
    )

# 外部提供的提示音
if "void ui_sound_tap();" not in s:
    s = s.replace(
        "#include \"ui.h\"",
        "#include \"ui.h\"\n\n// 由 main.cpp 提供：点一下的提示音\nextern void ui_sound_tap();",
        1,
    )

# ---------- 2) 翻页过渡动画 ----------
old3 = """  m.page = p;
  for (int i = 0; i < PAGE_COUNT; i++) {"""
assert old3 in s
new3 = """  const int prev = m.page;
  m.page = p;
  for (int i = 0; i < PAGE_COUNT; i++) {"""
s = s.replace(old3, new3, 1)

old4 = """  if (p == PAGE_SKIN) refresh_skins();
}"""
assert old4 in s
new4 = """  // 滑入动画：从切换方向偏 28px 的位置滑进来，200ms 归位
  if (p != prev && g_anim_ok) {
    lv_obj_t *np = g_page[p];
    const int dir = (p == (prev + 1) % PAGE_COUNT) ? 1 : -1;
    lv_obj_set_style_translate_x(np, dir * 28, 0);
    lv_obj_set_style_opa(np, LV_OPA_40, 0);
    lv_anim_t a;
    lv_anim_init(&a);
    lv_anim_set_var(&a, np);
    lv_anim_set_time(&a, 200);
    lv_anim_set_exec_cb(&a, [](void *obj, int32_t v) {
      lv_obj_set_style_translate_x((lv_obj_t *)obj, v, 0);
    });
    lv_anim_set_values(&a, dir * 28, 0);
    lv_anim_start(&a);

    lv_anim_t b;
    lv_anim_init(&b);
    lv_anim_set_var(&b, np);
    lv_anim_set_time(&b, 200);
    lv_anim_set_exec_cb(&b, [](void *obj, int32_t v) {
      lv_obj_set_style_opa((lv_obj_t *)obj, (lv_opa_t)v, 0);
    });
    lv_anim_set_values(&b, LV_OPA_40, LV_OPA_COVER);
    lv_anim_start(&b);
  }

  if (p == PAGE_SKIN) refresh_skins();
}"""
s = s.replace(old4, new4, 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ui patched")

# main.cpp: 提供 ui_sound_tap
M = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
t = io.open(M, encoding="utf-8").read()
if "void ui_sound_tap()" not in t:
    anchor = "void setup() {"
    assert anchor in t
    t = t.replace(
        anchor,
        """void ui_sound_tap() { hw::play_tone(1180, 45); }

void setup() {""",
        1,
    )
    io.open(M, "w", encoding="utf-8", newline="\n").write(t)
    print("main patched")
