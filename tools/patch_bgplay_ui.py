# -*- coding: utf-8 -*-
"""修 bgplay 的跨线程问题：解码任务只写缓冲 + 置标志，换背景图放到 UI 线程做。"""
import io

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
H = ROOT + r"\watch\src\bgplay.h"
C = ROOT + r"\watch\src\bgplay.cpp"
M = ROOT + r"\watch\src\main.cpp"

h = io.open(H, encoding="utf-8").read()
h = h.replace("uint32_t frame_ms();   // 上一帧解码耗时",
              "uint32_t frame_ms();   // 上一帧解码耗时\n\n"
              "// 由 UI 线程调用：有新帧就拿到指针并返回 true（换背景图必须在 UI 线程做）\n"
              "bool take_frame(uint16_t **buf);")
io.open(H, "w", encoding="utf-8", newline="\n").write(h)

c = io.open(C, encoding="utf-8").read()
c = c.replace("volatile int g_fps = 0;", "volatile int g_fps = 0;\nvolatile bool g_new_frame = false;")
# 不再交换双缓冲，直接写 g_frame，交给 UI 线程换图
old_swap = """  // 换页：把刚解好的 buffer 交给 UI
  uint16_t *tmp = g_frame;
  g_frame = g_frame2;
  g_frame2 = tmp;
  ui::set_bg_frame(g_frame);
  return true;"""
new_swap = """  g_new_frame = true;   // 交给 UI 线程去 set_bg_frame
  return true;"""
assert old_swap in c
c = c.replace(old_swap, new_swap, 1)
c = c.replace("      g_frame2[dy * FB_W + dx] = src[x];", "      g_frame[dy * FB_W + dx] = src[x];")
c = c.replace("uint32_t frame_ms() { return g_last_ms; }",
              """uint32_t frame_ms() { return g_last_ms; }

bool take_frame(uint16_t **buf) {
  if (!g_new_frame || !g_frame) return false;
  g_new_frame = false;
  *buf = g_frame;
  return true;
}""")
io.open(C, "w", encoding="utf-8", newline="\n").write(c)

m = io.open(M, encoding="utf-8").read()
if "bgplay::take_frame" not in m:
    anchor = "  ui::tick();"
    assert anchor in m
    m = m.replace(anchor,
                  """  ui::tick();
  {
    uint16_t *fb = nullptr;
    if (!g_hw.screen_on && ui::m.aod) {
      // AOD 不换图（冻结在进入 AOD 的那一帧）
    } else if (bgplay::take_frame(&fb)) {
      ui::set_bg_frame(fb);
    }
  }""", 1)
io.open(M, "w", encoding="utf-8", newline="\n").write(m)
print("ok")
