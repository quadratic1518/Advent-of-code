#!/usr/bin/env python3
"""Advent of Code 2026 - Day 7: Lava Flows (parts 1 and 2)

Instructions:
  X is at 123,456
  Y is -2,+8 from X
  Z is between X and Y
Every location is a vector. "from" lines say  Y = X + d  and "between" lines
say  2Z = X + Y. Together they form a system of linear equations, which is
solved exactly (fractions): "from" lines are merged with a weighted
union-find, then the "between" equations are solved by Gaussian elimination.
(Plain "follow the chain" is enough for part 1, but part 2's X only follows
from combining several equations.)

Part 1: coordinates of SHOVEL.   Part 2: coordinates of X.

Usage: python3 day07.py input.txt [TARGET]
"""
import re
import sys
from fractions import Fraction


def solve_all(text):
    at, frm, btw = [], [], []
    for line in text.splitlines():
        line = line.strip()
        if m := re.fullmatch(r"(\w+) is at (-?\d+),(-?\d+)", line):
            at.append((m[1], (Fraction(m[2]), Fraction(m[3]))))
        elif m := re.fullmatch(r"(\w+) is ([+-]\d+),([+-]\d+) from (\w+)", line):
            frm.append((m[1], (Fraction(m[2]), Fraction(m[3])), m[4]))
        elif m := re.fullmatch(r"(\w+) is between (\w+) and (\w+)", line):
            btw.append((m[1], m[2], m[3]))

    # weighted union-find: pos[n] = pos[root(n)] + off[n]
    parent, off = {}, {}

    def find(n):
        parent.setdefault(n, n)
        off.setdefault(n, (Fraction(0), Fraction(0)))
        if parent[n] == n:
            return n, off[n]
        r, ro = find(parent[n])
        off[n] = (off[n][0] + ro[0], off[n][1] + ro[1])
        parent[n] = r
        return r, off[n]

    for n, d, o in frm:  # n = o + d
        rn, on = find(n)
        ro, oo = find(o)
        if rn != ro:
            # pos[rn] + on = pos[ro] + oo + d
            parent[rn] = ro
            off[rn] = (oo[0] + d[0] - on[0], oo[1] + d[1] - on[1])

    value = {}  # root -> vector
    for n, p in at:
        r, o = find(n)
        value[r] = (p[0] - o[0], p[1] - o[1])

    # equations: sum coef[root] * pos[root] = const  (vectors)
    eqs = []
    for n, a, b in btw:
        coef, const = {}, [Fraction(0), Fraction(0)]
        for name, k in ((n, 2), (a, -1), (b, -1)):
            r, o = find(name)
            coef[r] = coef.get(r, Fraction(0)) + Fraction(k)
            const[0] -= k * o[0]
            const[1] -= k * o[1]
        eqs.append(({r: c for r, c in coef.items() if c}, const))

    # Gaussian elimination (exact, sparse). Rows: {root: coef}, rhs vector.
    rows = []
    for coef, const in eqs:
        c = dict(coef)
        rhs = [const[0], const[1]]
        for r in list(c):
            if r in value:  # substitute known roots
                k = c.pop(r)
                rhs[0] -= k * value[r][0]
                rhs[1] -= k * value[r][1]
        if c:
            rows.append((c, rhs))

    pivots = {}  # root -> (row dict, rhs) with row[root] == 1
    for c, rhs in rows:
        c = dict(c)
        rhs = list(rhs)
        for p, (pc, prhs) in pivots.items():  # reduce by existing pivots
            if p in c:
                k = c.pop(p)
                for r, v in pc.items():
                    if r != p:
                        c[r] = c.get(r, 0) - k * v
                        if c[r] == 0:
                            del c[r]
                rhs[0] -= k * prhs[0]
                rhs[1] -= k * prhs[1]
        if not c:
            continue
        p = next(iter(c))
        k = c[p]
        c = {r: v / k for r, v in c.items()}
        rhs = [rhs[0] / k, rhs[1] / k]
        # eliminate the new pivot from earlier pivot rows
        for q, (qc, qrhs) in pivots.items():
            if p in qc:
                kk = qc.pop(p)
                for r, v in c.items():
                    if r != p:
                        qc[r] = qc.get(r, 0) - kk * v
                        if qc[r] == 0:
                            del qc[r]
                qrhs[0] -= kk * rhs[0]
                qrhs[1] -= kk * rhs[1]
        pivots[p] = (c, rhs)

    for p, (c, rhs) in pivots.items():  # rows with only the pivot are solved
        if len(c) == 1:
            value[p] = (rhs[0], rhs[1])

    def get(n):
        r, o = find(n)
        if r not in value:
            return None
        return (value[r][0] + o[0], value[r][1] + o[1])

    return get


def fmt(p):
    return "unknown" if p is None else f"{p[0]},{p[1]}"


if __name__ == "__main__":
    get = solve_all(open(sys.argv[1]).read())
    if len(sys.argv) > 2:
        print(sys.argv[2] + ":", fmt(get(sys.argv[2])))
    else:
        print("Part 1:", fmt(get("SHOVEL")))
        print("Part 2:", fmt(get("X")))
