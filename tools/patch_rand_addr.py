import io
P = r"watch/src/link.cpp"
s = io.open(P, encoding="utf-8").read()
if "host/ble_hs.h" not in s:
    s = s.replace('#include "link.h"', '#include "link.h"\n#include <host/ble_hs.h>', 1)
old = '  NimBLEDevice::init("Seele-Watch");\n  NimBLEDevice::setMTU(247);'
new = ('  NimBLEDevice::init("Seele-Watch");\n'
       '  // 固定随机静态地址：Android 的配对/GATT 缓存按 MAC 记，换地址等于新设备\n'
       '  static const uint8_t rnd_addr[6] = {0xC4, 0x3B, 0x7E, 0x11, 0x5C, 0x8A};\n'
       '  ble_hs_id_set_rnd((uint8_t *)rnd_addr);\n'
       '  NimBLEDevice::setOwnAddrType(BLE_OWN_ADDR_RANDOM);\n'
       '  NimBLEDevice::setMTU(247);')
assert old in s
s = s.replace(old, new, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("random static addr set")
