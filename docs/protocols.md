# Protocols (sniffed with a USB-UART adapter, RX only)

Raw captures are in [`../captures`](../captures), decoders in [`../tools`](../tools).

## MCU ↔ PM sensor — 9600 8N1

Every second the MCU sends

```
11 02 0B 01 E1        "read measurement" (Cubic PM1006 command, checksum E1)
```

and the sensor answers with a **19-byte** frame:

```
16 11 0B | 00 00 00 0E | 00 00 00 12 | 00 00 00 00 | 00 00 00 | AE
header   |  field 0    |  field 1    |  field 2    |  field 3 | checksum (all bytes sum to 0)
```

- field 0: stable 14–15 — PM2.5 in µg/m³ if it follows PM1006
- field 1: jumps 8–30 from second to second (not PM1.0: it exceeds field 0)
- the rest: always 0

The documented PM1006 / IKEA Vindriktning reply is 20 bytes; this sensor's is one byte shorter.
The screen showed 25 µg/m³ a few minutes after the capture, so whether the MCU scales the value
is still open (needs both lines captured at once).

```
$ tools/pm1006_decode.py captures/pm-replies-sensor-to-mcu-9600.bin
ok  len=19 fields=[14, 18, 0, 0]
ok  len=19 fields=[15, 16, 0, 0]
```

## MCU ↔ WBR3 — TuyaMCU, 115200 8N1

WBR3 pin 15 (RXD) carries MCU → module, pin 16 (TXD) module → MCU.

MCU → module, every ~5 s, a status report (`0x07`):

| DP | Type | Example | Meaning |
|---|---|---|---|
| 1 | enum | 0 | overall air quality |
| 2 | value | 224 | temperature ×0.1 °C (22.4 °C) |
| 109 | value | 723 | the same temperature ×0.1 °F |
| 3 | value | 64 | humidity % |
| 4 | value | 402 | "CO₂" ppm (fake) |
| 5 | value | 3 | HCHO |
| 6 | value | 9 | TVOC |
| 7 | value | 28 | PM2.5 |
| 8 | value | 19 | PM1.0 |
| 9 | value | 32 | PM10 |
| 22 | value | 67 | battery % |

The MCU also asks for local time (`0x1C`, no payload) about twice a second. The module answers
every request with the time it got from the cloud:

```
55 AA 00 1C 00 08 | 01 1A 0C 09 12 2C 10 03 | A4
                    valid, 2026-12-09 18:44:16, weekday 3
```

The module sends nothing else apart from heartbeats — the app never pushes commands to the MCU.
Only the values shown on screen leave the device; there are no raw sensor readings in the reports.
