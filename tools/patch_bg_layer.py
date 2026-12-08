# -*- coding: utf-8 -*-
"""加背景图层：整屏背景图（内嵌 RGB565）+ 30% 黑色压罩，AOD 时一起隐藏。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

# include
s = s.replace('#include "skins_data.h"', '#include "bg_default.h"\n#include "skins_data.h"', 1)

# 句柄
s = s.replace("lv_obj_t *g_scr = nullptr;",
              "lv_obj_t *g_scr = nullptr;\nlv_obj_t *g_bg_img = nullptr;   // 背景图层（内嵌树景第一帧）\nlv_obj_t *g_bg_veil = nullptr;  // 压罩，保证前景文字够对比", 1)

# init 里建图层（在建页面之前，天然在最底层）
old = """  for (int i = 0; i < PAGE_COUNT; i++) {
    g_page[i] = lv_obj_create(g_scr);"""
new = """  // 背景图层：整屏一张 RGB565，页面本身是透明的，直接叠在上面
  {
    static lv_image_dsc_t bgs;
    bgs.header.magic = LV_IMAGE_HEADER_MAGIC;
    bgs.header.cf = LV_COLOR_FORMAT_RGB565;
    bgs.header.w = BG_DEFAULT_W;
    bgs.header.h = BG_DEFAULT_H;
    bgs.header.stride = BG_DEFAULT_W * 2;
    bgs.data = BG_DEFAULT_RGB565;
    bgs.data_size = sizeof(BG_DEFAULT_RGB565);
    g_bg_img = lv_image_create(g_scr);
    lv_image_set_src(g_bg_img, &bgs);
    lv_obj_set_pos(g_bg_img, 0, 0);
    lv_obj_remove_flag(g_bg_img, LV_OBJ_FLAG_SCROLLABLE);

    g_bg_veil = lv_obj_create(g_scr);
    lv_obj_remove_style_all(g_bg_veil);
    lv_obj_set_pos(g_bg_veil, 0, 0);
    lv_obj_set_size(g_bg_veil, W, H);
    lv_obj_set_style_bg_color(g_bg_veil, lv_color_hex(0x000000), 0);
    lv_obj_set_style_bg_opa(g_bg_veil, LV_OPA_40, 0);
    lv_obj_remove_flag(g_bg_veil, LV_OBJ_FLAG_CLICKABLE);
  }

  for (int i = 0; i < PAGE_COUNT; i++) {
    g_page[i] = lv_obj_create(g_scr);"""
assert old in s
s = s.replace(old, new, 1)

# AOD 时隐藏背景，省电也防残影
s = s.replace("""  // AOD 只留时间/日期：其余子对象全部隐藏，压低 AMOLED 功耗
  if (!g_page[PAGE_FACE]) return;""",
              """  if (g_bg_img) {
    if (on) {
      lv_obj_add_flag(g_bg_img, LV_OBJ_FLAG_HIDDEN);
      lv_obj_add_flag(g_bg_veil, LV_OBJ_FLAG_HIDDEN);
    } else {
      lv_obj_remove_flag(g_bg_img, LV_OBJ_FLAG_HIDDEN);
      lv_obj_remove_flag(g_bg_veil, LV_OBJ_FLAG_HIDDEN);
    }
  }

  // AOD 只留时间/日期：其余子对象全部隐藏，压低 AMOLED 功耗
  if (!g_page[PAGE_FACE]) return;""", 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
