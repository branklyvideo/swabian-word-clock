"""The clock's own perfboard layout: clean wiring, the right parts on the right edges, firmware pins that match."""
import json
import re
from pathlib import Path

from clock.perfboard import AVOID_GPIO, CROSSINGS, PARTS, WIRES, describe, firmware_pins
from clock.perfboard_check import check, crossings

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "firmware" / "wordclock" / "src" / "app"
PART = {p.ref: p for p in PARTS}


def pins_of(ref):
    return {p.name: p for p in PART[ref].pins}


def test_layout_is_clean():
    assert check(PARTS, WIRES) == []
    assert crossings(PARTS, WIRES) == sorted(CROSSINGS)


def test_level_shifter_gates():
    u2 = {int(p.name.split()[0]): p.net for p in PART["U2"].pins}
    gates = {1: (1, 2, 3), 2: (4, 5, 6), 3: (10, 9, 8), 4: (13, 12, 11)}  # OE, A, Y
    used = [g for g, (oe, a, y) in gates.items() if u2[a] == "LED"]
    assert len(used) == 1
    oe, a, y = gates[used[0]]
    assert u2[oe] == "GND" and u2[y] == "LEDY"
    for g, (oe, a, y) in gates.items():
        if g != used[0]:
            assert u2[oe] in ("5V", "GND") and u2[a] in ("5V", "GND") and u2[y] is None
    assert u2[14] == "5V" and u2[7] == "GND"


def test_c2_across_vcc_and_ground():
    # Ruling (Task 2): next to VCC and a pin tied to GND; pin 13 is on 5 V in this layout
    c2 = PART["C2"].pins
    assert sorted(p.net for p in c2) == ["5V", "GND"]
    u2 = {int(p.name.split()[0]): p for p in PART["U2"].pins}
    near = lambda a, b: abs(a[0] - b[0]) + abs(a[1] - b[1]) <= 2  # noqa: E731
    five = next(p for p in c2 if p.net == "5V")
    gnd = next(p for p in c2 if p.net == "GND")
    assert near(five.hole, u2[14].hole)
    assert any(near(gnd.hole, p.hole) for p in u2.values() if p.net == "GND")


def test_terminals():
    want = {"J1": {"5V", "GND"}, "J2": {"DATA", "GND"}, "J4": {"3V3", "GND", "DCF"},
            "J5": {"3V3", "GND", "SCL", "SDA"}, "J6": {"3V3", "GND", "SCL", "SDA"}}
    assert {p.ref for p in PARTS if p.kind == "terminal"} == set(want)
    for ref, nets in want.items():
        t = PART[ref]
        assert {p.net for p in t.pins} == nets
        holes = [p.hole for p in t.pins]
        steps = {abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(holes, holes[1:])}
        assert steps == ({2} if ref == "J1" else {1}), ref
        assert t.entry == ("r" if ref in ("J1", "J2") else "d"), ref
        for c, r in holes:
            assert (23 - c if t.entry == "r" else 17 - r) <= 2, ref
    assert [p.name for p in PART["J4"].pins if p.net == "GND"] in (["G", "P"], ["P", "G"])


def config_pins():
    text = (APP / "config.h").read_text(encoding="utf-8")
    return {k: int(v) for k, v in re.findall(r"constexpr int (PIN_\w+) = (\d+);", text)}


def test_firmware_pins_match_config():
    cfg = config_pins()
    fw = firmware_pins()
    assert set(fw) == {"PIN_LED", "PIN_SDA", "PIN_SCL", "PIN_DCF", "PIN_BUTTON"}
    for k, v in fw.items():
        assert cfg[k] == v, k
        assert v not in AVOID_GPIO, k
    inject = cfg["PIN_DCF_INJECT"]
    assert inject not in fw.values() and inject not in AVOID_GPIO


def test_injection_texts():
    cfg = config_pins()
    inject, dcf = cfg["PIN_DCF_INJECT"], cfg["PIN_DCF"]
    app = (APP / "app.cpp").read_text(encoding="utf-8")
    assert f"jumper IO{inject} to IO{dcf}" in app
    checklist = (ROOT / "docs" / "firmware-bench-checklist.md").read_text(encoding="utf-8")
    assert f"from IO{inject} to IO{dcf}" in checklist
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert f"on IO{inject} (jumper IO{inject} to IO{dcf})" in readme


