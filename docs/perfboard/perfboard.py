"""Draw the perfboard layout for the word clock's electronics (docs/perfboard/perfboard.png) from clock.perfboard.

Component side view. Thick pale lines are bare wire on the solder side (power), thin solid lines are insulated
wires, also on the solder side. Run from the repo root:
    .venv/Scripts/python docs/perfboard/perfboard.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # the repo root, for the clock package

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle, Wedge  # noqa: E402

from clock.perfboard import COLS, CROSSINGS, MOUNT_HOLES, OUTLINE, PARTS, ROWS, WIRES, firmware_pins  # noqa: E402

NET = {"5V": "#d7263d", "GND": "#1b1b1b", "3V3": "#f18f01", "LED": "#2e9e44", "LEDY": "#2e9e44", "DATA": "#2e9e44",
       "SDA": "#1f5fbf", "SCL": "#33b5e5", "DCF": "#c9a400", "BTN": "#8e44ad"}


def P(c, r):
    return (c, -r)


fig = plt.figure(figsize=(17, 10.5))
ax = fig.add_axes([0.02, 0.04, 0.64, 0.9])
ax.set_aspect("equal"); ax.axis("off")
ax.set_xlim(OUTLINE[0] - 0.6, OUTLINE[2] + 2.6); ax.set_ylim(-OUTLINE[3] - 1.4, -OUTLINE[1] + 2.4)

# board, holes, mounting holes, numbers
c0, r0, c1, r1 = OUTLINE
ax.add_patch(FancyBboxPatch((c0, -r1), c1 - c0, r1 - r0, boxstyle="round,pad=0,rounding_size=0.5",
                            fc="#c8a46a", ec="#8a6d3b", lw=1.5, zorder=0))
for mc, mr in MOUNT_HOLES:
    ax.add_patch(Circle(P(mc, mr), 0.45, fc="white", ec="#8a6d3b", lw=1.5, zorder=1))
for c in range(COLS):
    for r in range(ROWS):
        ax.add_patch(Circle(P(c, r), 0.17, fc="#e9d3a4", ec="#a8874f", lw=0.6, zorder=1))
for c in range(COLS):
    if c % 2 == 0 or c == COLS - 1:
        ax.text(c, -r0 + 0.55, str(c + 1), ha="center", fontsize=7, color="#7a6a4a")
for r in range(ROWS):
    if r % 2 == 0 or r == ROWS - 1:
        ax.text(c0 - 0.25, -r, str(r + 1), ha="right", va="center", fontsize=7, color="#7a6a4a")

# wires: bare under the parts' pads, insulated on top
for w in WIRES:
    xs, ys = zip(*[P(*h) for h in w.pts])
    if w.bare:
        ax.plot(xs, ys, color=NET[w.net], lw=7, alpha=0.35, solid_capstyle="round", solid_joinstyle="round",
                zorder=2)
for w in WIRES:
    if not w.bare:
        xs, ys = zip(*[P(*h) for h in w.pts])
        ax.plot(xs, ys, color=NET[w.net], lw=2.6, solid_capstyle="round", solid_joinstyle="round", zorder=6)
        for h in (w.pts[0], w.pts[-1]):
            ax.add_patch(Circle(P(*h), 0.2, fc=NET[w.net], ec="white", lw=0.8, zorder=7))
for h in CROSSINGS:
    ax.add_patch(Circle(P(*h), 0.42, fc="none", ec="#111", lw=1.6, ls="--", zorder=8))


def box(b, fc, ec="#222", alpha=0.8, z=3, rounding=0.25):
    bc0, br0, bc1, br1 = b
    ax.add_patch(FancyBboxPatch((bc0, -br1), bc1 - bc0, br1 - br0, boxstyle=f"round,pad=0.02,rounding_size={rounding}",
                                fc=fc, ec=ec, lw=1.2, alpha=alpha, zorder=z))


def label(x, y, t, size=9, color="white", weight="bold", z=4, **kw):
    ax.text(x, y, t, ha="center", va="center", fontsize=size, color=color, fontweight=weight, zorder=z, **kw)


def pad(p, color="#222", size=7.5, side=None):
    x, y = P(*p.hole)
    ax.add_patch(Circle((x, y), 0.26, fc="#d9d9d9", ec="#555", lw=1, zorder=5))
    if p.name:
        off = {"r": (0.45, 0, "left"), "l": (-0.45, 0, "right"), "d": (0, -0.75, "center"),
               "u": (0, 0.55, "center")}[side or p.side]
        ax.text(x + off[0], y + off[1], p.name, ha=off[2], va="center", fontsize=size, color=color, zorder=8,
                fontweight="bold")


for part in PARTS:
    bc0, br0, bc1, br1 = part.body
    cx, cy = (bc0 + bc1) / 2, -(br0 + br1) / 2
    if part.kind == "esp":
        box(part.body, "#2b2b2b")
        ax.add_patch(Rectangle((cx - 1.4, -br0 - 0.1), 2.8, 1.1, fc="#b0b0b0", ec="#555", zorder=4))
        label(cx, -br0 + 0.5, "USB-C", 7, "#222")
        label(cx, cy + 0.4, "ESP32-C3", 11)
        label(cx, cy - 0.4, "SuperMini, chip side up", 7.5, "#ddd", "normal")
        for p in part.pins:
            pad(p, "white", 7)
    elif part.kind == "dip14":
        box(part.body, "#262626")
        pins = {int(p.name.split()[0]): p for p in part.pins}
        nx, ny = [(a + b) / 2 for a, b in zip(P(*pins[1].hole), P(*pins[14].hole))]
        dx, dy = nx - cx, ny - cy
        if abs(dx) > abs(dy):   # notch on the left or right end
            ex = bc0 if dx < 0 else bc1
            ax.add_patch(Wedge((ex, cy), 0.45, -90 if dx < 0 else 90, 90 if dx < 0 else 270, fc="#c8a46a", zorder=4))
        else:
            ey = -br0 if dy > 0 else -br1
            ax.add_patch(Wedge((cx, ey), 0.45, 180 if dy > 0 else 0, 360 if dy > 0 else 180, fc="#c8a46a", zorder=4))
        label(cx, cy, "74AHCT125  (notch ◀)" if dx < 0 else "74AHCT125", 9)
        for p in part.pins:
            pad(p, "#1d1b18", 5.8)
    elif part.kind == "resistor":
        box(part.body, "#d9c27a", "#7a6420", 1, rounding=0.15)
        label(cx, cy + 0.65, f"{part.ref} 330 Ω", 8, "#222")
        for p in part.pins:
            pad(p)
    elif part.kind == "elko":
        rad = (bc1 - bc0) / 2
        ax.add_patch(Circle((cx, cy), rad, fc="#24396b", ec="#111", lw=1.2, zorder=3, alpha=0.9))
        minus = next(p for p in part.pins if p.net == "GND")
        mx, my = P(*minus.hole)
        ax.add_patch(Wedge((cx, cy), rad, 200 if my < cy else 20, 340 if my < cy else 160, fc="#9fb0d6", alpha=0.9,
                           zorder=3))
        label(cx + 1.0, cy, "C1\n1000µF", 7, "white")
        for p in part.pins:
            pad(p, "#111", 9)
    elif part.kind == "ceramic":
        box(part.body, "#e08a2c", "#7a4a10", 0.9, rounding=0.3)
        label(cx - 0.1, -br0 + 1.75, "C2 100 nF (optional)", 6.5, "#222")
        for p in part.pins:
            pad(p)
    elif part.kind == "button":
        box(part.body, "#444")
        ax.add_patch(Circle((cx, cy), 0.6, fc="#777", ec="#222", zorder=4))
        label(cx, cy - 1.75, "SW1 setup (optional)", 7.5, "#222")
        for p in part.pins:
            pad(p)
    elif part.kind == "terminal":
        box(part.body, "#2f7d5a", "#1d4f39", 0.75, rounding=0.15)
        for p in part.pins:   # the wire openings, on the edge the terminal faces
            c, r = p.hole
            ax.add_patch(Rectangle((bc1 - 0.2, -r - 0.25), 0.4, 0.5, fc="#111", zorder=4) if part.entry == "r" else
                         Rectangle((c - 0.25, -br1 - 0.2), 0.5, 0.4, fc="#111", zorder=4))
            pad(p, "#111", 7.5, "l" if part.entry == "r" else None)   # labels clear of the openings
        tx, ty = ((bc1 + 0.9, cy) if part.entry == "r" else (cx, -br1 - 0.9))
        label(tx, ty, part.ref, 11, "#111")

ax.text((c0 + c1) / 2, -r0 + 1.6, "Perfboard 7 × 5 cm (24 × 18 holes), component side", ha="center", fontsize=14,
        fontweight="bold")

# ---- legend / notes ----
io = {net: f"IO{gpio}" for gpio, net in ((firmware_pins()[k], n) for n, k in
                                         (("LED", "PIN_LED"), ("SDA", "PIN_SDA"), ("SCL", "PIN_SCL"),
                                          ("DCF", "PIN_DCF"), ("BTN", "PIN_BUTTON")))}
lx = fig.add_axes([0.665, 0.04, 0.33, 0.9]); lx.axis("off")
y = 0.98


def line(txt, size=10, bold=False, color="#111", dy=0.032):
    global y
    lx.text(0, y, txt, fontsize=size, fontweight="bold" if bold else "normal", color=color, va="top",
            transform=lx.transAxes)
    y -= dy


line("How to read it", 13, True, dy=0.04)
line("Thick pale lines: bare wire on the BACK (power).")
line("Thin solid lines: insulated wire, also on the BACK.")
line("Two bare wires never cross. Dashed ring: an insulated wire", dy=0.026)
line("hops over a bare one there.", dy=0.045)
for net, txt in (("5V", "5 V (from USB-C, via J1)"), ("GND", "GND"), ("3V3", "3.3 V (from the ESP32)"),
                 ("LED", f"LED data ({io['LED']})"), ("SDA", f"I²C SDA ({io['SDA']})"),
                 ("SCL", f"I²C SCL ({io['SCL']})"), ("DCF", f"DCF77 signal T ({io['DCF']})"),
                 ("BTN", f"setup button ({io['BTN']})")):
    lx.add_patch(Rectangle((0, y - 0.018), 0.05, 0.014, color=NET[net], transform=lx.transAxes))
    lx.text(0.07, y, txt, fontsize=10, va="top", transform=lx.transAxes)
    y -= 0.029
y -= 0.015
line("Screw terminals (J1 5.08 mm, the rest 2.54 mm)", 12, True, dy=0.038)
for t, d in (("J1", "5V · GND: both USB-C boards (each through its 1N5822)"),
             ("", "      and the LED runners; two wires per screw"),
             ("J2", "DATA · GND: LED strip, row 1 start"),
             ("J4", "DCF77 receiver"), ("J5", "BH1750 light sensor"), ("J6", "DS3231 clock module")):
    line(f"{t}{': ' if t else ''}{d}", 9.5, dy=0.029)
y -= 0.015
line("Notes", 12, True, dy=0.038)
for txt in (
    "• ESP32-C3 SuperMini, chip side up. Its pin labels are on the",
    "   underside: seen from above, IO5..IO21 are on the LEFT.",
    f"• LED data: {io['LED']} → 74AHCT125 gate 1 (1A in, 1Y out) → R1 330 Ω → J2.",
    "   1OE to GND switches gate 1 on. Unused gates: 2 to GND,",
    "   3 and 4 to 5 V (bare wire); their outputs stay free.",
    "• C1: 1000 µF, 10 V or more. Mind the polarity (stripe = −).",
    "• DCF77: VDD on 3.3 V only (not 5 V); P to GND = receiver on.",
    "• DS3231 (ZS-042) with a normal CR2032: remove the charging",
    "   resistor, or use a rechargeable LIR2032.",
    "• Tape over the always-on LEDs (ESP32, USB-C board, modules).",
    "• Don't plug the ESP32's own USB into a computer while USB-C",
    "   power is connected.",
):
    line(txt, 9.2, dy=0.026)

out = Path(__file__).with_suffix(".png")
fig.savefig(out, dpi=110)
print(out)
