"""Wiring rules for a perfboard layout made of `clock.perfboard` parts and wires.

- every pin and wire point lies in the hole grid; no two pins share a hole
- wires run along rows and columns; an insulated wire has at most one bend
- a bare wire connects every hole on its path, so it may touch only pins of its own net, and bare
  wires of different nets never share a hole
- an insulated wire connects only its two ends, each on a pin or a bare wire of its own net
- the pins of every net are connected
- part bodies don't overlap, stay on the board and clear its mounting holes
"""
from __future__ import annotations

from collections.abc import Sequence

from clock.perfboard import COLS, MOUNT_HOLES, OUTLINE, ROWS, Hole, Part, Wire

MOUNT_CLEAR = 0.9  # holes, from a mounting hole's centre to any part body (M2 screw head)


def path(w: Wire) -> list[Hole]:
    """Every hole a wire passes, in order (diagonal segments contribute their ends only)."""
    out = [w.pts[0]]
    for (c0, r0), (c1, r1) in zip(w.pts, w.pts[1:]):
        if c0 != c1 and r0 != r1:
            out.append((c1, r1))
            continue
        n = max(abs(c1 - c0), abs(r1 - r0))
        sc, sr = (c1 > c0) - (c1 < c0), (r1 > r0) - (r1 < r0)
        out += [(c0 + i * sc, r0 + i * sr) for i in range(1, n + 1)]
    return out


def _desc(w: Wire) -> str:
    return f"{'bare' if w.bare else 'insulated'} {w.net} {list(w.pts)}"


def check(parts: Sequence[Part], wires: Sequence[Wire], cols: int = COLS, rows: int = ROWS) -> list[str]:
    msgs: list[str] = []
    inside = lambda h: 0 <= h[0] < cols and 0 <= h[1] < rows  # noqa: E731
    pin_at: dict[Hole, tuple[Part, object]] = {}
    for part in parts:
        for p in part.pins:
            if not inside(p.hole):
                msgs.append(f"{part.ref} {p.name} at {p.hole} is outside the grid")
            if p.hole in pin_at:
                other = pin_at[p.hole]
                msgs.append(f"{part.ref} {p.name} and {other[0].ref} {other[1].name} share hole {p.hole}")
            pin_at[p.hole] = (part, p)

    bare_at: dict[Hole, Wire] = {}
    for w in wires:
        if any(not inside(h) for h in w.pts):
            msgs.append(f"{_desc(w)} runs outside the grid")
        for a, b in zip(w.pts, w.pts[1:]):
            if a == b:
                msgs.append(f"{_desc(w)} has a zero-length segment at {a}")
            elif a[0] != b[0] and a[1] != b[1]:
                msgs.append(f"{_desc(w)} has a diagonal segment {a} -> {b}")
        if not w.bare and len(w.pts) > 3:
            msgs.append(f"{_desc(w)} has {len(w.pts) - 2} bends (at most one)")
        if w.bare:
            for h in path(w):
                if h in pin_at and pin_at[h][1].net != w.net:
                    part, p = pin_at[h]
                    msgs.append(f"short: {_desc(w)} touches {part.ref} {p.name} ({p.net}) at {h}")
                if h in bare_at and bare_at[h].net != w.net:
                    msgs.append(f"short: {_desc(w)} and {_desc(bare_at[h])} share hole {h}")
                bare_at.setdefault(h, w)

    for w in wires:
        if w.bare:
            continue
        for end in (w.pts[0], w.pts[-1]):
            pin = pin_at.get(end)
            bw = bare_at.get(end)
            if pin and pin[1].net == w.net or not pin and bw and bw.net == w.net:
                continue
            if pin or bw:
                got = f"{pin[0].ref} {pin[1].name} ({pin[1].net})" if pin else _desc(bw)
                msgs.append(f"short: {_desc(w)} ends on {got} at {end}")
            else:
                msgs.append(f"{_desc(w)} is dangling at {end}")

    # connectivity: union-find over holes
    parent: dict[Hole, Hole] = {}

    def find(h: Hole) -> Hole:
        parent.setdefault(h, h)
        while parent[h] != h:
            parent[h] = parent[parent[h]]
            h = parent[h]
        return h

    for w in wires:
        hs = path(w) if w.bare else [w.pts[0], w.pts[-1]]
        for a, b in zip(hs, hs[1:]):
            parent[find(a)] = find(b)
    nets: dict[str, list] = {}
    for part in parts:
        for p in part.pins:
            if p.net is not None:
                nets.setdefault(p.net, []).append((part, p))
    for net, members in sorted(nets.items()):
        groups: dict[Hole, list[str]] = {}
        for part, p in members:
            groups.setdefault(find(p.hole), []).append(f"{part.ref} {p.name}")
        if len(groups) > 1:
            msgs.append(f"net {net} is not connected: " + " | ".join(", ".join(g) for g in groups.values()))

    # bodies
    for i, a in enumerate(parts):
        c0, r0, c1, r1 = a.body
        if c0 < OUTLINE[0] or r0 < OUTLINE[1] or c1 > OUTLINE[2] or r1 > OUTLINE[3]:
            msgs.append(f"{a.ref} sticks off the board: {a.body}")
        for mc, mr in MOUNT_HOLES:
            dx = max(c0 - mc, 0, mc - c1)
            dy = max(r0 - mr, 0, mr - r1)
            if (dx * dx + dy * dy) ** .5 < MOUNT_CLEAR:
                msgs.append(f"{a.ref} is too close to the mounting hole at {(mc, mr)}")
        for b in parts[i + 1:]:
            if a.body[0] < b.body[2] - 1e-9 and b.body[0] < a.body[2] - 1e-9 and \
                    a.body[1] < b.body[3] - 1e-9 and b.body[1] < a.body[3] - 1e-9:
                msgs.append(f"{a.ref} and {b.ref} overlap")
    return msgs


def crossings(parts: Sequence[Part], wires: Sequence[Wire]) -> list[Hole]:
    """Holes where an insulated wire passes over a bare wire of another net (its own ends excluded)."""
    bare: dict[Hole, set[str]] = {}
    for w in wires:
        if w.bare:
            for h in path(w):
                bare.setdefault(h, set()).add(w.net)
    out = set()
    for w in wires:
        if not w.bare:
            for h in path(w)[1:-1]:
                if bare.get(h, set()) - {w.net}:
                    out.add(h)
    return sorted(out)
