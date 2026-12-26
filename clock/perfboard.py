"""The control board of the clock, a 7 x 5 cm perfboard (24 x 18 holes, 2.54 mm): its parts, wires and pins.

Holes are (column, row), 0-based, seen from the component side: column 0 on the left, row 0 at the top
(the SuperMini's USB end). All wires lie on the solder side. Bare wires carry power; insulated wires carry
signals. `clock.perfboard_check.check` tests a layout against the wiring rules.

The guide, the board-map sticker and docs/perfboard/perfboard.png draw from this module.
"""
from __future__ import annotations

from dataclasses import dataclass

Hole = tuple[int, int]

COLS, ROWS = 24, 18
# the board outline and its mounting holes (66 x 44 mm apart), in hole units around the grid
OUTLINE = (-2.28, -1.34, 25.28, 18.34)
MOUNT_HOLES = ((-1.49, -0.16), (24.49, -0.16), (-1.49, 17.16), (24.49, 17.16))


@dataclass(frozen=True)
class Pin:
    name: str
    hole: Hole
    net: str | None          # None: must stay unconnected
    side: str = "r"          # where its label goes: l, r, u, d


@dataclass(frozen=True)
class Part:
    ref: str
    kind: str                # esp, dip14, resistor, elko, ceramic, button, terminal
    pins: tuple[Pin, ...]
    body: tuple[float, float, float, float]   # c0, r0, c1, r1 on the component side
    step: int                # the guide step that places it
    entry: str | None = None  # terminals: the edge their wire entry faces


@dataclass(frozen=True)
class Wire:
    pts: tuple[Hole, ...]
    net: str
    bare: bool
    step: int
    label: str = ""


# ---- part factories -------------------------------------------------------------------------------------

ESP_LEFT = ("IO5", "IO6", "IO7", "IO8", "IO9", "IO10", "IO20", "IO21")
ESP_RIGHT = ("5V", "GND", "3V3", "IO4", "IO3", "IO2", "IO1", "IO0")


def esp32c3_supermini(left_col: int, top_row: int, nets: dict[str, str | None], step: int) -> Part:
    """The SuperMini chip side up, USB to the top. Its labels are printed on the underside, so seen from
    above IO5..IO21 are on the LEFT and 5V, GND, 3V3, IO4..IO0 on the right, 6 holes apart."""
    pins = tuple(Pin(n, (left_col, top_row + i), nets.get(n), "r") for i, n in enumerate(ESP_LEFT))
    pins += tuple(Pin(n, (left_col + 6, top_row + i), nets.get(n), "l") for i, n in enumerate(ESP_RIGHT))
    return Part("U1", "esp", pins, (left_col - .55, top_row - 1.6, left_col + 6.55, top_row + 7.5), step)


AHCT125 = ("1OE", "1A", "1Y", "2OE", "2A", "2Y", "GND", "3Y", "3A", "3OE", "4Y", "4A", "4OE", "VCC")
_DIP = {"u": ((0, 1), (3, 0)), "d": ((0, -1), (-3, 0)), "l": ((1, 0), (0, -3)), "r": ((-1, 0), (0, 3))}


def dip14(ref: str, pin1: Hole, notch: str, nets: dict[int, str | None], step: int) -> Part:
    """A 74AHCT125 in a DIP-14 socket. `notch` is the side the notch faces; pins count anticlockwise
    from pin 1, seen from the component side, and are named "1 1OE" .. "14 VCC"."""
    (dc, dr), (xc, xr) = _DIP[notch]
    holes = {}
    for i in range(1, 8):
        holes[i] = (pin1[0] + (i - 1) * dc, pin1[1] + (i - 1) * dr)
        holes[15 - i] = (pin1[0] + xc + (i - 1) * dc, pin1[1] + xr + (i - 1) * dr)
    cs = [h[0] for h in holes.values()]
    rs = [h[1] for h in holes.values()]
    mc, mr = (min(cs) + max(cs)) / 2, (min(rs) + max(rs)) / 2
    long_c = dc != 0  # the pins run along a row
    body = (min(cs) - (.6 if long_c else .45), min(rs) - (.45 if long_c else .6),
            max(cs) + (.6 if long_c else .45), max(rs) + (.45 if long_c else .6))

    def side(h):
        if long_c:
            return "u" if h[1] < mr else "d"
        return "l" if h[0] < mc else "r"
    pins = tuple(Pin(f"{n} {AHCT125[n - 1]}", holes[n], nets.get(n), side(holes[n])) for n in range(1, 15))
    return Part(ref, "dip14", pins, body, step)


def terminal(ref: str, first: Hole, along: str, pitch: int, pins: list[tuple[str, str]], entry: str,
             step: int) -> Part:
    """A screw terminal: `pins` (label, net) run from `first` along a row ("r") or a column ("c"),
    `pitch` holes apart (1 for 2.54 mm, 2 for 5.08 mm). `entry` is the edge its wire entry faces."""
    dc, dr = (1, 0) if along == "r" else (0, 1)
    holes = [(first[0] + i * pitch * dc, first[1] + i * pitch * dr) for i in range(len(pins))]
    half = pitch / 2
    inside, out = (1.2, 1.3) if pitch == 1 else (1.4, 1.6)
    if along == "r":
        c0, c1 = holes[0][0] - half, holes[-1][0] + half
        r0, r1 = (first[1] - inside, first[1] + out) if entry == "d" else (first[1] - out, first[1] + inside)
    else:
        r0, r1 = holes[0][1] - half, holes[-1][1] + half
        c0, c1 = (first[0] - inside, first[0] + out) if entry == "r" else (first[0] - out, first[0] + inside)
    return Part(ref, "terminal", tuple(Pin(lab, h, net, entry) for (lab, net), h in zip(pins, holes)),
                (c0, r0, c1, r1), step, entry)
