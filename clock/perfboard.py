"""The control board of the clock, a 7 x 5 cm perfboard (24 x 18 holes, 2.54 mm): its parts, wires and pins.

Holes are (column, row), 0-based, seen from the component side: column 0 on the left, row 0 at the top
(the SuperMini's USB end). All wires lie on the solder side. Bare wires carry power; insulated wires carry
signals. `clock.perfboard_check.check` tests a layout against the wiring rules.

The guide, the board-map sticker and docs/perfboard/perfboard.png draw from this module.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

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


def _part(ref: str, kind: str, pins: list[tuple[str, Hole, str | None]], body, step: int, side: str = "u") -> Part:
    return Part(ref, kind, tuple(Pin(n, h, net, side) for n, h, net in pins), body, step)


# ---- the clock's board --------------------------------------------------------------------------------------
#
# Power: 5 V along row 0, GND along row 17, and a GND line under the level shifter (row 8) that joins J1's GND
# down column 23. Under the SuperMini the solder side is free between its pin columns: the ESP's GND and 3.3 V
# and the I2C lines leave their pins sideways there and run straight down to J6. J5 gets its I2C lines down the
# left edge. The LED data enters the level shifter between its pin rows and leaves it straight to R1 and J2.

PARTS: tuple[Part, ...] = (
    esp32c3_supermini(2, 3, {"5V": "5V", "GND": "GND", "3V3": "3V3", "IO4": "LED", "IO6": "SDA", "IO7": "SCL",
                             "IO0": "DCF", "IO1": "BTN"}, 3),
    dip14("U2", (11, 7), "l", {1: "GND", 2: "LED", 3: "LEDY", 4: "GND", 5: "GND", 6: None, 7: "GND",
                               8: None, 9: "5V", 10: "5V", 11: None, 12: "5V", 13: "5V", 14: "5V"}, 2),
    _part("C2", "ceramic", [("", (10, 4), "5V"), ("", (10, 7), "GND")], (9.6, 4.5, 10.4, 6.5), 2, "l"),
    _part("R1", "resistor", [("", (18, 6), "LEDY"), ("", (22, 6), "DATA")], (18.4, 5.65, 21.6, 6.35), 2),
    _part("SW1", "button", [("", (12, 11), "BTN"), ("", (14, 11), None), ("", (12, 13), None),
                            ("", (14, 13), "GND")], (11.8, 10.8, 14.2, 13.2), 2),
    _part("C1", "elko", [("+", (19, 0), "5V"), ("−", (19, 2), "GND")], (17.03, -0.97, 20.97, 2.97), 4, "l"),
    terminal("J1", (23, 2), "c", 2, [("5V", "5V"), ("GND", "GND")], "r", 4),
    terminal("J2", (22, 7), "c", 1, [("DATA", "DATA"), ("GND", "GND")], "r", 4),
    terminal("J5", (0, 16), "r", 1, [("SDA", "SDA"), ("SCL", "SCL"), ("GND", "GND"), ("VCC", "3V3")], "d", 4),
    terminal("J6", (4, 16), "r", 1, [("SCL", "SCL"), ("SDA", "SDA"), ("GND", "GND"), ("VCC", "3V3")], "d", 4),
    terminal("J4", (8, 16), "r", 1, [("VDD", "3V3"), ("G", "GND"), ("T", "DCF"), ("P", "GND")], "d", 4),
)


def _w(net: str, bare: bool, step: int, *pts: Hole, label: str = "") -> Wire:
    return Wire(tuple(pts), net, bare, step, label)


WIRES: tuple[Wire, ...] = (
    # step 5: power, bare wire
    _w("5V", True, 5, (8, 0), (23, 0), label="5 V"),
    _w("5V", True, 5, (8, 0), (8, 3)),                      # the ESP's 5V pin
    _w("5V", True, 5, (23, 0), (23, 2)),                    # J1 5V
    _w("GND", True, 5, (2, 17), (23, 17), label="GND"),
    _w("GND", True, 5, (23, 4), (23, 17)),                  # J1 GND, down the right edge
    _w("GND", True, 5, (10, 8), (23, 8)),                   # the GND line under the level shifter, J2 GND on it
    _w("GND", True, 5, (19, 2), (19, 4), (23, 4)),          # C1 −, straight to J1 GND
    _w("GND", True, 5, (8, 4), (6, 4), (6, 17)),            # the ESP's GND, under it, through J6 GND
    _w("GND", True, 5, (2, 16), (2, 17)),                   # J5 GND
    _w("GND", True, 5, (9, 16), (9, 17)),                   # J4 G
    _w("GND", True, 5, (11, 16), (11, 17)),                 # J4 P (receiver on)
    _w("GND", True, 5, (14, 13), (14, 17)),                 # SW1
    _w("3V3", True, 5, (8, 5), (7, 5), (7, 16), (8, 16), label="3.3 V"),   # J6 VCC, J4 VDD
    _w("3V3", False, 5, (7, 15), (3, 15), (3, 16), label="3.3 V to J5"),   # insulated: hops over the ESP's GND
    # step 6: level shifter power and tie-offs
    _w("5V", True, 6, (11, 0), (11, 4)),
    _w("5V", True, 6, (10, 4), (13, 4)),                    # C2, VCC (14), 4OE (13), 4A (12)
    _w("5V", True, 6, (15, 0), (15, 4), (16, 4)),           # 3OE (10), 3A (9)
    _w("GND", True, 6, (10, 7), (10, 8)),                   # C2
    _w("GND", True, 6, (11, 7), (11, 8)),                   # 1OE (1): gate 1 on
    _w("GND", True, 6, (14, 7), (14, 8)),                   # 2OE (4)
    _w("GND", True, 6, (15, 7), (15, 8)),                   # 2A (5)
    _w("GND", True, 6, (17, 7), (17, 8)),                   # GND (7)
    # step 7: LED data, insulated
    _w("LED", False, 7, (8, 6), (12, 6), (12, 7), label="LED data"),   # IO4 to 1A
    _w("LEDY", False, 7, (13, 7), (13, 6), (18, 6)),                   # 1Y to R1
    _w("DATA", False, 7, (22, 6), (22, 7)),                            # R1 to J2 DATA
    # step 8: sensors, DCF77, button
    _w("SDA", False, 8, (2, 4), (5, 4), (5, 16), label="SDA"),         # IO6 to J6
    _w("SCL", False, 8, (2, 5), (4, 5), (4, 16), label="SCL"),         # IO7 to J6
    _w("SDA", False, 8, (2, 4), (0, 4), (0, 16)),                      # IO6 to J5, down the left edge
    _w("SCL", False, 8, (2, 5), (1, 5), (1, 16)),                      # IO7 to J5
    _w("DCF", False, 8, (8, 10), (10, 10), (10, 16), label="DCF77 T"),  # IO0 to J4 T
    _w("BTN", False, 8, (8, 9), (12, 9), (12, 11), label="button"),    # IO1 to SW1
)

# insulated wires over bare ones of another net (see clock.perfboard_check.crossings)
CROSSINGS: tuple[Hole, ...] = ((6, 15),)   # J5's 3.3 V wire over the ESP's GND

AVOID_GPIO = frozenset({2, 5, 8, 9, 20, 21})   # strapping pins, the board LED, UART0, and IO5 (saw 5 V once)
SIGNALS = {"LED": "PIN_LED", "SDA": "PIN_SDA", "SCL": "PIN_SCL", "DCF": "PIN_DCF", "BTN": "PIN_BUTTON"}


def firmware_pins() -> dict[str, int]:
    """The firmware's pin constants, from the SuperMini pins that carry the signal nets."""
    esp = next(p for p in PARTS if p.kind == "esp")
    return {SIGNALS[p.net]: int(p.name[2:]) for p in esp.pins if p.net in SIGNALS}


