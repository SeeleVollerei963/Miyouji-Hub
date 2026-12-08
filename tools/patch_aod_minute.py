# -*- coding: utf-8 -*-
"""① AOD 分钟级重绘：灭屏时只有"分钟变了"才 tick+重绘+blit。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

start = s.find("  // 亮屏 30fps；AOD 降到 2fps")
end = s.find("  // 自检页 5 秒后自动收起")
assert start > 0 and end > start, (start, end)

new = '''  // 亮屏 60fps；AOD 只在"分钟变了"才重绘一次（分钟级刷新，屏上只有时间会变）
  powerlog::tick();
  ab_tick();

  static int last_min = -1;
  const bool awake = g_hw.screen_on;
  const uint32_t ui_period = awake ? 16 : 1000;
  if (now - last_ui >= ui_period) {
    last_ui = now;

    bool render_now = awake;
    if (!awake) {
      const int mn = ui::m.time.minute + ui::m.time.hour * 60;
      if (mn != last_min) {
        last_min = mn;
        render_now = true;
      }
    }

    if (render_now) {
      ui::tick();
      {
        uint16_t *fb = nullptr;
        if (!awake && ui::m.aod) {
          // AOD 不换图（冻结在进入 AOD 的那一帧）
        } else if (bgplay::take_frame(&fb)) {
          ui::set_bg_frame(fb);
        }
      }
      lv_timer_handler();
      // 整帧 blit：只在整帧画完之后推一次，避免面板窗口错位
      if (g_fb) {
        g_gfx->draw16bitRGBBitmap(0, 0, g_fb, LCD_WIDTH, LCD_HEIGHT);
        last_blit = now;
      }
    }
  }

  // 亮屏时两帧之间再补一次 blit（16ms 渲染、33ms 上屏，避免撕裂）
  if (awake && now - last_blit >= 33) {
    last_blit = now;
    g_gfx->draw16bitRGBBitmap(0, 0, g_fb, LCD_WIDTH, LCD_HEIGHT);
  }

'''
s = s[:start] + new + s[end:]
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("aod minute render ok")
