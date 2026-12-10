#!/usr/bin/env python3
"""Advent of Code 2026 - Day 10: Icy Expanse (parts 1 and 2)

Regions are separated by blank lines; '#' crystal, '.' path, '@' robot,
'S' shelter.

Part 1: robots are moved one at a time. Cost of a region = cheapest assignment
of robots to distinct shelters (BFS path lengths). Answer = product of costs.

Part 2 (broadcast): one instruction moves every robot in the region at once
(a robot that cannot move stays). Find the shortest instruction sequence that
leaves every robot in a shelter.
In this puzzle every region splits into walled-off compartments holding one
robot and one shelter each, so robots never block one another. A region is
then "find the shortest word accepted by several small automata at once":
solved with A*, using exact solutions of every group of up to 3 compartments
(pattern databases, max of them) as an admissible heuristic.
(If a region had robots sharing a maze, use the bit-mask BFS idea instead;
this script refuses such regions rather than guess.)

Usage: python3 day10.py input.txt
"""
import heapq
import sys
from collections import deque
from functools import lru_cache
from itertools import combinations
from math import prod

import numpy as np

DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


# ---------------------------------------------------------------- part 1
def bfs(g, start):
    h, w = len(g), len(g[0])
    dist = {start: 0}
    q = deque([start])
    while q:
        r, c = q.popleft()
        for dr, dc in DIRS:
            n = (r + dr, c + dc)
            if (0 <= n[0] < h and 0 <= n[1] < w and g[n[0]][n[1]] != "#"
                    and n not in dist):
                dist[n] = dist[(r, c)] + 1
                q.append(n)
    return dist


def region_cost(g):
    robots = [(r, c) for r, row in enumerate(g) for c, ch in enumerate(row) if ch == "@"]
    shelters = [(r, c) for r, row in enumerate(g) for c, ch in enumerate(row) if ch == "S"]
    INF = float("inf")
    d = [[bfs(g, rb).get(s, INF) for s in shelters] for rb in robots]

    @lru_cache(None)
    def best(i, used):
        if i == len(robots):
            return 0
        res = INF
        for j in range(len(shelters)):
            if not used >> j & 1 and d[i][j] < INF:
                res = min(res, d[i][j] + best(i + 1, used | 1 << j))
        return res

    return best(0, 0)


def solve(text):
    regions = [r.splitlines() for r in text.strip().split("\n\n")]
    costs = [region_cost(r) for r in regions]
    return costs, prod(costs)


# ---------------------------------------------------------------- part 2
def compartments(g):
    """Split a region into connected components -> list of automata."""
    h, w = len(g), len(g[0])
    seen, comps = set(), []
    for r in range(h):
        for c in range(w):
            if g[r][c] != "#" and (r, c) not in seen:
                cells, q = [], deque([(r, c)])
                seen.add((r, c))
                while q:
                    p = q.popleft()
                    cells.append(p)
                    for dr, dc in DIRS:
                        n = (p[0] + dr, p[1] + dc)
                        if g[n[0]][n[1]] != "#" and n not in seen:
                            seen.add(n)
                            q.append(n)
                comps.append(cells)
    autos = []
    for cells in comps:
        idx = {p: i for i, p in enumerate(cells)}
        robots = [idx[p] for p in cells if g[p[0]][p[1]] == "@"]
        shel = [idx[p] for p in cells if g[p[0]][p[1]] == "S"]
        if len(robots) != 1 or len(shel) != 1:
            raise ValueError("compartment without exactly one robot and one shelter")
        nxt = []
        for dr, dc in DIRS:
            nxt.append([idx.get((p[0] + dr, p[1] + dc), idx[p]) for p in cells])
        autos.append((len(cells), robots[0], shel[0], nxt))
    return autos


def pdb(autos, group):
    """Exact shortest word length to the goal for the product of `group`."""
    sizes = [autos[i][0] for i in group]
    INF = 10 ** 9
    dist = np.full(sizes, INF, dtype=np.int32)
    dist[tuple(autos[i][2] for i in group)] = 0
    grids = np.ix_(*[np.arange(s) for s in sizes])
    while True:
        best = dist
        for d in range(4):
            sel = tuple(np.asarray(autos[i][3][d])[g_]
                        for i, g_ in zip(group, grids))
            best = np.minimum(best, dist[sel] + 1)
        if np.array_equal(best, dist):
            return dist
        dist = best


def broadcast(g, k=3):
    autos = compartments(g)
    n = len(autos)
    start = tuple(a[1] for a in autos)
    goal = tuple(a[2] for a in autos)
    kk = min(k, n)
    tables = []
    for grp in combinations(range(n), kk):
        t = pdb(autos, grp)
        tables.append((grp, t.ravel().tolist(), [autos[i][0] for i in grp]))
    # flatten index helpers
    def h(state):
        best = 0
        for grp, flat, sz in tables:
            idx = 0
            for i, s in zip(grp, sz):
                idx = idx * s + state[i]
            v = flat[idx]
            if v > best:
                best = v
        return best

    nxts = [[a[3][d] for a in autos] for d in range(4)]
    g0 = {start: 0}
    heap = [(h(start), 0, start)]
    closed = set()
    while heap:
        f, gc, s = heapq.heappop(heap)
        if s in closed:
            continue
        if s == goal:
            return gc
        closed.add(s)
        for d in range(4):
            nd = nxts[d]
            t = tuple(nd[i][s[i]] for i in range(n))
            if t in closed:
                continue
            ng = gc + 1
            if g0.get(t, 10 ** 9) > ng:
                g0[t] = ng
                heapq.heappush(heap, (ng + h(t), ng, t))
    raise ValueError("unsolvable")


def solve2(text):
    regions = [r.splitlines() for r in text.strip().split("\n\n")]
    costs = [broadcast(r) for r in regions]
    return costs, prod(costs)


if __name__ == "__main__":
    text = open(sys.argv[1]).read()
    c1, a1 = solve(text)
    print("Part 1 region costs:", c1)
    print("Part 1:", a1)
    c2, a2 = solve2(text)
    print("Part 2 region costs:", c2)
    print("Part 2:", a2)


