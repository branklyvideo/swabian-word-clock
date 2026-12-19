"""Write the LED plate's geometry into docs/ledplate/assembly.html (between the DATA markers).

Run from the repo root after changing the grid, the LEDs or the plate:
    .venv/Scripts/python docs/ledplate/plate_data.py
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # the repo root, for the clock package

from clock import layout as L  # noqa: E402
from clock.backplate import TIES, USB_HOLES, plate_layout
from clock.backplate3d import RUNNER_W, RUNNER_X, RUNNER_Y0
from clock.cover3d import COVER_POSTS
from clock.dims import DEFAULT as d, all_posts, dot_centers
from clock.leds import build_leds, led_map

PAGE = Path(__file__).with_name("assembly.html")


def data() -> dict:
    leds = build_leds()
    m = led_map(leds)
    lay = plate_layout()
    letters = [""] * L.ROWS
    for c in sorted(L.cells(), key=lambda c: (c.row, c.col)):
        letters[c.row] += c.char[-1]
    rows = []
    for r in m["rows"]:
        rl = [l for l in leds if l.row == r["row"]]
        rows.append({"n": r["row"] + 1, "y": d.row_center_y(r["row"]), "x0": round(r["strip_start_x"], 2),
                     "x1": round(r["strip_end_x"], 2), "dir": r["direction"], "count": r["count"],
                     "leds": [[round(l.x, 2), int(l.used)] for l in rl]})
    spacers = [list(p) for p in COVER_POSTS]
    return {
        "plate": [lay.x0, lay.y0, lay.x1, lay.y1], "outer": d.outer, "strip_w": d.strip_w,
        "grid": [d.grid_x0, d.grid_y0, d.pitch_x, L.COLS, L.ROWS], "letters": letters, "rows": rows,
        "arrows": [[list(p) for p in a] for a in lay.arrows], "wires": [list(w) for w in lay.wires],
        "runners": {"xs": list(RUNNER_X), "y0": RUNNER_Y0, "y1": max(y for _, y, _ in lay.wires), "w": RUNNER_W},
        "dots": {k: list(v) for k, v in dot_centers(d).items()},
        "spacers": spacers, "screws": [list(p) for p in all_posts() if list(p) not in spacers],
        "usb": [list(p) for p in USB_HOLES], "ties": [list(p) for p in TIES],
    }


def main() -> None:
    text = PAGE.read_text(encoding="utf-8")
    blob = json.dumps(data(), separators=(",", ":"))
    new, n = re.subn(r"(/\*DATA\*/).*?(/\*END\*/)", lambda mt: mt.group(1) + blob + mt.group(2), text, flags=re.S)
    assert n == 1, "DATA markers not found"
    PAGE.write_text(new, encoding="utf-8", newline="\n")
    print(f"wrote {len(blob)} bytes of plate data into {PAGE}")


if __name__ == "__main__":
    main()
