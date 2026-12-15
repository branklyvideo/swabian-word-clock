"""All measurements of the clock, in mm. Front view: origin top-left, x right, y down."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Dims:
    outer: float = 350.0
    wall: float = 3.0
    face_t: float = 2.2          # sample 9: thick enough that perimeter/infill pinholes no longer line up
    pitch_x: float = 25.0
    pitch_y: float = 25.0
    grid_x0: float = 12.5
    grid_y0: float = 25.0
    chamber_depth: float = 25.0
    grid_wall: float = 1.2
    plate_t: float = 3.0
    bay: float = 30.0            # 2026-12-12: deeper, so the clock also stands on a table
    cap_height: float = 14.0
    led_pitch: float = 1000 / 60
    led_body: float = 5.0
    led_clear: float = 1.5
    strip_w: float = 10.0        # BTF-LIGHTING WS2812B, 60/m, IP30: measure yours with calipers
    notch_h: float = 1.0
    diffuser_t: float = 0.4      # clear backing behind every cell (cut by the walls)
    cover_t: float = 3.0         # printed back cover on the rear edge of the walls
    dot_d: float = 4.0
    dot_box: float = 10.0
    dot_inset: float = 12.5
    post_d: float = 9.0
    pilot_d: float = 2.6         # self-tapping M3 straight into the printed post, no insert
    pilot_depth: float = 12.0
    plate_hole_d: float = 3.4
    plate_clear: float = 0.25
    font: str = "C:/Windows/Fonts/bahnschrift.ttf"

    @property
    def notch_w(self) -> float:
        return self.strip_w + 1.0

    @property
    def case_depth(self) -> float:
        return self.face_t + self.chamber_depth + self.plate_t + self.bay

    @property
    def total_depth(self) -> float:
        return self.case_depth + self.cover_t

    def cell_rect(self, row: int, col: int) -> tuple[float, float, float, float]:
        x0 = self.grid_x0 + col * self.pitch_x
        y0 = self.grid_y0 + row * self.pitch_y
        return (x0, y0, x0 + self.pitch_x, y0 + self.pitch_y)

    def row_center_y(self, row: int) -> float:
        return self.grid_y0 + (row + 0.5) * self.pitch_y


DEFAULT = Dims()

POSTS = [(60.0, 12.5), (290.0, 12.5), (60.0, 337.5), (290.0, 337.5)]   # margin posts
INNER_POSTS = [(162.5, 225.0), (150.0, 275.0), (312.5, 50.0),          # in dead grid regions
               # 2026-12-12: on row lines between letters (also in lit chambers; the shadow falls on black face)
               (62.5, 75.0), (187.5, 75.0), (287.5, 75.0), (62.5, 175.0), (187.5, 175.0),
               (287.5, 175.0), (62.5, 275.0), (287.5, 275.0)]


def all_posts() -> list[tuple[float, float]]:
    return POSTS + INNER_POSTS


def dot_centers(d: Dims) -> dict[str, tuple[float, float]]:
    lo, hi = d.dot_inset, d.outer - d.dot_inset
    return {"D1": (lo, lo), "D2": (hi, lo), "D3": (hi, hi), "D4": (lo, hi)}
