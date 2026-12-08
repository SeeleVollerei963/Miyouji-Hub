import pathlib

p = pathlib.Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp")
lines = p.read_text(encoding="utf-8", errors="replace").split("\n")

PATCH = {
    486: "  // 注意：分区渲染下不要再把区域对齐放大，否则可能超出 40 行绘制缓冲。",
    487: "  // 4) 触摸（芯片上电后第一拍可能还没准备好，像厂商例程那样重试几次）",
    488: "  hw::i2c_scan();",
    491: "      Serial.printf(\"[touch] FT3168 begin 第 %d 次失败\\n\", i + 1);",
    496: "    // ACTIVE 才是常规连续上报；MONITOR 是低功耗触发模式，不碰不报",
    501: "  // FT3168 在 400kHz 下偶发整串 NACK，降到 100kHz（每帧只读十来个字节，30Hz 够用）",
    502: "  Wire.setClock(100000);",
    508: "    Serial.println(\"[boot] FT3168 未响应，触摸不可用\");",
    521: "  // 分区渲染下必须整屏置脏一次，否则首帧只有局部被画过",
    522: "  lv_obj_invalidate(lv_screen_active());",
}

for ln in sorted(PATCH.keys(), reverse=True):
    idx = ln - 1
    print(f"{ln}: OLD {lines[idx][:60]!r}")
    lines[idx] = PATCH[ln]

p.write_text("\n".join(lines), encoding="utf-8")
print("patched")
