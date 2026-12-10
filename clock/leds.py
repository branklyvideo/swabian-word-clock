"""LED positions, used/unused, weights, chain order and the firmware LED map."""
from dataclasses import dataclass, replace

from . import layout as L
from .dims import DEFAULT, Dims, dot_centers


@dataclass(frozen=True)
class Led:
    index: int
    row: int | None
    x: float  # face coordinates, mm
    y: float
    key: str | None
    chamber_id: int | None
    used: bool
    weight: int


@dataclass(frozen=True)
class Region:
    rows: range
    cols: range


TEST_REGION = Region(range(9, 11), range(3, 7))   # 2 x 4 cells: L Z V K / N E P G


def _grid_width(d: Dims) -> float:
    return L.COLS * d.pitch_x


def _positions(parity: str, d: Dims) -> list[float]:
    """Grid-relative x of every LED strictly inside the grid for one parity."""
    first = d.pitch_x / 2 if parity == "even" else d.pitch_x / 2 - d.led_pitch / 2
    out, k = [], 0
    while first + k * d.led_pitch < _grid_width(d) - 1e-9:
        x = first + k * d.led_pitch
        if x > 1e-9:
            out.append(x)
        k += 1
    return out


def _chamber_at(row: int, x_rel: float, d: Dims) -> L.Chamber:
    return L.chamber_of(row, min(int(x_rel // d.pitch_x), L.COLS - 1))


def _row_leds(row: int, parity: str, d: Dims) -> list[tuple[float, L.Chamber | None, bool]]:
    """(grid-relative x, chamber, used) per LED position."""
    margin = d.led_body / 2 + d.grid_wall / 2 + d.led_clear
    out = []
    for x in _positions(parity, d):
        ch = _chamber_at(row, x, d)
        lo, hi = ch.col_start * d.pitch_x, ch.col_end * d.pitch_x
        out.append((x, ch, bool(ch.key) and x - lo >= margin - 1e-9 and hi - x >= margin - 1e-9))
    return out


def row_parity(row: int, d: Dims = DEFAULT) -> str:
    singles = {ch.col_start % 2 for ch in L.chambers() if ch.row == row and ch.key and ch.col_end - ch.col_start == 1}
    assert len(singles) <= 1, f"row {row}: single-cell chambers mix column parities"
    if singles:
        return "even" if singles.pop() == 0 else "odd"
    n = {p: sum(u for _, _, u in _row_leds(row, p, d)) for p in ("even", "odd")}
    return "odd" if n["odd"] > n["even"] else "even"


def _full_rows(d: Dims) -> dict[int, list[Led]]:
    """Every row's LEDs for the whole grid (indices unset), with weights."""
    raw = {}
    for r in range(L.ROWS):
        raw[r] = _row_leds(r, row_parity(r, d), d)
    count: dict[int, int] = {}
    for items in raw.values():
        for _, ch, used in items:
            if used:
                count[ch.id] = count.get(ch.id, 0) + 1
    size = {ch.id: ch.col_end - ch.col_start for ch in L.chambers()}
    min_density = min(count.get(ch.id, 0) / size[ch.id] for ch in L.chambers() if ch.key)
    rows = {}
    for r, items in raw.items():
        leds = []
        for x, ch, used in items:
            w = round(255 * min_density / (count[ch.id] / size[ch.id])) if used else 0
            leds.append(Led(0, r, d.grid_x0 + x, d.row_center_y(r), ch.key if used else None,
                            ch.id, used, w))
        rows[r] = leds
    return rows


def build_leds(d: Dims = DEFAULT, region: Region | None = None) -> list[Led]:
    full = _full_rows(d)
    rows = range(L.ROWS) if region is None else region.rows
    chain: list[Led] = []
    for i, r in enumerate(rows):
        leds = full[r]
        if region is not None:
            x0 = d.grid_x0 + region.cols.start * d.pitch_x
            x1 = d.grid_x0 + region.cols.stop * d.pitch_x
            clear = d.led_body / 2 + d.grid_wall / 2 + d.led_clear
            # the test piece has its own wall at the region edges: LEDs it would crowd stay off
            leds = [l if min(l.x - x0, x1 - l.x) >= clear - 1e-9 else replace(l, used=False, weight=0)
                    for l in leds if x0 < l.x < x1]
        chain.extend(leds if i % 2 == 0 else reversed(leds))
    if region is None:
        for key in ("D4", "D3", "D2", "D1"):
            x, y = dot_centers(d)[key]
            chain.append(Led(0, None, x, y, key, None, True, 255))
    return [replace(l, index=i) for i, l in enumerate(chain)]


def led_map(leds: list[Led], d: Dims = DEFAULT) -> dict:
    keys: dict[str, list[int]] = {}
    for l in leds:
        if l.used and l.key:
            keys.setdefault(l.key, []).append(l.index)
    rows = []
    for r in sorted({l.row for l in leds if l.row is not None}):
        rl = [l for l in leds if l.row == r]
        first = rl[0]
        direction = "LR" if rl[0].x < rl[-1].x else "RL"
        if len(rl) == 1:
            direction = "LR" if len(rows) % 2 == 0 else "RL"
        xs = [l.x for l in rl]
        half = d.led_pitch / 2
        rows.append({"row": r, "direction": direction, "first_index": first.index, "count": len(rl),
                     "strip_start_x": min(xs) - half, "strip_end_x": max(xs) + half})
    return {"led_count": len(leds),
            "leds": [{"index": l.index, "row": l.row, "x": l.x, "y": l.y, "key": l.key,
                      "chamber_id": l.chamber_id, "used": l.used, "weight": l.weight} for l in leds],
            "keys": keys, "rows": rows}

