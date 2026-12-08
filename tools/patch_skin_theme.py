# -*- coding: utf-8 -*-
"""主题换肤（方案 2）：背景色调随皮肤走。
不复制 4 张 400KB 图（Flash 吃不消），而是在背景图与压罩之间加一层「皮肤色渐变」，
换皮肤时只改这一层的两个颜色 + 不透明度，肉眼就是四套完全不同的氛围。
"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

s = s.replace("lv_obj_t *g_bg_veil = nullptr;  // 压罩，保证前景文字够对比",
              "lv_obj_t *g_bg_veil = nullptr;  // 压罩，保证前景文字够对比\n"
              "lv_obj_t *g_bg_tint = nullptr;  // 皮肤色调层：换皮肤只改这层的颜色", 1)

old = """    g_bg_veil = lv_obj_create(g_scr);"""
new = """    // 皮肤色调层：上浓下淡的渐变，叠在背景图上（在压罩之下）
    g_bg_tint = lv_obj_create(g_scr);
    lv_obj_remove_style_all(g_bg_tint);
    lv_obj_set_pos(g_bg_tint, 0, 0);
    lv_obj_set_size(g_bg_tint, W, H);
    lv_obj_set_style_bg_opa(g_bg_tint, LV_OPA_50, 0);
    lv_obj_set_style_bg_color(g_bg_tint, lv_color_hex(ACCENT[0]), 0);
    lv_obj_set_style_bg_grad_color(g_bg_tint, lv_color_hex(0x000000), 0);
    lv_obj_set_style_bg_grad_dir(g_bg_tint, LV_GRAD_DIR_VER, 0);
    lv_obj_remove_flag(g_bg_tint, LV_OBJ_FLAG_CLICKABLE);

    g_bg_veil = lv_obj_create(g_scr);"""
assert old in s
s = s.replace(old, new, 1)

# 换皮肤时同步色调层
s = s.replace("""void refresh_accent() {
  if (g_face_frame) {""",
              """void refresh_accent() {
  if (g_bg_tint) {
    lv_obj_set_style_bg_color(g_bg_tint, lv_color_hex(accent()), 0);
    lv_obj_set_style_bg_grad_color(g_bg_tint, lv_color_hex(0x05040A), 0);
    // 四套皮肤给不同浓度：愈生佑翎最淡，死之律者最重
    static const lv_opa_t tint_opa[SKIN_COUNT] = {LV_OPA_40, LV_OPA_50, LV_OPA_70, LV_OPA_60};
    lv_obj_set_style_bg_opa(g_bg_tint, tint_opa[m.skin % SKIN_COUNT], 0);
  }
  if (g_face_frame) {""", 1)

# AOD 一起隐藏
s = s.replace("""      lv_obj_add_flag(g_bg_img, LV_OBJ_FLAG_HIDDEN);
      lv_obj_add_flag(g_bg_veil, LV_OBJ_FLAG_HIDDEN);""",
              """      lv_obj_add_flag(g_bg_img, LV_OBJ_FLAG_HIDDEN);
      lv_obj_add_flag(g_bg_tint, LV_OBJ_FLAG_HIDDEN);
      lv_obj_add_flag(g_bg_veil, LV_OBJ_FLAG_HIDDEN);""", 1)
s = s.replace("""      lv_obj_remove_flag(g_bg_img, LV_OBJ_FLAG_HIDDEN);
      lv_obj_remove_flag(g_bg_veil, LV_OBJ_FLAG_HIDDEN);""",
              """      lv_obj_remove_flag(g_bg_img, LV_OBJ_FLAG_HIDDEN);
      lv_obj_remove_flag(g_bg_tint, LV_OBJ_FLAG_HIDDEN);
      lv_obj_remove_flag(g_bg_veil, LV_OBJ_FLAG_HIDDEN);""", 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
