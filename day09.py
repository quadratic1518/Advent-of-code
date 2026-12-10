#!/usr/bin/env python3
"""Advent of Code 2026 - Day 9: Peaceful Parlor (parts 1 and 2)

Grid tiles: '#' obstruction, '.' damaged trace (unknown shape), and the traces
| - F 7 L J. Every trace connects in exactly two directions and connections
must be mutual. Each tile keeps a set of candidate shapes; shapes that cannot
fit their neighbours are removed until nothing changes (arc consistency).
Tiles left with exactly one candidate are "deduced". Print time of a trace is
base * (1 + row + 1000 * col).

Part 2: every non-obstruction tile must be a trace and all traces must form ONE
closed loop. Modelled as SAT: one variable per edge between adjacent tiles,
each tile has exactly two chosen edges, edges are consistent with the known
shapes, and whenever the solver returns several separate loops we add a
"cut" clause (some edge must leave that loop's tiles) and solve again.
Needs: pip install python-sat

Usage: python3 day09.py input.txt
"""
import sys

U, D, L_, R = (-1, 0), (1, 0), (0, -1), (0, 1)
SHAPES = {"|": {U, D}, "-": {L_, R}, "F": {D, R}, "7": {D, L_},
          "L": {U, R}, "J": {U, L_}}
COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
OPP = {U: D, D: U, L_: R, R: L_}
DIRS = (U, D, L_, R)


def deduce(text):
    g = [l for l in text.split() if l]
    h, w = len(g), len(g[0])
    cand = {}
    for r in range(h):
        for c in range(w):
            ch = g[r][c]
            cand[(r, c)] = set(SHAPES) if ch == "." else {ch}

    def conns(s):
        return SHAPES.get(s, set())  # '#' has no connections

    def neighbour_options(r, c, d):
        """Which connection states the neighbour in direction d could be in."""
        n = (r + d[0], c + d[1])
        if n not in cand:
            return set()            # outside the board: nothing there
        return {OPP[d] in conns(s) for s in cand[n]}

    changed = True
    while changed:
        changed = False
        for (r, c), cs in cand.items():
            if g[r][c] in "#":
                continue
            for s in list(cs):
                ok = True
                for d in DIRS:
                    opts = neighbour_options(r, c, d)
                    want = d in conns(s)
                    if want and True not in opts:
                        ok = False
                    if not want and False not in opts and opts:
                        ok = False
                    if not want and not opts:
                        pass        # edge of board and we don't connect: fine
                    if not ok:
                        break
                if not ok:
                    cs.discard(s)
                    changed = True
    return g, cand


def total(text):
    g, cand = deduce(text)
    t = 0
    for (r, c), cs in cand.items():
        if len(cs) == 1 and g[r][c] != "#":
            (s,) = cs
            t += COST[s] * (1 + r + 1000 * c)
    return t


def shape_of(conn):
    for s, d in SHAPES.items():
        if d == conn:
            return s


def repair(text):
    """Return the fully repaired grid (list of strings) forming one loop."""
    from itertools import combinations
    from pysat.solvers import Cadical153

    g = [l for l in text.split() if l]
    h, w = len(g), len(g[0])
    cells = [(r, c) for r in range(h) for c in range(w) if g[r][c] != "#"]
    cellset = set(cells)
    var = {}

    def edge(a, b):
        k = (a, b) if a < b else (b, a)
        if k not in var:
            var[k] = len(var) + 1
        return var[k]

    incident = {p: [] for p in cells}
    for r, c in cells:
        for d in (D, R):
            n = (r + d[0], c + d[1])
            if n in cellset:
                v = edge((r, c), n)
                incident[(r, c)].append(v)
                incident[n].append(v)

    clauses = []
    for p in cells:
        vs = incident[p]
        if len(vs) < 2:
            raise ValueError("a trace tile has fewer than two usable neighbours")
        clauses.append(vs[:])                       # at least 2 of n
        for v in vs:
            clauses.append([x for x in vs if x != v])
        for a, b, c3 in combinations(vs, 3):        # at most 2
            clauses.append([-a, -b, -c3])
        ch = g[p[0]][p[1]]
        if ch in SHAPES:                            # known shape: fix edges
            for d in DIRS:
                n = (p[0] + d[0], p[1] + d[1])
                if n in cellset:
                    clauses.append([edge(p, n)] if d in SHAPES[ch] else [-edge(p, n)])

    solver = Cadical153(bootstrap_with=clauses)
    while True:
        if not solver.solve():
            raise ValueError("no single loop exists")
        model = set(v for v in solver.get_model() if v > 0)
        nbr = {p: [] for p in cells}
        for (a, b), v in var.items():
            if v in model:
                nbr[a].append(b)
                nbr[b].append(a)
        seen, comps = set(), []
        for p in cells:
            if p in seen:
                continue
            comp, st = [], [p]
            seen.add(p)
            while st:
                u = st.pop()
                comp.append(u)
                for v in nbr[u]:
                    if v not in seen:
                        seen.add(v)
                        st.append(v)
            comps.append(comp)
        if len(comps) == 1:
            break
        for comp in comps:                          # cut clause per loop
            cs = set(comp)
            cut = [v for (a, b), v in var.items() if (a in cs) != (b in cs)]
            solver.add_clause(cut)
    out = []
    for r in range(h):
        row = ""
        for c in range(w):
            if g[r][c] == "#":
                row += "#"
            else:
                conn = {(n[0] - r, n[1] - c) for n in nbr[(r, c)]}
                row += shape_of(conn)
        out.append(row)
    return out


def total2(text):
    grid = repair(text)
    return sum(COST[ch] * (1 + r + 1000 * c)
               for r, row in enumerate(grid) for c, ch in enumerate(row)
               if ch in COST)


if __name__ == "__main__":
    text = open(sys.argv[1]).read()
    print("Part 1:", total(text))
    print("Part 2:", total2(text))
