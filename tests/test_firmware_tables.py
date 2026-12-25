from pathlib import Path

from clock.firmware import KEY_ORDER, render_files
from clock.leds import build_leds, led_map

ROOT = Path(__file__).resolve().parent.parent


def test_generated_files_are_up_to_date():
    for rel, text in render_files().items():
        assert (ROOT / rel).read_text(encoding="utf-8") == text, f"{rel} is stale: run python -m clock firmware"


def test_clock_table_matches_led_map():
    text = render_files()["firmware/wordclock/src/core/generated/leds_clock.h"]
    used = sum(len(v) for v in led_map(build_leds())["keys"].values())
    assert used == 158
    assert "LED_COUNT = 234;" in text
    assert "// 234 LEDs, 158 used" in text


def test_test_piece_table():
    text = render_files()["firmware/wordclock/src/core/generated/leds_test_piece.h"]
    assert "LED_COUNT = 12;" in text


def test_key_order_covers_every_key():
    keys = set(led_map(build_leds())["keys"])
    assert len(KEY_ORDER) == 26 and set(KEY_ORDER) == keys


def test_golden_has_every_minute():
    lines = render_files()["firmware/test/golden_words.txt"].splitlines()
    assert len(lines) == 5760
    assert "T 1 07:17 SISCH VIERDL H8 D1 D2" in lines
    assert "M 0 07:40 ZWANZICH VOR H8" in lines


def test_row_starts_for_the_hardware_test():
    text = render_files()["firmware/wordclock/src/core/generated/leds_clock.h"]
    assert "constexpr uint8_t ROW_COUNT = 12;" in text
    assert "constexpr uint16_t ROW_FIRST[ROW_COUNT + 1] = {0, 19, 38, 57, 76, 95, 114, 134, 153, 172, 192, 211, 230};" in text
