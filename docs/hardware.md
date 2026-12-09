# Hardware

A cheap Tuya Wi-Fi "13-in-1" air quality monitor (sold as **2CO8**), board marked
**V2.3.8 2CO4/2CO8**, 2.8" 320×240 colour TFT, 18650 cell.

![Board, component side](../photos/board-top.jpg)

| Ref | Part | Role |
|---|---|---|
| — | **HDSC HC32L130J8TA** (Cortex-M0+, 64 KB flash, 8 KB RAM, LQFP48) | Runs everything: sensors, screen, buttons, talks to the Wi-Fi module |
| WBR3 | **Tuya WBR3** (Realtek RTL8720CF) | Only a Wi-Fi bridge to the Tuya cloud, TuyaMCU protocol over UART |
| U6 | **Zbit ZB25VQ80** 1 MB SPI NOR | Graphics (RGB565 bitmaps) |
| J4 "TEMP" | AHT20 on a cable | Temperature + humidity (I²C) |
| J8 "PM2.5" | **MemsFrontier** laser PM sensor | The only real particle measurement (UART, 9600) |
| U1 | MOS gas sensor (metal can) | One analogue "air dirtiness" reading |
| J7 "CO2" | **empty** 4-pin UART header | No CO₂ sensor is fitted |
| | 4056 charger, SW-520D tilt switch, buzzer, power button | Portrait = clock, landscape = measurements |

## What is real and what is not

| Shown on screen | Source |
|---|---|
| PM2.5 | PM sensor |
| Temperature, humidity | AHT20 |
| CO₂ | **Fake.** The CO₂ header is empty; the value hovers around 400 ppm |
| HCHO, TVOC | Derived from the single MOS gas sensor |
| PM1.0, PM10 | Not a fixed ratio of PM2.5 (25/18/32 once, 28/19/32 later); origin still unclear |

![PM sensor](../photos/pm-sensor.jpg)

## Useful test points

- Four oval pads next to J8: `PM-RX`, `PM-TX`, `5V`, `GND`. The labels are from the MCU's
  point of view: **PM-TX = MCU → sensor (3.2 V idle)**, **PM-RX = sensor → MCU (4.1 V idle — do not
  connect a 3.3 V-only input directly)**.
- WBR3 follows the ESP-12 footprint (antenna up, label facing you): right edge, top to bottom =
  pin 16 TXD, 15 RXD, 14…10, 9 GND. Left edge bottom = pin 8 VCC, left edge 3rd from top = pin 3 EN.
  Every right-edge pin has a square test pad next to it.
- **C8** sits on the HC32 RESETB line (pin 7). Shorting C8 holds the MCU in reset; afterwards the
  unit comes up "off" and needs a long press of the power button.
- SWD header on the back: SWDIO, SWCLK, GND, 3.3V.
- The 3.3 V rail is 3.3 V; the cell reads ~4.0 V.
