# -*- coding: utf-8 -*-
"""事件页空态也铺满 5 行，避免大片留白。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

old = """      } else {
        lv_obj_add_flag(g_event_card[i], LV_OBJ_FLAG_HIDDEN);
      }
    }
    return;"""

new = """      } else {
        lv_obj_remove_flag(g_event_card[i], LV_OBJ_FLAG_HIDDEN);
        lv_label_set_text(g_event_row[i], T_NO_MORE);
        lv_obj_set_style_text_color(g_event_row[i], lv_color_hex(C_DIM), 0);
        lv_obj_set_pos(g_event_row[i], 16, 20);
        lv_label_set_text(g_event_time[i], "");
      }
    }
    return;"""

assert old in s
s = s.replace(old, new, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
