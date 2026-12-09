#!/usr/bin/env python3
"""Render part of a SPI-flash dump as RGB565 (big-endian) pixels, to hunt for sprite sizes.

Usage: render_rgb565.py dump.bin START_HEX END_HEX WIDTH out.png [columns]
A wrong WIDTH shows up as slanted, sheared images; the right one makes them snap upright.
"""
import sys

import numpy as np
from PIL import Image

dump, a, b, w, out = sys.argv[1], int(sys.argv[2], 16) // 2, int(sys.argv[3], 16) // 2, int(sys.argv[4]), sys.argv[5]
cols = int(sys.argv[6]) if len(sys.argv) > 6 else 1
px = np.frombuffer(open(dump, 'rb').read(), dtype='>u2')[a:b]
h = len(px) // w
px = px[:h * w].reshape(h, w).astype(np.uint32)
rgb = np.stack([((px >> 11) & 31) * 255 // 31, ((px >> 5) & 63) * 255 // 63, (px & 31) * 255 // 31], -1).astype(np.uint8)
ch = -(-h // cols)
rgb = np.concatenate([rgb, np.full((ch * cols - h, w, 3), 40, np.uint8)])
strips = [rgb[i * ch:(i + 1) * ch] for i in range(cols)]
sep = np.full((ch, 4, 3), (255, 0, 255), np.uint8)
Image.fromarray(np.concatenate(sum([[s, sep] for s in strips], [])[:-1], 1)).save(out)
