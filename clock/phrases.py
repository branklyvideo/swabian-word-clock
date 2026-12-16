"""Time -> list of lit keys. Reference implementation for the firmware."""

# Per 5-minute step: (words before the hour, which hour: 0 = H, 1 = H+1)
_SCHWAEBISCH = {
    0: ([], 0), 5: (["FENF", "NACH"], 0), 10: (["ZEHN", "NACH"], 0),
    15: (["VIERDL"], 1), 20: (["ZEHN", "VOR", "HALBER"], 1),
    25: (["FENF", "VOR", "HALBER"], 1), 30: (["HALBER"], 1),
    35: (["FENF", "NACH", "HALBER"], 1), 40: (["ZEHN", "NACH", "HALBER"], 1),
    45: (["DREI", "VIERDL"], 1), 50: (["ZEHN", "VOR"], 1), 55: (["FENF", "VOR"], 1),
}
_MIXED = {
    **_SCHWAEBISCH,
    15: (["VIERDL", "NACH"], 0), 20: (["ZWANZICH", "NACH"], 0),
    40: (["ZWANZICH", "VOR"], 1), 45: (["VIERDL", "VOR"], 1),
}
_STYLES = {"schwaebisch": _SCHWAEBISCH, "mixed": _MIXED}


def step_table(style: str) -> dict[int, tuple[list[str], int]]:
    """The 5-minute steps of one style: minute -> (words before the hour, 0 = H or 1 = H+1)."""
    return {m: (list(w), plus) for m, (w, plus) in _STYLES[style].items()}


def words_for(hour: int, minute: int, style: str = "schwaebisch") -> list[str]:
    words, plus = _STYLES[style][minute - minute % 5]
    return (["SISCH"] + words + [f"H{(hour + plus) % 12}"]
            + [f"D{i}" for i in range(1, minute % 5 + 1)])
