import pytest
from clock.phrases import words_for
from clock import layout as L


@pytest.mark.parametrize("h,m,style,expected", [
    (7, 15, "schwaebisch", ["SISCH", "VIERDL", "H8"]),
    (7, 17, "schwaebisch", ["SISCH", "VIERDL", "H8", "D1", "D2"]),
    (7, 20, "schwaebisch", ["SISCH", "ZEHN", "VOR", "HALBER", "H8"]),
    (7, 45, "schwaebisch", ["SISCH", "DREI", "VIERDL", "H8"]),
    (0, 0, "schwaebisch", ["SISCH", "H0"]),
    (12, 30, "schwaebisch", ["SISCH", "HALBER", "H1"]),
    (23, 55, "schwaebisch", ["SISCH", "FENF", "VOR", "H0"]),
    (7, 15, "mixed", ["SISCH", "VIERDL", "NACH", "H7"]),
    (7, 40, "mixed", ["SISCH", "ZWANZICH", "VOR", "H8"]),
    (7, 45, "mixed", ["SISCH", "VIERDL", "VOR", "H8"]),
])
def test_words_for_examples(h, m, style, expected):
    assert words_for(h, m, style) == expected


@pytest.mark.parametrize("style", ["schwaebisch", "mixed"])
def test_every_sentence_reads_in_order(style):
    order = {ch.key: (ch.row, ch.col_start) for ch in L.chambers() if ch.key}
    for h in range(24):
        for m in range(60):
            pos = [order[k] for k in words_for(h, m, style) if not k.startswith("D")]
            assert pos == sorted(pos), (h, m, style)
