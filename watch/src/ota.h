// 两段式 OTA：先下载到 SD 并校验，再由用户确认后才写 flash。
#pragma once
#include <stdint.h>

namespace ota {
// 下载 url 到 /ota/fw.bin；md5_expect 为空则只校验大小。返回是否成功。
bool download(const char *url, const char *md5_expect);
// 把 /ota/fw.bin 写进备用分区并重启；失败返回 false（不会重启）
bool flash_and_reboot();

uint32_t image_size();
const char *image_md5();
const char *image_path();
}  // namespace ota
