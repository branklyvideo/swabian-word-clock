"""python -m clock build: write every output file (STL, SVG, JSON, PNG)."""
import argparse
import json
from dataclasses import replace
from pathlib import Path

from .backplate import backplate_svg
from .backplate3d import backplate_body
from .case3d import black_body, white_body
from .cover3d import cover_body, spacers_body
from .foot3d import foot_body
from .dims import DEFAULT
from .export3mf import write_3mf
from .firmware import write_files
from .leds import TEST_REGION, build_leds, led_map
from .phrases import words_for
from .preview import render_front, render_internals


def _dims(a):
    return replace(DEFAULT, chamber_depth=a.depth, face_t=a.face_t, diffuser_t=a.diffuser,
                   strip_w=a.strip_w, notch_h=a.notch_h)


def build(a) -> None:
    d = _dims(a)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    stats = {}
    for prefix, region in (("face", None), ("test", TEST_REGION)):
        black, white = black_body(d, region), white_body(d, region)
        black.export(out / f"{prefix}_black.stl")
        white.export(out / f"{prefix}_white.stl")
        write_3mf(out / f"{prefix}.3mf", prefix,
                  [("black", black, a.black_tool), ("white", white, a.white_tool)])
        leds = build_leds(d, region)
        m = led_map(leds, d)
        stats["clock" if region is None else "test piece"] = (len(leds), sum(1 for l in leds if l.used))
        name = "led_map.json" if region is None else "test_led_map.json"
        (out / name).write_text(json.dumps(m, indent=2), encoding="utf-8")
        svg = "backplate.svg" if region is None else "test_backplate.svg"
        (out / svg).write_text(backplate_svg(d, region), encoding="utf-8")
        plate = "backplate" if region is None else "test_backplate"   # printable version, LED side up
        write_3mf(out / f"{plate}.3mf", plate, [("backplate", backplate_body(d, region), a.black_tool)])
    # back cover (closes the bay, so the clock can also stand on a table), printed outer face down
    write_3mf(out / "cover.3mf", "cover", [("cover", cover_body(d), a.black_tool)])
    write_3mf(out / "foot.3mf", "foot", [("foot", foot_body(d), a.black_tool)])   # lies on its side
    write_3mf(out / "spacers.3mf", "spacers", [("spacers", spacers_body(d), a.black_tool)])  # 6, upright
    keys = set(words_for(7, 17, "schwaebisch"))
    render_front(out / "preview_front.png", lit_keys=keys, msg=False, d=d)
    render_front(out / "preview_birthday.png", lit_keys=keys, msg=True, d=d)
    render_internals(out / "preview_internals.png", d=d)

    for label, (total, used) in stats.items():
        print(f"{label}: {total} LEDs total, {used} used")
    print(f"Wrote to {out.resolve()}:")
    for p in sorted(out.iterdir()):
        print(f"  {p.name}  {p.stat().st_size / 1024:.1f} KiB")


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="python -m clock")
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="write STLs, laser SVGs, LED maps and previews")
    b.add_argument("--out", default="out")
    b.add_argument("--depth", type=float, default=DEFAULT.chamber_depth, help="chamber depth, mm")
    b.add_argument("--face-t", type=float, default=DEFAULT.face_t, help="face thickness, mm")
    b.add_argument("--diffuser", type=float, default=DEFAULT.diffuser_t, help="diffuser layer thickness, mm")
    b.add_argument("--strip-w", type=float, default=DEFAULT.strip_w, help="LED strip width, mm")
    b.add_argument("--notch-h", type=float, default=DEFAULT.notch_h, help="wall notch height, mm")
    b.add_argument("--black-tool", type=int, default=2, help="toolhead/extruder number for the black face in the 3MF")
    b.add_argument("--white-tool", type=int, default=1, help="toolhead/extruder number for the letters (clear or white) in the 3MF")
    b.set_defaults(func=build)
    f = sub.add_parser("firmware", help="write the firmware's generated tables and golden word file")
    f.add_argument("--root", default=".")
    f.set_defaults(func=lambda a: write_files(Path(a.root)))
    a = p.parse_args(argv)
    a.func(a)


if __name__ == "__main__":
    main()
