#!/usr/bin/env python3
"""Capture 2 s at 24 MHz and summarise what each probed line is doing.

Usage: line_activity.py OUT.csv label_CH1 [label_CH2 ...]
Prints, per line: number of edges, shortest pulse, duty cycle, activity window and the
longest idle gaps - enough to tell a WR strobe from DC, CS or a data line.
"""
import csv
import os
import subprocess
import sys

out, labels = os.path.abspath(sys.argv[1]), sys.argv[2:]
sock = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'capture_socket.py')
subprocess.run([sys.executable, sock, 'set_sample_rate, 24000000, 0', 'set_num_samples, 48000000', 'capture',
                f'export_data2, {out}, ALL_CHANNELS, ALL_TIME, CSV, HEADERS, COMMA, TIME_STAMP, SEPARATE, ROW_PER_CHANGE'],
               check=True, stdout=subprocess.DEVNULL)
rows = csv.reader(open(out))
next(rows)
prev, ev = None, {i: [] for i in range(len(labels))}
for r in rows:
    t, v = float(r[0]), [int(x) for x in r[1:1 + len(labels)]]
    for i, x in enumerate(v):
        if prev is None or prev[i] != x:
            ev[i].append((t, x))
    prev = v
T = 2.0
for i, name in enumerate(labels):
    e, n = ev[i], len(ev[i]) - 1
    if n <= 0:
        print(f'{name}: constant {e[0][1] if e else "?"}')
        continue
    widths = [(e[k + 1][0] - e[k][0], e[k][1]) for k in range(n)]
    high = sum(w for w, x in widths if x) + (T - e[-1][0]) * e[-1][1]
    gaps = sorted(w for w, _ in widths)[-3:]
    print(f'{name}: {n} edges, shortest pulse {min(w for w, _ in widths) * 1e9:.0f} ns, high {100 * high / T:.0f}% '
          f'of the time, active {e[1][0] * 1e3:.0f}-{e[-1][0] * 1e3:.0f} ms, longest gaps {[round(g * 1e3) for g in gaps]} ms')
