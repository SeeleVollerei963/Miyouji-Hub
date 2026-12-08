# -*- coding: utf-8 -*-
"""通知提醒：事件到达 -> 亮屏 + 提示音 + 悬浮条 + 表盘未读角标。"""

import io

SRC = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src"

# ---------------- ui.h ----------------
p = SRC + r"\ui.h"
s = io.open(p, encoding="utf-8").read()
if "unread" not in s:
    old = "  bool alarm_fire = false;"
    assert old in s
    s = s.replace(
        old,
        old + "\n\n  // 通知\n  uint8_t unread = 0;\n  bool notify = false;\n  char notify_text[48] = {0};",
        1,
    )
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("ui.h ok")

# ---------------- ui.cpp ----------------
p = SRC + r"\ui.cpp"
s = io.open(p, encoding="utf-8").read()

# push_event：置通知 + 未读
old = "void push_event(const char *title, const char *text) {"
assert old in s
i = s.find(old)
j = s.find("\n}", i)
body = s[i:j]
if "notify = true" not in body:
    add = """
  m.notify = true;
  snprintf(m.notify_text, sizeof(m.notify_text), "%s", title ? title : "");
  if (m.unread < 99) m.unread++;
  notify_refresh();
"""
    s = s[:j] + add + s[j:]
    print("push_event ok")

# 未读角标（表盘事件卡右上角）
if "g_unread_badge" not in s:
    old2 = "  // 底部语音按钮"
    assert old2 in s
    s = s.replace(
        old2,
        """  // 未读角标（事件卡右上角）
  g_unread_badge = box(p, MARGIN + 120, 326, 30, 20, 0xD0402A, LV_OPA_COVER, 10, 0xD0402A);
  lv_obj_add_flag(g_unread_badge, LV_OBJ_FLAG_HIDDEN);
  g_unread_lbl = text(g_unread_badge, "0", F_SM, C_TEXT, 0, 0);
  lv_obj_center(g_unread_lbl);

""" + old2,
        1,
    )

    # 声明
    old3 = "static lv_obj_t *g_lbl_state = nullptr;"
    if old3 in s:
        s = s.replace(
            old3,
            old3 + "\nstatic lv_obj_t *g_unread_badge = nullptr;\nstatic lv_obj_t *g_unread_lbl = nullptr;",
            1,
        )

    # notify_refresh()：刷新角标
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
    print("badge ok")

# 打开事件页即清零
if "m.unread = 0;" not in s:
    old5 = "  if (p == PAGE_SKIN) refresh_skins();"
    assert old5 in s
    s = s.replace(
        old5,
        """  if (p == PAGE_EVENT) {
    m.unread = 0;
    notify_refresh();
  }
""" + old5,
        1,
    )

io.open(p, "w", encoding="utf-8", newline="\n").write(s)

# ---------------- main.cpp ----------------
p = SRC + r"\main.cpp"
s = io.open(p, encoding="utf-8").read()
if "notify" in s and "ui::m.notify" not in s:
    old6 = "  drain_msgs();"
    assert old6 in s
    s = s.replace(
        old6,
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
    print("main ok")
