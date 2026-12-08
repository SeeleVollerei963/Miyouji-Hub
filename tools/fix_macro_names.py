import io
p = r"watch/src/ui.cpp"
s = io.open(p, encoding="utf-8").read()

# 用实际宏名替换我猜错的
s = s.replace('{T_BLE, T_WIFI, T_BRIGHT, T_STEPS, T_POWER_ROW, T_ABOUT, T_CLOSE}',
              '{T_BLE, T_WIFI, T_BRIGHTNESS, T_STEPS, T_POWER_ROW, T_ABOUT, T_CLOSE_ROW}')
s = s.replace('text(p, T_EVENT_PAGE, F_CN, C_TEXT, MARGIN + 6, 62);',
              'text(p, T_EVENTS, F_CN, C_TEXT, MARGIN + 6, 62);')
s = s.replace('text(p, T_LONG_PREVIEW, F_SM, C_SUB, W - MARGIN - 74, 64);',
              'text(p, T_LONG_PRESS, F_SM, C_SUB, W - MARGIN - 74, 64);')
s = s.replace('g_skin_lbl[i] = text(g_skin_card[i], SKIN_NAME[i], F_SM, C_SUB, 0, 70);',
              'g_skin_lbl[i] = text(g_skin_card[i], names_txt[i], F_SM, C_SUB, 0, 70);')
# toast label 句柄不存在 -> 用局部静态
s = s.replace('  g_toast_lbl = text(g_toast, "", F_SM, C_TEXT, 0, 9);',
              '  g_toast_lbl = text(g_toast, "", F_SM, C_TEXT, 15, 9);')
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("macro names fixed")
