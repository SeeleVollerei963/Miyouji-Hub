import io
# 让 ble_test.py 支持直连 MAC（新增 --addr 参数 + 找不到名字时用已知 MAC 兜底）
p = r"tools/ble_test.py"
s = io.open(p, encoding="utf-8").read()
if "--addr" not in s:
    s = s.replace("async def main():", "KNOWN_MAC = \"44:BD:8D:78:77:11\"\n\n\nasync def main():")
    s = s.replace("""    dev = await BleakScanner.find_device_by_name(NAME, timeout=8)""",
"""    import sys
    if "--addr" in sys.argv:
        from bleak import BleakClient as _BC
        class _D:
            name = NAME
            address = KNOWN_MAC
        dev = _D()
    else:
        dev = await BleakScanner.find_device_by_name(NAME, timeout=8)""")
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ble_test --addr ok")
