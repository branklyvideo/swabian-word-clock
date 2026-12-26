"""Write the back cover's geometry into docs/cover/assembly.html (between the DATA markers).

Run from the repo root after changing the cover, the plate or the perfboard posts:
    .venv/Scripts/python docs/cover/cover_data.py
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # the repo root, for the clock package

from clock.backplate import KEYHOLE_D, KEYHOLE_SLOT_L, KEYHOLE_SLOT_W, KEYHOLES, USB_HOLES, plate_layout  # noqa: E402
from clock.case3d import USB_C  # noqa: E402
from clock.cover3d import (BACK_USB, BOSS_D, COVER_POSTS, FOOT_INSERTS, LEDGE_HOLES_X, LEDGE_T, LEDGE_X,  # noqa: E402
                           PERF_HOLES, PERF_POST_D, SOCKET_UP)
from clock.dims import DEFAULT as d  # noqa: E402
from clock.perfboard import PARTS as BOARD_PARTS  # noqa: E402

PAGE = Path(__file__).with_name("assembly.html")


def data() -> dict:
    lay = plate_layout()
    wires = lay.wires
    return {
        "outer": d.outer,
        "spacers": [list(p) for p in COVER_POSTS],
        "keyholes": [list(p) for p in KEYHOLES], "key": [KEYHOLE_D, KEYHOLE_SLOT_W, KEYHOLE_SLOT_L],
        "usb": [BACK_USB[0], BACK_USB[1], USB_C[1], USB_C[2]],
        "ledge": [LEDGE_X[0], BACK_USB[1] + SOCKET_UP, LEDGE_X[1], BACK_USB[1] + SOCKET_UP + LEDGE_T],
        "ledge_holes": list(LEDGE_HOLES_X),
        "bosses": [list(p) for p in FOOT_INSERTS], "boss_d": BOSS_D,
        "perf": [list(p) for p in PERF_HOLES], "post_d": PERF_POST_D,
        # where the cables go, on the LED plate and in the case (face coordinates)
        "row1_hole": list(wires[0][:2]), "runner_holes": [list(wires[-2][:2]), list(wires[-1][:2])],
        "dcf": [128.0, 218.0, 14.0], "bh1750_x": 260.0, "bottom_usb": [175.0, 342.0],
        "plate_usb_holes": [list(p) for p in USB_HOLES],
        # the perfboard's parts (hole units, component side) and the centre of each terminal's pins
        "board": {"parts": [[p.ref, p.kind, *p.body] for p in BOARD_PARTS],
                  "terminals": {p.ref: [sum(q.hole[0] for q in p.pins) / len(p.pins),
                                        sum(q.hole[1] for q in p.pins) / len(p.pins)]
                                for p in BOARD_PARTS if p.kind == "terminal"}},
    }


def main() -> None:
    text = PAGE.read_text(encoding="utf-8")
    blob = json.dumps(data(), separators=(",", ":"))
    new, n = re.subn(r"(/\*DATA\*/).*?(/\*END\*/)", lambda mt: mt.group(1) + blob + mt.group(2), text, flags=re.S)
    assert n == 1, "DATA markers not found"
    PAGE.write_text(new, encoding="utf-8", newline="\n")
    print(f"wrote {len(blob)} bytes of cover data into {PAGE}")


if __name__ == "__main__":
    main()
