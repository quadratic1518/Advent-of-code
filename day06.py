#!/usr/bin/env python3
"""Advent of Code 2026 - Day 6: Obscured Airfield (parts 1 and 2)

Lines look like "7-8" or "5-7,6,2": a light and the lights it is wired to.
The wires form an n x n grid. The middle light is the one at distance n-1
(the same as (n-1)/2 + (n-1)/2) from all four corners.

Part 2: orient the grid so lights 1, 2, 3 sit at fixed coordinates, then report
the coordinates of a given light (default 2026).

Usage: python3 day06.py input.txt   (or pipe text in)
"""
import sys
from collections import defaultdict, deque
from math import isqrt


def bfs(adj, start):
    dist = {start: 0}
    q = deque([start])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def parse(text):
    adj = defaultdict(set)
    for line in text.split():
        a, rest = line.split("-")
        for b in rest.split(","):
            adj[a].add(b)
            adj[b].add(a)
    return adj


def middle(text):
    adj = parse(text)
    n = isqrt(len(adj))
    assert n * n == len(adj), "not a square grid"
    corners = [u for u in adj if len(adj[u]) == 2]
    assert len(corners) == 4
    dists = [bfs(adj, c) for c in corners]
    mids = [u for u in adj if all(d[u] == n - 1 for d in dists)]
    assert len(mids) == 1
    return mids[0]


def local_coords(adj):
    """Grid coordinates (x, y) with one corner at (0,0), up to flips/rotation."""
    n = isqrt(len(adj))
    corners = [u for u in adj if len(adj[u]) == 2]
    a = corners[0]
    da = bfs(adj, a)
    b = next(c for c in corners if da[c] == n - 1)  # adjacent corner
    db = bfs(adj, b)
    return {u: ((da[u] - db[u] + n - 1) // 2, (da[u] + db[u] - (n - 1)) // 2)
            for u in adj}


def locate(text, targets, query):
    """targets: {light id: (x, y)} for three lights; returns coords of query."""
    adj = parse(text)
    pos = local_coords(adj)
    ids = list(targets)
    for m in ((1, 0, 0, 1), (1, 0, 0, -1), (-1, 0, 0, 1), (-1, 0, 0, -1),
              (0, 1, 1, 0), (0, 1, -1, 0), (0, -1, 1, 0), (0, -1, -1, 0)):
        def tr(p):
            return (m[0] * p[0] + m[1] * p[1], m[2] * p[0] + m[3] * p[1])
        t0 = tr(pos[ids[0]])
        off = (targets[ids[0]][0] - t0[0], targets[ids[0]][1] - t0[1])
        def place(i):
            q = tr(pos[i])
            return (q[0] + off[0], q[1] + off[1])
        if all(place(i) == targets[i] for i in ids):
            return place(query)
    raise ValueError("no orientation fits")


if __name__ == "__main__":
    text = open(sys.argv[1]).read() if len(sys.argv) > 1 else sys.stdin.read()
    print("Part 1:", middle(text))
    t = {"1": (47, 30), "2": (29, 59), "3": (56, 35)}
    print("Part 2:", "%d,%d" % locate(text, t, "2026"))