def test_describe_is_one_based():
    text = describe()
    esp = pins_of("U1")
    c, r = esp["IO5"].hole
    assert f"U1 IO5: column {c + 1}, row {r + 1}" in text


def board_block(page):
    text = (ROOT / page).read_text(encoding="utf-8")
    m = re.search(r"/\*BOARD\*/(.*?)/\*END\*/", text, re.S)
    assert m, f"no BOARD block in {page}"
    return json.loads(m.group(1))


def test_pages_carry_current_board():
    from clock.perfboard import PAGES, js_data
    assert PAGES
    for page in PAGES:
        assert board_block(page) == js_data(), page


def test_guide_holes_exist():
    html = (ROOT / "docs" / "perfboard" / "assembly.html").read_text(encoding="utf-8")
    steps = html[html.index('<ol class="steps"'):html.index("</ol>")]
    used = {p.hole for part in PARTS for p in part.pins} | {h for w in WIRES for h in w.pts}
    found = re.findall(r"column (\d+),? row (\d+)", steps)
    assert found, "the steps name no holes"
    assert [(c, r) for c, r in found if (int(c) - 1, int(r) - 1) not in used] == []


def test_service_sticker_matches_board():
    html = (ROOT / "docs" / "sticker" / "sticker.html").read_text(encoding="utf-8")
    for part in PARTS:
        if part.kind == "terminal":
            pins = " · ".join(p.name for p in part.pins)
            assert f'<td>{part.ref}</td><td class="pins">{pins}</td>' in html, part.ref
    assert "<td>J3</td>" not in html
    fw = firmware_pins()
    for text in (f"LED data IO{fw['PIN_LED']}", f"SDA IO{fw['PIN_SDA']}", f"SCL IO{fw['PIN_SCL']}",
                 f"DCF77 IO{fw['PIN_DCF']}", f"button IO{fw['PIN_BUTTON']}"):
        assert text in html, text


def test_cover_page_board():
    html = (ROOT / "docs" / "cover" / "assembly.html").read_text(encoding="utf-8")
    data = json.loads(re.search(r"/\*DATA\*/(.*?)/\*END\*/", html, re.S).group(1))
    want = {p.ref: [sum(q.hole[0] for q in p.pins) / len(p.pins), sum(q.hole[1] for q in p.pins) / len(p.pins)]
            for p in PARTS if p.kind == "terminal"}
    assert data["board"]["terminals"] == want
    assert "J3" not in data["board"]["terminals"]
    assert {row[0] for row in data["board"]["parts"]} == {p.ref for p in PARTS}


def guide_step(n):
    html = (ROOT / "docs" / "perfboard" / "assembly.html").read_text(encoding="utf-8")
    start = html.index(f'<li id="st-{n}"')
    nxt = html.find(f'<li id="st-{n + 1}"', start)
    return html[start:nxt if nxt > 0 else html.index("</ol>", start)]


def test_guide_checks_signals_for_shorts():
    # the bare power lines run one hole from most signal pads: the meter step must look for bridges
    fw = firmware_pins()
    nine = guide_step(9)
    line = next(li for li in nine.split("<li>") if "No beep from" in li and "to GND, 3.3 V or 5 V" in li)
    for k in ("PIN_LED", "PIN_DCF", "PIN_BUTTON", "PIN_SDA", "PIN_SCL"):
        assert f"IO{fw[k]}" in line, k
    assert "socket pins 2 and 3" in line and "J2 DATA" in line
    assert "at its ends, at its corners" in guide_step(5)
    assert "dry fit" in guide_step(4)


def test_c1_returns_to_j1_directly():
    # the bulk capacitor sits at J1: its GND leg should reach J1 GND along a short bare path, not around the board
    from collections import deque
    from clock.perfboard_check import path
    holes = set()
    for w in WIRES:
        if w.bare and w.net == "GND":
            holes |= set(path(w))
    start = next(p.hole for p in PART["C1"].pins if p.net == "GND")
    goal = next(p.hole for p in PART["J1"].pins if p.net == "GND")
    dist, todo = {start: 0}, deque([start])
    while todo:
        c, r = h = todo.popleft()
        for n in ((c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1)):
            if n in holes and n not in dist:
                dist[n] = dist[h] + 1
                todo.append(n)
    assert dist.get(goal, 99) <= 8
