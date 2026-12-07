"""python -m clock build: write every output file (STL, SVG, JSON, PNG)."""
import argparse
import json
from dataclasses import replace
from pathlib import Path

from .backplate import backplate_svg
from .case3d import black_body, white_body
from .dims import DEFAULT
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
        black_body(d, region).export(out / f"{prefix}_black.stl")
        white_body(d, region).export(out / f"{prefix}_white.stl")
        leds = build_leds(d, region)
        m = led_map(leds, d)
        stats["clock" if region is None else "test piece"] = (len(leds), sum(1 for l in leds if l.used))
        name = "led_map.json" if region is None else "test_led_map.json"
        (out / name).write_text(json.dumps(m, indent=2), encoding="utf-8")
        svg = "backplate.svg" if region is None else "test_backplate.svg"
        (out / svg).write_text(backplate_svg(d, region), encoding="utf-8")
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
    b.set_defaults(func=build)
    a = p.parse_args(argv)
    a.func(a)


if __name__ == "__main__":
    main()
