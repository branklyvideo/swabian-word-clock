"""Draw the perfboard layout for the word clock's electronics (docs/perfboard/perfboard.png).

Hole grid of a 5 x 7 cm board (24 x 18 holes, 2.54 mm). Thick translucent lines are bare
wire on the solder side (power buses), thin coloured curves are insulated wires, also on the solder side.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, PathPatch
from matplotlib.path import Path as MPath

COLS, ROWS = 24, 18
NET = {"5V": "#d7263d", "GND": "#1b1b1b", "3V3": "#f18f01", "DATA": "#2e9e44",
       "SDA": "#1f5fbf", "SCL": "#33b5e5", "DCF": "#c9a400", "BTN": "#8e44ad"}

def P(c, r):
    return (c, -r)

fig = plt.figure(figsize=(17, 10.5))
ax = fig.add_axes([0.02, 0.04, 0.64, 0.9])
ax.set_aspect("equal"); ax.axis("off")
ax.set_xlim(-2.2, COLS + 6.5); ax.set_ylim(-ROWS - 2.6, 3.2)

# board and holes
ax.add_patch(FancyBboxPatch((-0.9, -ROWS + 0.1), COLS + 0.8, ROWS + 0.8, boxstyle="round,pad=0.05,rounding_size=0.4",
                            fc="#c8a46a", ec="#8a6d3b", lw=1.5, zorder=0))
for c in range(COLS):
    for r in range(ROWS):
        ax.add_patch(Circle(P(c, r), 0.17, fc="#e9d3a4", ec="#a8874f", lw=0.6, zorder=1))

def bare(pts, net, lw=7):
    xs, ys = zip(*[P(*p) for p in pts])
    ax.plot(xs, ys, color=NET[net], lw=lw, alpha=0.35, solid_capstyle="round", zorder=2)

def jumper(a, b, net, bend=0.0):
    (x0, y0), (x1, y1) = P(*a), P(*b)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    cx, cy = mx - dy * bend, my + dx * bend
    path = MPath([(x0, y0), (cx, cy), (x1, y1)], [MPath.MOVETO, MPath.CURVE3, MPath.CURVE3])
    ax.add_patch(PathPatch(path, fc="none", ec=NET[net], lw=2.6, zorder=6, capstyle="round"))
    for x, y in ((x0, y0), (x1, y1)):
        ax.add_patch(Circle((x, y), 0.2, fc=NET[net], ec="white", lw=0.8, zorder=7))

def pin(c, r, label, side="r", color="#222", size=8):
    x, y = P(c, r)
    ax.add_patch(Circle((x, y), 0.26, fc="#d9d9d9", ec="#555", lw=1, zorder=5))
    off = {"r": (0.45, 0, "left"), "l": (-0.45, 0, "right"), "d": (0, -1.35, "center"), "u": (0, 0.5, "center")}[side]
    ax.text(x + off[0], y + off[1], label, ha=off[2], va="center", fontsize=size, color=color, zorder=8,
            fontweight="bold")

def part(c0, r0, c1, r1, label, fc, tc="white", sub=None):
    (x0, y0), (x1, y1) = P(c0, r0), P(c1, r1)
    ax.add_patch(FancyBboxPatch((x0, y1), x1 - x0, y0 - y1, boxstyle="round,pad=0.02,rounding_size=0.25",
                                fc=fc, ec="#222", lw=1.2, alpha=0.78, zorder=3))
    ax.text((x0 + x1) / 2, (y0 + y1) / 2 + (0.35 if sub else 0), label, ha="center", va="center",
            color=tc, fontsize=10, fontweight="bold", zorder=4)
    if sub:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 - 0.45, sub, ha="center", va="center", color=tc, fontsize=7.5, zorder=4)

# ---- bare power wires on the back (no two of them cross) ----
bare([(8, 0), (23, 0)], "5V")                          # 5V bus along the top, from the ESP's column
bare([(0, 17), (23, 17)], "GND")                       # GND bus along the bottom
bare([(2, 15), (13, 15)], "3V3")                       # 3V3 bus for the sensors
bare([(9, 5), (9, 15)], "3V3"); bare([(8, 5), (9, 5)], "3V3", 4)   # from the ESP's 3V3 pin, down column 10
bare([(8, 0), (8, 3)], "5V", 4)                        # ESP 5V pin
bare([(23, 0), (23, 9)], "5V"); bare([(22, 4), (23, 4)], "5V", 4); bare([(22, 9), (23, 9)], "5V", 4)
bare([(22, 0), (22, 1)], "5V", 4)
bare([(21, 2), (21, 17)], "GND"); bare([(21, 2), (22, 2)], "GND", 4); bare([(21, 5), (22, 5)], "GND", 4)
bare([(21, 8), (22, 8)], "GND", 4); bare([(19, 3), (21, 3)], "GND", 4)
bare([(19, 0), (19, 1)], "5V", 4)
bare([(15, 0), (15, 4)], "5V", 4)                      # 74AHCT125 VCC
bare([(11, 0), (11, 8)], "5V", 4)                      # unused gates 1 and 2: OE and A to 5V
for r in (4, 5, 7, 8):
    bare([(11, r), (12, r)], "5V", 3)
bare([(16, 0), (16, 9)], "5V", 4)                      # unused gate 3: OE and A to 5V
for r in (8, 9):
    bare([(15, r), (16, r)], "5V", 3)
for c in (2, 7, 13):
    bare([(c, 15), (c, 16)], "3V3", 4)
for c in (3, 8, 14, 16, 19):
    bare([(c, 16 if c != 19 else 14), (c, 17)], "GND", 4)

# ---- parts ----
part(1.45, 0.6, 8.55, 11.0, "ESP32-C3", "#2b2b2b", sub="SuperMini  (USB up)")
ax.add_patch(Rectangle((P(3.6, 0)[0], P(3.6, 0.6)[1] - 0.0), 2.8, 1.3, fc="#b0b0b0", ec="#555", zorder=4))
ax.text(P(5, 0)[0], P(5, 0.2)[1] + 0.35, "USB-C", ha="center", fontsize=7, zorder=5)
# chip side up: the SuperMini's labels are on its underside, so seen from above IO5..IO21 are on the left
for i, lab in enumerate(["IO5", "IO6", "IO7", "IO8", "IO9", "IO10", "IO20", "IO21"]):
    pin(2, 3 + i, lab, "r", color="white", size=7)
for i, lab in enumerate(["5V", "GND", "3V3", "IO4", "IO3", "IO2", "IO1", "IO0"]):
    pin(8, 3 + i, lab, "l", color="white", size=7)

part(12.35, 3.5, 14.65, 10.5, "74AHCT\n125", "#262626")
for i, lab in enumerate(["1OE", "1A", "1Y", "2OE", "2A", "2Y", "GND"]):
    pin(12, 4 + i, lab, "l", size=6.5)
for i, lab in enumerate(["VCC", "4OE", "4A", "4Y", "3OE", "3A", "3Y"]):
    pin(15, 4 + i, lab, "r", size=6.5)

ax.add_patch(Rectangle((P(17.4, 7)[0], P(17, 7.35)[1]), 2.2, 0.7, fc="#d9c27a", ec="#7a6420", zorder=3))
ax.text(P(18.5, 7)[0], P(18.5, 6.3)[1], "R1 330 Ω", ha="center", fontsize=8, zorder=4)
pin(17, 7, ""); pin(20, 7, "")

ax.add_patch(Circle(P(19, 2), 1.15, fc="#24396b", ec="#111", lw=1.2, zorder=3, alpha=0.9))
ax.text(*P(19, 2), "C1\n1000µF", ha="center", va="center", color="white", fontsize=7, zorder=4)
pin(19, 1, "+", "l"); pin(19, 3, "−", "l")

part(16.6, 11.6, 19.4, 14.4, "SW1", "#444", sub="setup")
for c, r in ((17, 12), (19, 12), (17, 14), (19, 14)):
    pin(c, r, "")

def conn(pins, title, dest, side):
    for (c, r, lab) in pins:
        pin(c, r, lab, side, size=7.5)
    cs = [p[0] for p in pins]; rs = [p[1] for p in pins]
    (x0, y0), (x1, y1) = P(min(cs) - 0.45, min(rs) - 0.45), P(max(cs) + 0.45, max(rs) + 0.45)
    ax.add_patch(Rectangle((x0, y1), x1 - x0, y0 - y1, fc="none", ec="#333", lw=1.6, ls="-", zorder=5))
    return title, dest

notes = []
notes.append(conn([(22, 1, "5V"), (22, 2, "GND")], "J1", "power in, from both USB-C boards, each through its own 1N5822 diode", "r"))
notes.append(conn([(22, 4, "5V"), (22, 5, "GND")], "J3", "5 V to the left power runner, GND to the right one (0.5 mm²)", "r"))
notes.append(conn([(22, 7, "DATA"), (22, 8, "GND"), (22, 9, "5V")], "J2", "LED strip, row 0 start (DIN, GND, 5V)", "r"))
notes.append(conn([(2, 16, "VCC"), (3, 16, "GND"), (4, 16, "SCL"), (5, 16, "SDA")], "J5", "BH1750 light sensor", "d"))
notes.append(conn([(7, 16, "VCC"), (8, 16, "GND"), (9, 16, "SCL"), (10, 16, "SDA")], "J6", "DS3231 clock module", "d"))
notes.append(conn([(13, 16, "VDD"), (14, 16, "G"), (15, 16, "T"), (16, 16, "P")], "J4", "DCF77 receiver", "d"))
for t, xy in (("J1", (22, 1)), ("J3", (22, 4)), ("J2", (22, 7))):
    ax.text(P(*xy)[0] + 2.4, P(*xy)[1] - 0.5 * (t != "J2") - 1.0 * (t == "J2"), t, fontsize=11, fontweight="bold")
for t, c in (("J5", 3.5), ("J6", 8.5), ("J4", 14.5)):
    ax.text(c, -ROWS - 1.7, t, ha="center", fontsize=11, fontweight="bold")

# ---- jumpers on top ----
jumper((2, 3), (15, 6), "DATA", bend=-0.12)            # IO5 -> 4A
jumper((15, 7), (17, 7), "DATA", bend=0.0)             # 4Y -> R1
jumper((20, 7), (22, 7), "DATA", bend=0.0)             # R1 -> J2 DATA
jumper((15, 5), (21, 6), "GND", bend=0.12)             # 4OE -> GND (output on)
jumper((12, 10), (12, 17), "GND", bend=0.08)           # 74AHCT125 GND
jumper((2, 4), (10, 16), "SDA", bend=-0.10)            # IO6 -> DS3231 SDA
jumper((10, 16), (5, 16), "SDA", bend=-0.22)            # -> BH1750 SDA
jumper((2, 5), (9, 16), "SCL", bend=-0.06)             # IO7 -> DS3231 SCL
jumper((9, 16), (4, 16), "SCL", bend=-0.36)             # -> BH1750 SCL
jumper((8, 7), (15, 16), "DCF", bend=0.10)             # IO3 -> DCF77 T
jumper((2, 8), (17, 12), "BTN", bend=0.12)             # IO10 -> button
jumper((8, 4), (7, 17), "GND", bend=0.06)              # ESP GND -> GND row (24 AWG)

ax.text(COLS / 2 - 1, 2.4, "Perfboard 5 × 7 cm (24 × 18 holes), component side", ha="center", fontsize=14,
        fontweight="bold")

# ---- legend / notes ----
lx = fig.add_axes([0.665, 0.04, 0.33, 0.9]); lx.axis("off")
y = 0.98
def line(txt, size=10, bold=False, color="#111", dy=0.032):
    global y
    lx.text(0, y, txt, fontsize=size, fontweight="bold" if bold else "normal", color=color, va="top",
            transform=lx.transAxes, wrap=True)
    y -= dy
line("How to read it", 13, True, dy=0.04)
line("Thick pale lines: bare wire on the BACK (power buses).")
line("Thin coloured curves: insulated wires, also on the BACK.")
line("A jumper may cross a bus; two bare wires never cross.", dy=0.045)
for net, txt in (("5V", "5 V (from USB-C)"), ("GND", "GND"), ("3V3", "3.3 V (from the ESP32)"),
                 ("DATA", "LED data"), ("SDA", "I²C SDA (IO6)"), ("SCL", "I²C SCL (IO7)"),
                 ("DCF", "DCF77 signal T (IO3)"), ("BTN", "setup button (IO10)")):
    lx.add_patch(Rectangle((0, y - 0.018), 0.05, 0.014, color=NET[net], transform=lx.transAxes))
    lx.text(0.07, y, txt, fontsize=10, va="top", transform=lx.transAxes)
    y -= 0.029
y -= 0.015
line("Connectors (JST-XH or pin headers)", 12, True, dy=0.038)
for t, d in sorted(notes):
    line(f"{t}: {d}", 9.5, dy=0.029)
y -= 0.015
line("Notes", 12, True, dy=0.038)
for txt in (
    "• ESP32-C3 SuperMini, chip side up. Its pin labels are on the",
    "   underside: seen from above, IO5..IO21 are on the LEFT.",
    "• LED data: IO5 → 74AHCT125 gate 4 (4A in, 4Y out) → R1 330 Ω → DIN.",
    "   4OE to GND switches that gate on. Unused gates 1–3:",
    "   their OE and A pins go to 5 V (bare wire), outputs stay free.",
    "• C1: 1000 µF, 10 V or more. Mind the polarity (stripe = −).",
    "• DCF77: VDD on 3.3 V only (not 5 V); P to GND = receiver on.",
    "   Twist the T and G wires together up to the module.",
    "• DS3231 (ZS-042) with a normal CR2032: remove the charging",
    "   resistor, or use a rechargeable LIR2032.",
    "• Tape over the always-on LEDs (ESP32, USB-C board, modules).",
    "• J3 and J2 carry the LED current: use thicker wire (0.5 mm²).",
    "• Don't plug the ESP32's own USB into a computer while USB-C",
    "   power is connected.",
):
    line(txt, 9.2, dy=0.026)

out = Path(__file__).with_suffix(".png")
fig.savefig(out, dpi=110)
print(out)
