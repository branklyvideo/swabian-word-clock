from clock import layout as L


def test_rows_have_13_cells():
    for r in range(L.ROWS):
        assert sum(1 for c in L.cells() if c.row == r) == 13


def test_apostrophe_s_is_one_cell():
    assert L.cells()[0].char == "’S" and L.cells()[0].key == "SISCH"


def test_message_spells_alles_gute_mama_in_reading_order():
    assert "".join(c.char for c in L.cells() if c.key == "MSG") == "ALLESGUTEMAMA"


def test_message_letters_flanked_by_dead_cells():
    for ch in (c for c in L.chambers() if c.key == "MSG"):
        assert ch.col_end - ch.col_start == 1
        for col in (ch.col_start - 1, ch.col_end):
            if 0 <= col < L.COLS:
                assert L.chamber_of(ch.row, col).key is None


def test_each_hour_word_once():
    keys = [c.key for c in L.chambers()]
    for h in range(12):
        assert keys.count(f"H{h}") == 1
