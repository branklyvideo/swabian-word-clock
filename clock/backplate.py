"""The back plate: its shapes (plate_layout), and the laser SVG drawn from them.

Cut outline and holes in red, strip placement marks in blue. Drawn in face
coordinates (mm, x right, y down) as seen from the LED side. The printed
version (backplate3d.py) is built from the same plate_layout.
"""
from dataclasses import dataclass

from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

from .dims import DEFAULT, Dims, all_posts, dot_centers
from .leds import Region, build_leds, led_map

CUT, SCORE = "#FF0000", "#0000FF"
KEYHOLES = [(115.0, 19.5), (235.0, 19.5)]      # in the back COVER since 2026-12-12 (cover3d), not the LED plate
KEYHOLE_D, KEYHOLE_SLOT_W, KEYHOLE_SLOT_L = 8.0, 4.5, 9.0
ARROW = 4.0
DOT_HOLE_D = 6.0
# USB-C power board ("lonely binary", 24.2 x 19.2 mm, measured 2026-12-14), lying flat on the back of
# the plate with its socket front against the bottom wall at x = 175 (centred): two mounting holes
# 16 mm apart, their centres 5.0 mm behind the socket front -> M3 clearance holes (M3 x 8 + nut).
# Board underside to socket top measured 4.8 mm, which is what the face's wall opening expects.
USB_HOLES = [(167.0, 342.0), (183.0, 342.0)]
USB_HOLE_D = 3.4
# DCF77 receiver in the top margin, away from the electronics in the lower half of the cover: 60 x 10 mm antenna rod (x 128..188) and 25 x 11.5 mm board (x 193..218), centre line
# y = 14. Zip-tie slots above and below each strap point.
TIES = [(140.0, 7.0), (140.0, 21.0), (176.0, 7.0), (176.0, 21.0), (205.5, 6.25), (205.5, 21.75)]
TIE_W, TIE_H = 4.0, 1.8


@dataclass(frozen=True)
class PlateLayout:
    x0: float
    y0: float
    x1: float
    y1: float
    posts: list[tuple[float, float]]                     # screw holes, diameter plate_hole_d
    wires: list[tuple[float, float, float]]              # (x, y, diameter)
    dots: list[tuple[float, float]]                      # corner-dot LED holes, diameter DOT_HOLE_D
    keyholes_xy: list[tuple[float, float]]
    keyholes: list[Polygon]
    usb_holes: list[tuple[float, float]]                 # M2 screws for the USB-C breakout
    ties: list[tuple[float, float]]                      # zip-tie slot centres (TIE_W x TIE_H)
    strips: list[tuple[float, float, float, float]]      # strip outlines (x0, y0, x1, y1)
    arrows: list[list[tuple[float, float]]]              # triangles pointing in the data direction
    ticks: list[tuple[float, float, float]]              # (x, y_from, y_to), one per LED


def keyhole_shape(cx: float, cy: float) -> Polygon:
    slot_end = cy - KEYHOLE_SLOT_L
    r = KEYHOLE_SLOT_W / 2
    return unary_union([
        Point(cx, cy).buffer(KEYHOLE_D / 2, 64),
        box(cx - r, slot_end, cx + r, cy),
        Point(cx, slot_end).buffer(r, 64),
    ])


def _arrow_pts(row: dict, d: Dims) -> list[tuple[float, float]]:
    yc = d.row_center_y(row["row"])
    top = yc - d.strip_w / 2 - 6
    mid = top + ARROW / 2
    if row["direction"] == "LR":
        x = row["strip_start_x"]
        return [(x, top), (x, top + ARROW), (x + ARROW, mid)]
    x = row["strip_end_x"]
    return [(x, top), (x, top + ARROW), (x - ARROW, mid)]


