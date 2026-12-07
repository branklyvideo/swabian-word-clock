import json
import subprocess
import sys

NAMES = {"face_black.stl", "face_white.stl", "test_black.stl", "test_white.stl", "backplate.svg",
         "test_backplate.svg", "led_map.json", "test_led_map.json", "preview_front.png",
         "preview_birthday.png", "preview_internals.png"}


def test_build_writes_all_outputs(tmp_path):
    out = tmp_path / "new_dir"
    subprocess.run([sys.executable, "-m", "clock", "build", "--out", str(out)], check=True)
    assert NAMES <= {p.name for p in out.iterdir()}
    for name in NAMES:
        assert (out / name).stat().st_size > 0
    m = json.loads((out / "led_map.json").read_text(encoding="utf-8"))
    assert m["led_count"] == len(m["leds"])
    t = json.loads((out / "test_led_map.json").read_text(encoding="utf-8"))
    assert t["led_count"] == len(t["leds"]) < m["led_count"]
