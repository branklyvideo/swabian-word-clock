"""Laser SVG of the back plate: cut outline and holes (red), strip placement marks (blue).

Drawn in face coordinates (mm, x right, y down) as seen from the LED side.
"""
from shapely.geometry import Point, box
from shapely.ops import unary_union

from .dims import DEFAULT, Dims, all_posts, dot_centers
from .leds import Region, build_leds, led_map

CUT, SCORE = "#FF0000", "#0000FF"
KEYHOLES = [(115.0, 19.5), (235.0, 19.5)]
KEYHOLE_D, KEYHOLE_SLOT_W, KEYHOLE_SLOT_L = 8.0, 4.5, 9.0
ARROW = 4.0


def _style(cls: str) -> str:
    stroke = CUT if cls.startswith("cut") else SCORE
    return f'class="{cls}" stroke="{stroke}" stroke-width="0.1" fill="none"'


def _circle(cls: str, x: float, y: float, dia: float) -> str:
    return f'<circle {_style(cls)} cx="{x:.3f}" cy="{y:.3f}" r="{dia / 2:g}"/>'


def _keyhole(cx: float, cy: float) -> str:
    slot_end = cy - KEYHOLE_SLOT_L
    r = KEYHOLE_SLOT_W / 2
    shape = unary_union([
        Point(cx, cy).buffer(KEYHOLE_D / 2, 64),
        box(cx - r, slot_end, cx + r, cy),
        Point(cx, slot_end).buffer(r, 64),
    ])
    pts = list(shape.exterior.coords)[:-1]
    path = "M" + " L".join(f"{x:.3f},{y:.3f}" for x, y in pts) + " Z"
    return f'<path {_style("cut keyhole")} d="{path}"/>'


def _arrow(row: dict, d: Dims) -> str:
    yc = d.row_center_y(row["row"])
    top = yc - d.strip_w / 2 - 6
    mid = top + ARROW / 2
    if row["direction"] == "LR":
        x = row["strip_start_x"]
        pts = [(x, top), (x, top + ARROW), (x + ARROW, mid)]
    else:
        x = row["strip_end_x"]
        pts = [(x, top), (x, top + ARROW), (x - ARROW, mid)]
    path = "M" + " L".join(f"{px:.3f},{py:.3f}" for px, py in pts) + " Z"
    return f'<path {_style("score arrow")} d="{path}"/>'


def backplate_svg(d: Dims = DEFAULT, region: Region | None = None) -> str:
    leds = build_leds(d, region)
    rows = led_map(leds, d)["rows"]
    if region is None:
        x0, y0, x1, y1 = (d.wall + d.plate_clear, d.wall + d.plate_clear,
                          d.outer - d.wall - d.plate_clear, d.outer - d.wall - d.plate_clear)
        wire_xs, wire_d = [7.75, d.outer - 7.75], 5.0
    else:
        # test piece cavity = region grid rectangle grown by 2 * wall (3 * wall outline minus wall ring)
        g = 2 * d.wall - d.plate_clear
        gx0 = d.grid_x0 + region.cols.start * d.pitch_x
        gx1 = d.grid_x0 + region.cols.stop * d.pitch_x
        gy0 = d.grid_y0 + region.rows.start * d.pitch_y
        gy1 = d.grid_y0 + region.rows.stop * d.pitch_y
        x0, y0, x1, y1 = gx0 - g, gy0 - g, gx1 + g, gy1 + g
        wire_xs, wire_d = [gx0 - 3, gx1 + 3], 4.0

    w, h = x1 - x0, y1 - y0
    out = [f'<rect {_style("cut outline")} x="{x0:g}" y="{y0:g}" width="{w:g}" height="{h:g}"/>']
    if region is None:
        out += [_circle("cut post", x, y, d.plate_hole_d) for x, y in all_posts()]
    for row in rows:
        yc = d.row_center_y(row["row"])
        out += [_circle("cut wire", x, yc + d.strip_w / 2 + 3.5, wire_d) for x in wire_xs]
    if region is None:
        out += [_circle("cut dot", x, y, 6.0) for x, y in dot_centers(d).values()]
        out += [_keyhole(x, y) for x, y in KEYHOLES]
    for row in rows:
        yc = d.row_center_y(row["row"])
        out.append(f'<rect {_style("score strip")} x="{row["strip_start_x"]:.3f}" y="{yc - d.strip_w / 2:.3f}" '
                   f'width="{row["strip_end_x"] - row["strip_start_x"]:.3f}" height="{d.strip_w:g}"/>')
        out.append(_arrow(row, d))
    for l in leds:
        if l.row is None:
            continue
        yc = d.row_center_y(l.row)
        out.append(f'<line {_style("score led-tick")} x1="{l.x:.3f}" y1="{yc - d.strip_w / 2 - 3:.3f}" '
                   f'x2="{l.x:.3f}" y2="{yc - d.strip_w / 2 - 0.5:.3f}"/>')

    body = "\n".join(out)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}mm" height="{h:g}mm" '
            f'viewBox="{x0:g} {y0:g} {w:g} {h:g}">\n{body}\n</svg>\n')
