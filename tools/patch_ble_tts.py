import io
p = r"tools/ble_test.py"
s = io.open(p, encoding="utf-8").read()
if "--tts" not in s:
    s = s.replace('async def main(dur: float) -> None:',
                  'async def main(dur: float, tts: str = "") -> None:')
    s = s.replace('        await asyncio.sleep(dur)', '        if tts:\n'
                  '            payload = json.dumps({"t": "tts", "text": tts}, ensure_ascii=False) + "\\n"\n'
                  '            await cli.write_gatt_char(RX, payload.encode("utf-8"))\n'
                  '            print("[ble] 已下发 tts:", tts)\n'
                  '        await asyncio.sleep(dur)')
    s = s.replace('    dur = float(sys.argv[1]) if len(sys.argv) > 1 else 6',
                  '    dur = float(sys.argv[1]) if len(sys.argv) > 1 else 6\n'
                  '    tts = sys.argv[2] if len(sys.argv) > 2 else ""')
    s = s.replace('asyncio.run(main(dur))', 'asyncio.run(main(dur, tts))')
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ble_test --tts ready")
