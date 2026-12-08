import pathlib

p = pathlib.Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp")
lines = p.read_text(encoding="utf-8", errors="replace").split("\n")

BLOCK = """  // 注意：分区渲染下不要再把区域对齐放大，否则可能超出 40 行绘制缓冲。
  // 4) 触摸（芯片上电后第一拍可能还没准备好，像厂商例程那样重试几次）
  hw::i2c_scan();
  for (int i = 0; i < 5 && !g_hw.tp_ok; i++) {
    g_hw.tp_ok = g_touch->begin();
    if (!g_hw.tp_ok) {
      Serial.printf("[touch] FT3168 begin 第 %d 次失败\\n", i + 1);
      delay(150);
    }
  }
  if (g_hw.tp_ok) {
    // ACTIVE 才是常规连续上报；MONITOR 是低功耗触发模式，不碰不报
    g_touch->IIC_Write_Device_State(
        g_touch->Arduino_IIC_Touch::Device::TOUCH_POWER_MODE,
        g_touch->Arduino_IIC_Touch::Device_Mode::TOUCH_POWER_ACTIVE);
  }
  // FT3168 在 400kHz 下偶发整串 NACK，降到 100kHz（每帧只读十来个字节，30Hz 够用）
  Wire.setClock(100000);
  if (g_hw.tp_ok) {
    lv_indev_t *indev = lv_indev_create();
    lv_indev_set_type(indev, LV_INDEV_TYPE_POINTER);
    lv_indev_set_read_cb(indev, touch_read_cb);
    lv_indev_set_display(indev, disp);
  } else {
    Serial.println("[boot] FT3168 未响应，触摸不可用");
  }

  // 5) 其余外设
  hw::init_rtc();
  hw::init_imu();
  hw::init_sd();
  hw::init_audio();
  hw::init_buttons();

  // 6) UI
  ui::init();
  run_selftest(true);
  // 分区渲染下必须整屏置脏一次，否则首帧只有局部被画过
  lv_obj_invalidate(lv_screen_active());""".split("\n")

start, end = 485, 521  # 0-based, 覆盖 486..521 行
print("replacing", start + 1, "..", end)
lines[start:end] = BLOCK
p.write_text("\n".join(lines), encoding="utf-8")
print("done, lines:", len(lines))
