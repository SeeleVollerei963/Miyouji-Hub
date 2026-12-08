# -*- coding: utf-8 -*-
"""③ AOD 时卸载 SD 省电，唤醒时重新挂载（挂载失败自动重试一次）。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

if "sd_release()" in s:
    print("already")
else:
    helper = '''// ---------- SD 卡断电（AOD 省电） ----------
static bool g_sd_off = false;

static void sd_release() {
  if (g_sd_off) return;
  SD_MMC.end();
  g_sd_off = true;
  Serial.println("[sd] AOD 卸载 SD（省 10~20mA）");
}

static bool sd_restore() {
  if (!g_sd_off) return true;
  SD_MMC.setPins(SDMMC_CLK, SDMMC_CMD, SDMMC_DATA);
  if (!SD_MMC.begin("/sdcard", true, false, 20000)) {
    delay(120);
    if (!SD_MMC.begin("/sdcard", true, false, 20000)) {
      Serial.println("[sd] 重新挂载失败");
      return false;
    }
  }
  g_sd_off = false;
  Serial.printf("[sd] SD 重新挂载 %llu MB\\n", (unsigned long long)(SD_MMC.cardSize() / (1024ULL * 1024ULL)));
  return true;
}

'''
    anchor = "static void wake_screen() {"
    assert anchor in s
    s = s.replace(anchor, helper + anchor, 1)

    # enter_aod 末尾卸载
    a2 = "  ui::set_aod(true);\n}"
    assert a2 in s
    s = s.replace(a2, "  ui::set_aod(true);\n  sd_release();\n}", 1)

    # wake_screen 里恢复（在 set_aod(false) 之后最早的位置）
    a3 = "    net::set_low_power(false);      // 恢复 WiFi"
    assert a3 in s
    s = s.replace(a3, "    sd_restore();\n" + a3, 1)

    io.open(P, "w", encoding="utf-8", newline="\n").write(s)
    print("sd release/restore wired")
