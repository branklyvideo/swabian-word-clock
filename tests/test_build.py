import json
import subprocess
import sys

NAMES = {"face_black.stl", "face_white.stl", "test_black.stl", "test_white.stl",
         "face.3mf", "test.3mf", "backplate.3mf", "test_backplate.3mf", "backplate.svg",
         "test_backplate.svg", "led_map.json", "test_led_map.json", "preview_front.png", "cover.3mf", "foot.3mf", "spacers.3mf",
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
    # default toolheads match the user's XL: letters on tool 1, black on tool 2
    import zipfile
    with zipfile.ZipFile(out / "test.3mf") as z:
        cfg = z.read("Metadata/Slic3r_PE_model.config").decode()
    assert cfg.index('value="black"') < cfg.index('key="extruder" value="2"') < cfg.index('value="white"')
    assert cfg.index('value="white"') < cfg.index('key="extruder" value="1"')


def test_build_tool_flags_reach_the_3mf(tmp_path):
    import zipfile
    out = tmp_path / "o"
    subprocess.run([sys.executable, "-m", "clock", "build", "--out", str(out),
                    "--black-tool", "2", "--white-tool", "1"], check=True)
    with zipfile.ZipFile(out / "test.3mf") as z:
        cfg = z.read("Metadata/Slic3r_PE_model.config").decode()
    assert cfg.index('value="black"') < cfg.index('key="extruder" value="2"') < cfg.index('value="white"')
    assert cfg.index('value="white"') < cfg.index('key="extruder" value="1"')