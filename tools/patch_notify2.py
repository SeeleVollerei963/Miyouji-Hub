# -*- coding: utf-8 -*-
"""通知提醒（按真实签名 push_event(text, kind) 重做）。"""

import io

SRC = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src"

p = SRC + r"\ui.cpp"
s = io.open(p, encoding="utf-8").read()

# 1) 未读角标对象 + 声明
if "g_unread_badge" not in s:
    old3 = "lv_obj_t *g_lbl_state = nullptr;"
    assert old3 in s, "lbl_state decl"
    s = s.replace(
        old3,
        old3 + "\nlv_obj_t *g_unread_badge = nullptr;\nlv_obj_t *g_unread_lbl = nullptr;",
        1,
    )

    old4 = "void refresh_face() {"
    assert old4 in s
    s = s.replace(
        old4,
        """void notify_refresh() {
  if (!g_unread_badge || !g_unread_lbl) return;
  if (m.unread == 0) {
    lv_obj_add_flag(g_unread_badge, LV_OBJ_FLAG_HIDDEN);
  } else {
    char b[8];
    snprintf(b, sizeof(b), "%u", (unsigned)m.unread);
    lv_label_set_text(g_unread_lbl, b);
    lv_obj_remove_flag(g_unread_badge, LV_OBJ_FLAG_HIDDEN);
  }
}

void refresh_face() {""",
        1,
    )

    old2 = "  // 底部语音按钮"
    assert old2 in s
    s = s.replace(
        old2,
        """  // 未读角标（事件卡右上角）
  g_unread_badge = box(p, MARGIN + 118, 326, 30, 20, 0xD0402A, LV_OPA_COVER, 10, 0xD0402A);
  lv_obj_add_flag(g_unread_badge, LV_OBJ_FLAG_HIDDEN);
  g_unread_lbl = text(g_unread_badge, "0", F_SM, C_TEXT, 0, 0);
  lv_obj_center(g_unread_lbl);

""" + old2,
        1,
    )

# 2) push_event 里置通知与未读
old5 = """  set_expr(EXPR_HAPPY);  // 有新事件：笑一下（2.5s 后自己回 idle）
}"""
assert old5 in s
s = s.replace(
    old5,
    """  set_expr(EXPR_HAPPY);  // 有新事件：笑一下（2.5s 后自己回 idle）

  // 通知：亮屏 + 提示音交给 main；这里只置标志与未读
  m.notify = true;
  snprintf(m.notify_text, sizeof(m.notify_text), "%s", text ? text : "");
  if (m.unread < 99) m.unread++;
  notify_refresh();
}""",
    1,
)

# 3) 打开事件页清零
if "m.unread = 0;" not in s:
    old6 = "  if (p == PAGE_SKIN) refresh_skins();"
    assert old6 in s
    s = s.replace(
        old6,
        """  if (p == PAGE_EVENT) {
    m.unread = 0;
    notify_refresh();
  }
""" + old6,
        1,
    )

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ui.cpp ok")

# ---------------- main.cpp ----------------
p = SRC + r"\main.cpp"
s = io.open(p, encoding="utf-8").read()
if "ui::m.notify" not in s:
    old7 = "  drain_msgs();"
    assert old7 in s
    s = s.replace(
        old7,
        """  if (ui::m.notify) {
    ui::m.notify = false;
    wake_screen();
    hw::play_tone(1500, 60);
    delay(60);
    hw::play_tone(1100, 90);
    ui::toast(ui::m.notify_text[0] ? ui::m.notify_text : "新通知");
  }

  drain_msgs();""",
        1,
    )
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("main.cpp ok")
