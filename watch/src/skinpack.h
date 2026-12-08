// SD 皮肤包：/skins/skin_pack.bin
// 格式（小端）："SKN1" | u8 ver | u8 skins | u8 exprs | u8 rsvd | u16 cw | u16 ch
//   每皮肤：char name[8] | u16 pal[16] | exprs × (cw*ch/2) 字节（4bpp，索引 0=透明）
// 存在时优先于固件内嵌的 skins_data.h；没有就是内嵌皮肤。
#pragma once
#include <stdint.h>

namespace skinpack {
bool load();                     // 从 SD 读包（失败返回 false，不影响内嵌皮肤）
bool ready();                    // 包已加载
int skin_count();
int expr_count();
int width();
int height();
const uint16_t *pal(int skin);   // 16 色 RGB565
const uint8_t *frame(int skin, int expr);  // 4bpp 索引
// 串口上传：把 length 字节写进 /skins/skin_pack.bin 并重新加载
bool save(const uint8_t *data, uint32_t length);
}  // namespace skinpack
