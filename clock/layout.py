"""The letter grid: cells, light chambers and their keys."""
import re
from dataclasses import dataclass

ROWS = 12
COLS = 13

M = "MSG"
# Each row is a list of (text, key|None). Fillers have key None (printed upper-case).
GRID: list[list[tuple[str, str | None]]] = [
    [("’S", "SISCH"), ("ISCH", "SISCH"), ("K", None), ("DREI", "DREI"), ("MUA", None)],
    [("VIERDL", "VIERDL"), ("O", None), ("FENF", "FENF"), ("TP", None)],
    [("ZEHN", "ZEHN"), ("Q", None), ("ZWANZICH", "ZWANZICH")],
    [("NACH", "NACH"), ("VOR", "VOR"), ("HALBER", "HALBER")],
    [("OISE", "H1"), ("ZWOIE", "H2"), ("ELFE", "H11")],
    [("SIEBENE", "H7"), ("SEGGSE", "H6")],
    [("ZWELFE", "H0"), ("K", None), ("DREIE", "H3"), ("X", None)],
    [("VIERE", "H4"), ("RB", None), ("FEMFE", "H5"), ("U", None)],
    [("ACHDE", "H8"), ("TJ", None), ("NEUNE", "H9"), ("O", None)],
    [("Ö", None), ("A", M), ("Q", None), ("L", M), ("ZVK", None), ("L", M),
     ("R", None), ("E", M), ("J", None), ("S", M), ("B", None)],
    [("ZEHNE", "H10"), ("P", None), ("G", M), ("Y", None), ("U", M), ("X", None),
     ("T", M), ("Ä", None), ("E", M)],
    [("TÖ", None), ("M", M), ("WKÜ", None), ("A", M), ("B", None), ("M", M),
     ("RQJ", None), ("A", M)],
]

_CELL_RE = re.compile(r"’?.")


@dataclass(frozen=True)
class Cell:
    row: int
    col: int
    char: str
    key: str | None


@dataclass(frozen=True)
class Chamber:
    id: int
    key: str | None
    row: int
    col_start: int
    col_end: int  # exclusive


def _build() -> list[Cell]:
    out: list[Cell] = []
    for r, tokens in enumerate(GRID):
        col = 0
        for text, key in tokens:
            for ch in _CELL_RE.findall(text):
                out.append(Cell(r, col, ch, key))
                col += 1
        assert col == COLS, f"row {r} has {col} cells"
    return out


_CELLS = _build()


def cells() -> list[Cell]:
    return list(_CELLS)


def _build_chambers() -> list[Chamber]:
    out: list[Chamber] = []
    for r in range(ROWS):
        row = [c for c in _CELLS if c.row == r]
        start = 0
        for i in range(1, COLS + 1):
            if i == COLS or row[i].key != row[start].key:
                out.append(Chamber(len(out), row[start].key, r, start, i))
                start = i
    return out


_CHAMBERS = _build_chambers()


def chambers() -> list[Chamber]:
    return list(_CHAMBERS)


def chamber_of(row: int, col: int) -> Chamber:
    for ch in _CHAMBERS:
        if ch.row == row and ch.col_start <= col < ch.col_end:
            return ch
    raise KeyError((row, col))
