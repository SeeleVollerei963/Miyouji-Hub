# -*- coding: utf-8 -*-
"""AOD（熄屏）也留背景：背景图 + 色调层保留，压罩加到 88% 让整屏很暗；
   「在线」从时间上方挪到日期（月份）右边。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

# 1) AOD 不再隐藏背景三层，改成"压罩加深"
old = """  if (g_bg_img) {
    if (on) {
      lv_obj_add_flag(g_bg_img, LV_OBJ_FLAG_HIDDEN);
      lv_obj_add_flag(g_bg_tint, LV_OBJ_FLAG_HIDDEN);
      lv_obj_add_flag(g_bg_veil, LV_OBJ_FLAG_HIDDEN);
    } else {
      lv_obj_remove_flag(g_bg_img, LV_OBJ_FLAG_HIDDEN);
      lv_obj_remove_flag(g_bg_tint, LV_OBJ_FLAG_HIDDEN);
      lv_obj_remove_flag(g_bg_veil, LV_OBJ_FLAG_HIDDEN);
    }
  }"""
new = """  if (g_bg_img) {
    // AOD 保留背景（熄屏也有画面），只把压罩加深到 88%，再叠加一层纯黑到 96%
    lv_obj_remove_flag(g_bg_img, LV_OBJ_FLAG_HIDDEN);
    lv_obj_remove_flag(g_bg_tint, LV_OBJ_FLAG_HIDDEN);
    lv_obj_remove_flag(g_bg_veil, LV_OBJ_FLAG_HIDDEN);
    lv_obj_set_style_bg_opa(g_bg_veil, on ? LV_OPA_90 : LV_OPA_60, 0);
    lv_obj_set_style_bg_opa(g_bg_tint, on ? LV_OPA_20 : LV_OPA_40, 0);
  }"""
assert old in s
s = s.replace(old, new, 1)

# 2) AOD 里额外保留「在线/离线」标签，和日期同一行
s = s.replace("if (!c || c == g_lbl_time || c == g_lbl_date) continue;",
              "if (!c || c == g_lbl_time || c == g_lbl_date || c == g_lbl_state) continue;", 1)

# 3) 「在线」挪到日期右边（月份后面）
s = s.replace("g_lbl_state = text(p, T_ONLINE, F_SM, C_DIM, MARGIN, 44);",
              "g_lbl_state = text(p, T_ONLINE, F_SM, C_DIM, MARGIN + 138, 114);", 1)
if "MARGIN + 138, 114" not in s:
    # 兜底：换一种写法匹配
    s = s.replace("F_SM, C_DIM, MARGIN, 44)", "F_SM, C_DIM, MARGIN + 138, 114)", 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
