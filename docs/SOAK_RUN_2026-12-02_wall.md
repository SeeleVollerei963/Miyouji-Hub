# Offline 24h - wall charger run (2026-12-02)

## Why phone-side logging
Switching to a wall charger disconnects USB, so ADB and PC 5-minute sampling stop.
PC monitoring would create fake gaps. This run uses the phone-side SoakLog heartbeat
every 5 minutes as primary evidence, then pulls `soak.log` after reconnecting USB.

## State before switch
- Device: HUAWEI ANE-AL00 `8GP7N18627002566`
- App: `com.seele.agest` 1.00 / 1000, PID `17829`
- Airplane mode 1, WiFi 0, mobile data off; `ping 8.8.8.8` unreachable
- Previous USB-powered segment (01:53:38 to about 01:58) archived as:
  - `p0/soak/soak_phone.wallswitch-20261202-0200.csv`
  - `p0/soak/soak_monitor.wallswitch-20261202-0200.log`
- Phone `soak.log` truncated to 0 bytes; PC monitor stopped.

## Wall switch steps (handed to user)
1. Keep the app in foreground; screen is off.
2. Unplug from PC USB and plug into a 5V wall charger.
3. Do not touch the phone; keep airplane mode on.
4. After 24h, plug back into PC USB and notify the agent to pull logs.

## Baseline
- Use the first `charge power connected` event after the switch as wall baseline.
- If missing, use the first `snapshot heartbeat` after the switch and note it.

## Criteria
1. Effective wall-powered coverage >= 23.5h
2. Max heartbeat gap <= 15 min
3. No FATAL EXCEPTION / ANR
4. Only one `service create`; PID must not restart
5. Airplane mode kept for the whole run; bridge may stay offline
6. Battery must not reach 0; on wall power it should stay flat or rise

## Known limits
- `charge power connected` does not distinguish AC from USB; wall power is asserted by the user.
- If Huawei still freezes the app on wall power, heartbeat gaps expose it and the run fails.
- `soak.log` rotates at 2MB to `soak.log.1`; pull both files.
