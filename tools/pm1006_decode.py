#!/usr/bin/env python3
"""Decode a raw capture of the PM sensor's replies (Cubic PM1006-like protocol, 9600 8N1).

Request from the MCU: 11 02 0B 01 E1.
Reply seen on this unit: 16 11 0B + 15 data bytes + checksum = 19 bytes (the length byte 0x11 counts
the command, the data and the checksum; all bytes sum to 0). That is one byte shorter than the
20-byte frame documented for PM1006/Vindriktning, so the field meaning is not settled yet.
Usage: pm1006_decode.py replies.bin
"""
import sys

d = open(sys.argv[1], 'rb').read()
i = 0
while (i := d.find(b'\x16', i)) >= 0 and i + 2 < len(d) and d[i + 2] == 0x0B:
    f = d[i:i + 2 + d[i + 1]]
    if len(f) < 2 + d[i + 1]:
        break
    data = f[3:-1]
    fields = [int.from_bytes(data[k:k + 4], 'big') for k in range(0, len(data), 4)]
    print(f'{"ok " if sum(f) & 0xFF == 0 else "BAD"} len={len(f)} fields={fields}')
    i += len(f)