def hole_name(h: Hole) -> str:
    return f"column {h[0] + 1}, row {h[1] + 1}"


def describe() -> str:
    """The board, 1-based as in the guide: every part's pins, then every wire."""
    out = []
    for part in PARTS:
        out.append(f"{part.ref} ({part.kind}, step {part.step})")
        for p in part.pins:
            out.append(f"  {part.ref} {p.name or '-'}: {hole_name(p.hole)}  [{p.net or 'unconnected'}]")
    for w in WIRES:
        pts = " -> ".join(hole_name(h) for h in w.pts)
        out.append(f"step {w.step} {'bare' if w.bare else 'insulated'} {w.net}: {pts}")
    return "\n".join(out)


# pages that draw the board from a copy of js_data() between /*BOARD*/ and /*END*/ (repo paths)
PAGES: tuple[Path, ...] = (Path("docs/perfboard/assembly.html"), Path("docs/sticker/perfboard-sticker.html"))
ROOT = Path(__file__).resolve().parents[1]


def js_data() -> dict:
    """The board as the pages draw it (plain lists, so it survives a JSON round trip)."""
    return {
        "parts": [{"ref": p.ref, "kind": p.kind, "body": list(p.body), "step": p.step, "entry": p.entry,
                   "pins": [[q.hole[0], q.hole[1], q.name, q.net, q.side] for q in p.pins]} for p in PARTS],
        "wires": [{"pts": [list(h) for h in w.pts], "net": w.net, "bare": w.bare, "step": w.step, "label": w.label}
                  for w in WIRES],
        "crossings": [list(h) for h in CROSSINGS],
        "pins": firmware_pins(),
    }


def write_pages() -> None:
    blob = json.dumps(js_data(), separators=(",", ":"), ensure_ascii=False)
    for page in PAGES:
        path = ROOT / page
        text = path.read_text(encoding="utf-8")
        new, n = re.subn(r"(/\*BOARD\*/).*?(/\*END\*/)", lambda m: m.group(1) + blob + m.group(2), text, flags=re.S)
        assert n == 1, f"{page}: expected one BOARD block, found {n}"
        path.write_text(new, encoding="utf-8", newline="\n")
        print(f"wrote {len(blob)} bytes of board data into {page}")


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["describe"]:
        print(describe())
    elif sys.argv[1:] == ["write"]:
        write_pages()
    else:
        sys.exit("usage: python -m clock.perfboard describe|write")
