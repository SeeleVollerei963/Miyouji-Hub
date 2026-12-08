# -*- coding: utf-8 -*-
"""触摸手感修复：
1) ft_read 改成逐寄存器单字节读（burst 5 字节经常失败，单字节稳定）
2) 读失败且探针通时保持上一次按下状态，不要把 pressed_last 清掉（这就是"延迟大/不跟手"的来源）
"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

start = s.find("static bool ft_read(uint8_t &fnum, int16_t &x, int16_t &y) {")
assert start > 0
end = s.find("\n}\n", start) + 3

NEW = """static bool ft_read(uint8_t &fnum, int16_t &x, int16_t &y) {
  uint8_t b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0;
  if (!ft_rreg(0x02, b2)) return false;
  if ((b2 & 0x0F) == 0) {  // 没手指，不用再读坐标
    fnum = 0;
    x = g_tp_last_x;
    y = g_tp_last_y;
    return true;
  }
  if (!ft_rreg(0x03, b3) || !ft_rreg(0x04, b4)) return false;
  if (!ft_rreg(0x05, b5) || !ft_rreg(0x06, b6)) return false;
  fnum = b2 & 0x0F;
  x = (int16_t)(((b3 & 0x0F) << 8) | b4);
  y = (int16_t)(((b5 & 0x0F) << 8) | b6);
  g_tp_last_x = x;
  g_tp_last_y = y;
  return true;
}
"""
s = s[:start] + NEW + s[end:]

old_fail = """      fails = 0;
      data->point.x = last_x;
      data->point.y = last_y;
      data->state = LV_INDEV_STATE_REL;
      pressed_last = false;
      return;"""
new_fail = """      // 芯片只是这一拍没回数据：保持上一次的状态继续轮询，别把按压丢掉
      fails = 0;
      data->point.x = last_x;
      data->point.y = last_y;
      data->state = pressed_last ? LV_INDEV_STATE_PR : LV_INDEV_STATE_REL;
      return;"""
assert old_fail in s
s = s.replace(old_fail, new_fail)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
