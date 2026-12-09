# Display interface

The panel's 24-pin flex is soldered straight to the board. Pins 7–19 each have a via; pins 1–6 and
20–24 are wide power / backlight traces.

![Vias above the flex pins](../photos/display-ribbon-vias.jpg)

The vias and the flex pads are too small to solder probe wires to (one attempt lifted a trace, repaired
with a strand of desoldering braid — the screen still works). Instead each line was probed by pressing
a header pin onto the pad, two lines at a time, with [`tools/line_activity.py`](../tools/line_activity.py)
capturing 2 s at 24 MHz.

## Results

| Flex pin | Behaviour | Signal | HC32 pin |
|---|---|---|---|
| 7 | high, short low bursts every ~0.5 s | **CS** | 26 PB13 |
| 8 | always high | RD / RESET (tied high) | 21 PB10 |
| 9 | drops in **triplets** just before each burst | **DC** | 20 PB02 |
| 10 | ~20 000 pulses / 2 s, low for 250–540 ns, one per ~0.7 µs | **WR** | 19 PB01 |
| 11 | always high | RD / RESET (tied high) | 18 PB00 |
| 12…19 | toggle with WR, idle low | **D7…D0** | 17…10 PA07…PA00 |

So it is an **8-bit 8080 parallel bus**, ~1.4 MB/s, with the data bus on eight consecutive bits of
port A — one register write per byte. The DC triplets are the classic MIPI-DCS window setup
(`0x2A` column, `0x2B` page, `0x2C` memory write) followed by pixel data, as on ILI9341/ST7789-class
controllers. The exact controller and its init sequence are not known yet.

The screen redraws every ~0.5 s, alternating a ~1 100-byte burst and an 8–10 kB burst.

The HC32 pin numbers were measured with a multimeter (flex pad ↔ MCU leg), after a first guess
from the photo — the traces run as a neat parallel bus, which got the data lines right but not CS.
