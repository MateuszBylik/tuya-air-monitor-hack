# Reading the graphics flash, and the tools that got us there

## The logic analyser that wasn't

The first cheap "24 MHz 8-channel" USB logic analyser refused the open-source `fx2lafw`
firmware (`LIBUSB_ERROR_PIPE` on the very first firmware-load request). Opening it showed why: an
unmarked LQFP64 chip with a 25 MHz crystal and no EEPROM — not the Cypress FX2 these clones
usually copy (FX2 comes in 56/100/128-pin packages and runs from 24 MHz).

![Inside the clone](../photos/analyzer-clone-inside.jpg)

It does work with older desktop capture software that exposes a scripting socket, so
[`tools/capture_socket.py`](../tools/capture_socket.py) lets the whole capture → export → analyse loop
run from a terminal. Sanity check: text sent from a USB-UART adapter was decoded back byte-for-byte.

## CH341A, 5 V → 3.3 V

The black CH341A programmer powers the flash with 3.3 V but drives the SPI lines at 5 V, which a
3.6 V-max part like the ZB25VQ80 should not see. The fix: lift CH341A pin 28 (VCC) off its 5 V pad
and wire it, together with pin 9 (V3), to the 3.3 V output of the on-board AMS1117.

![CH341A after the mod](../photos/ch341a-3v3-mod.jpg)

## Reading U6 in circuit

1. Battery unplugged, USB unplugged — the programmer powers the 3.3 V rail through the clip.
2. HC32 held in reset by shorting **C8**, so it does not fight over the SPI bus.
3. **WBR3 EN (pin 3) pulled to GND.** Without this the Wi-Fi module boots from the programmer's
   supply, its current spikes brown out the CH341A and the read dies half-way (the rest of the
   file comes back as `FF`).
4. `flashrom -p ch341a_spi -r dump.bin` — the chip is only detected through SFDP (1024 kB).
5. Read until three dumps are byte-identical. A slipping SOIC clip produced two more truncated reads
   before that.

The dump itself is the manufacturer's artwork and is not published here.

## What is in it

RGB565 big-endian bitmaps packed back to back with no headers, ~960 kB used, last 64 kB empty:
labels (CO2, PM2.5, HCHO, TVOC, HUMI, TEMP, units), thermometer and droplet icons, coloured gauge
arcs (green → red), several digit fonts (a big slanted 7-segment set is 52 px wide), weekday names
in several themes, "Stop Watch", and a set of weather icons.

[`tools/render_rgb565.py`](../tools/render_rgb565.py) renders any slice at a chosen width; the right
width makes sheared images snap upright. Heights and the sprite table live in the HC32 firmware.
