#!/usr/bin/env python3
"""Decode a raw TuyaMCU UART capture (55 AA ver cmd len data checksum).

Usage: tuyamcu_decode.py capture.bin
"""
import sys
from collections import Counter

CMDS = {0x00: 'heartbeat', 0x01: 'product info', 0x02: 'working mode', 0x03: 'wifi status',
        0x06: 'set DP', 0x07: 'DP report', 0x08: 'query DP', 0x1C: 'local time'}
DP_TYPES = {0: 'raw', 1: 'bool', 2: 'value', 3: 'string', 4: 'enum', 5: 'bitmap'}


def frames(d):
    i = 0
    while (i := d.find(b'\x55\xaa', i)) >= 0 and i + 7 <= len(d):
        ln = int.from_bytes(d[i + 4:i + 6], 'big')
        end = i + 6 + ln
        if end >= len(d):
            break
        yield d[i + 2], d[i + 3], d[i + 6:end], (sum(d[i:end]) & 0xFF) == d[end]
        i = end + 1


def dps(data):
    j, out = 0, []
    while j + 4 <= len(data):
        dp, t, ln = data[j], data[j + 1], int.from_bytes(data[j + 2:j + 4], 'big')
        raw = data[j + 4:j + 4 + ln]
        out.append(f'dp{dp}({DP_TYPES.get(t, t)})=' + (str(int.from_bytes(raw, 'big')) if t in (1, 2, 4, 5) else raw.hex()))
        j += 4 + ln
    return ' '.join(out)


def main():
    seen = Counter()
    for ver, cmd, data, ok in frames(open(sys.argv[1], 'rb').read()):
        name = CMDS.get(cmd, f'0x{cmd:02x}')
        if cmd == 0x07 and ok:
            print(f'v{ver} {name}: {dps(data)}')
        elif cmd == 0x1C and len(data) == 8:
            v, y, mo, dd, h, mi, s, wd = data
            print(f'v{ver} {name}: valid={v} 20{y:02d}-{mo:02d}-{dd:02d} {h:02d}:{mi:02d}:{s:02d} weekday={wd}')
        else:
            seen[(ver, name, data.hex(), ok)] += 1
    for (ver, name, data, ok), n in seen.items():
        print(f'v{ver} {name} data=[{data}] checksum_ok={ok} x{n}')


if __name__ == '__main__':
    main()
