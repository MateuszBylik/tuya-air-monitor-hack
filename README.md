# Hacking a Tuya air quality monitor

Reverse-engineering a cheap Tuya Wi-Fi "13-in-1" air quality monitor, with one goal: keep it
measuring, stop it talking to the cloud, and teach its screen to show my **geocaching** stats
(total finds, today's finds, the last cache and the current streak) next to the air readings.

This is a log of how far it got, including the dead ends.

![Board](photos/board-top-2.jpg)

## What's inside

An HDSC **HC32L130** Cortex-M0+ (64 KB flash, 8 KB RAM) runs everything. A Tuya **WBR3**
module is just a Wi-Fi bridge over UART; a 1 MB SPI flash holds the graphics; sensors are an
AHT20, a MemsFrontier laser PM sensor and a single MOS gas sensor. Details:
[docs/hardware.md](docs/hardware.md).

The first surprise: **the CO₂ reading is fake.** The CO₂ sensor header is not populated; the
"ppm" value sits around 400. HCHO and TVOC are both derived from the one gas sensor.

## Findings so far

- **PM sensor protocol** — sniffed with a USB-UART adapter: the MCU polls once a second with the
  Cubic PM1006 command `11 02 0B 01 E1`; the sensor replies with a 19-byte frame (one byte shorter
  than the documented PM1006 one). [docs/protocols.md](docs/protocols.md)
- **Cloud link** — standard TuyaMCU at 115200 baud. The MCU reports the on-screen values as 11
  datapoints every 5 s and asks for the time twice a second; the module only answers with time and
  heartbeats. Full DP map in [docs/protocols.md](docs/protocols.md).
- **Graphics flash** — dumped in circuit with a CH341A (after a 3.3 V mod) and confirmed by three
  identical reads. It is a headerless pile of RGB565 bitmaps, including weather icons for a screen
  I have never seen the unit display. [docs/flash-and-tools.md](docs/flash-and-tools.md)
- **Display bus** — 8-bit 8080 parallel, ~1.4 MB/s, MIPI-DCS-style commands, data on `PA0…PA7`,
  `WR`/`DC`/`CS` on `PB1`/`PB2`/`PB13`. Mapped two lines at a time by hand-holding probes, then
  confirmed pin by pin with a multimeter. [docs/display.md](docs/display.md)

## Things that went wrong (and what they taught me)

- The cheap "24 MHz" logic analyser turned out not to contain the usual Cypress FX2 at all —
  an unmarked LQFP64 and a 25 MHz crystal — so the open-source firmware could not be loaded.
- The CH341A ships driving 5 V onto 3.3 V flash pins; fixed by re-powering the chip from its own
  3.3 V regulator.
- The first flash reads died half-way: the Wi-Fi module booting from the programmer's supply
  browned it out. Holding the module in reset through its EN pin fixed it.
- Trying to solder probe wires to 1 mm flex pads lifted a PCB trace; it is repaired with a strand of
  desoldering braid, and probing switched to pressing pins on by hand, two lines per capture.
- A wiring guess from a photo got eight data lines right and the chip-select wrong — the multimeter
  has the last word.

## Tools

| Script | What it does |
|---|---|
| [`tools/tuyamcu_decode.py`](tools/tuyamcu_decode.py) | Decodes raw TuyaMCU captures: DP reports, time sync, heartbeats |
| [`tools/pm1006_decode.py`](tools/pm1006_decode.py) | Decodes the PM sensor's replies, checks checksums |
| [`tools/capture_socket.py`](tools/capture_socket.py) | Drives the logic analyser software over its scripting socket |
| [`tools/line_activity.py`](tools/line_activity.py) | One-shot capture that classifies lines: strobe, DC, CS, data, static |
| [`tools/render_rgb565.py`](tools/render_rgb565.py) | Renders a slice of a flash dump at a given width, to find sprite sizes |

Raw UART captures to play with are in [`captures/`](captures).

```
$ tools/tuyamcu_decode.py captures/tuyamcu-mcu-to-wifi-115200.bin
v3 DP report: dp2(value)=224 dp109(value)=723 dp3(value)=64 dp4(value)=402 ... dp22(value)=67
```

## Plan

1. Read the HC32 firmware over SWD (if it is not read-protected) for the display init sequence,
   the sprite table and the rest of the pin map.
2. Write new HC32 firmware: same sensors, same screen, plus a geocaching page.
3. Flash ESPHome onto the WBR3: keep the TuyaMCU link (ESPHome speaks it natively), serve time,
   publish readings to Home Assistant locally and pass geocaching data down to the MCU.

## Status

Hardware and protocols mapped; firmware work starts as soon as I dig out an ST-Link.

The manufacturer's firmware and graphics dumps are not included.

## License

Code: MIT. Photos and documentation: CC BY 4.0.