def plate_layout(d: Dims = DEFAULT, region: Region | None = None) -> PlateLayout:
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
    full = region is None
    return PlateLayout(
        x0=x0, y0=y0, x1=x1, y1=y1,
        posts=list(all_posts()) if full else [],
        wires=[(x, d.row_center_y(row["row"]) + d.strip_w / 2 + 3.5, wire_d) for row in rows for x in wire_xs],
        dots=list(dot_centers(d).values()) if full else [],
        keyholes_xy=[],          # the keyholes are in the back cover now
        keyholes=[],
        usb_holes=list(USB_HOLES) if full else [],
        ties=list(TIES) if full else [],
        strips=[(row["strip_start_x"], d.row_center_y(row["row"]) - d.strip_w / 2,
                 row["strip_end_x"], d.row_center_y(row["row"]) + d.strip_w / 2) for row in rows],
        arrows=[_arrow_pts(row, d) for row in rows],
        ticks=[(l.x, d.row_center_y(l.row) - d.strip_w / 2 - 3, d.row_center_y(l.row) - d.strip_w / 2 - 0.5)
               for l in leds if l.row is not None],
    )


def tie_slot(x: float, y: float) -> Polygon:
    """A rounded slot for a zip tie, long side along x."""
    r = TIE_H / 2
    return unary_union([box(x - TIE_W / 2 + r, y - r, x + TIE_W / 2 - r, y + r),
                        Point(x - TIE_W / 2 + r, y).buffer(r, 24), Point(x + TIE_W / 2 - r, y).buffer(r, 24)])


def _style(cls: str) -> str:
    stroke = CUT if cls.startswith("cut") else SCORE
    return f'class="{cls}" stroke="{stroke}" stroke-width="0.1" fill="none"'


def _circle(cls: str, x: float, y: float, dia: float) -> str:
    return f'<circle {_style(cls)} cx="{x:.3f}" cy="{y:.3f}" r="{dia / 2:g}"/>'


def _path(cls: str, pts) -> str:
    return f'<path {_style(cls)} d="' + "M" + " L".join(f"{x:.3f},{y:.3f}" for x, y in pts) + ' Z"/>'


def backplate_svg(d: Dims = DEFAULT, region: Region | None = None) -> str:
    lay = plate_layout(d, region)
    w, h = lay.x1 - lay.x0, lay.y1 - lay.y0
    out = [f'<rect {_style("cut outline")} x="{lay.x0:g}" y="{lay.y0:g}" width="{w:g}" height="{h:g}"/>']
    out += [_circle("cut post", x, y, d.plate_hole_d) for x, y in lay.posts]
    out += [_circle("cut wire", x, y, dia) for x, y, dia in lay.wires]
    out += [_circle("cut dot", x, y, DOT_HOLE_D) for x, y in lay.dots]
    out += [_path("cut keyhole", list(k.exterior.coords)[:-1]) for k in lay.keyholes]
    out += [_circle("cut usb", x, y, USB_HOLE_D) for x, y in lay.usb_holes]
    out += [_path("cut tie", list(tie_slot(x, y).exterior.coords)[:-1]).replace(
            "<path ", f'<path data-x="{x:g}" data-y="{y:g}" ', 1) for x, y in lay.ties]
    for (sx0, sy0, sx1, sy1), arrow in zip(lay.strips, lay.arrows):
        out.append(f'<rect {_style("score strip")} x="{sx0:.3f}" y="{sy0:.3f}" '
                   f'width="{sx1 - sx0:.3f}" height="{d.strip_w:g}"/>')
        out.append(_path("score arrow", arrow))
    out += [f'<line {_style("score led-tick")} x1="{x:.3f}" y1="{ya:.3f}" x2="{x:.3f}" y2="{yb:.3f}"/>'
            for x, ya, yb in lay.ticks]
    body = "\n".join(out)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}mm" height="{h:g}mm" '
            f'viewBox="{lay.x0:g} {lay.y0:g} {w:g} {h:g}">\n{body}\n</svg>\n')
