#!/usr/bin/env python3
"""Drive the analyser capture software's scripting socket (port 10429) from the command line.

Usage: capture_socket.py "command" ["command" ...]
Example:
  capture_socket.py "set_sample_rate, 24000000, 0" "set_num_samples, 2400000" "capture" \
    "export_data2, /tmp/out.csv, ALL_CHANNELS, ALL_TIME, CSV, HEADERS, COMMA, TIME_STAMP, SEPARATE, ROW_PER_CHANGE"
Enable the socket server first: Options -> Preferences -> Developer.
"""
import socket
import sys


def cmd(c, timeout=120):
    s = socket.create_connection(('127.0.0.1', 10429), timeout=timeout)
    s.sendall(c.encode() + b'\0')
    buf = b''
    while not buf.rstrip(b'\0\n ').endswith((b'ACK', b'NAK')):
        chunk = s.recv(4096)
        if not chunk:
            break
        buf += chunk
    s.close()
    return buf.decode(errors='replace').replace('\0', '\n').strip()


if __name__ == '__main__':
    for c in sys.argv[1:]:
        print('>', c, '=>', cmd(c))
