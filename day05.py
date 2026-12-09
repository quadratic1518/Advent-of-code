#!/usr/bin/env python3
"""Advent of Code 2026 - Day 5: Rhythmic Factory (parts 1 and 2)

Fancy microwave: start at 0, press at most 3 buttons, sum every distinct
reachable value.
Part 2: any number of presses, screen limited to 4 digits (a button that
would overflow does nothing).

Usage: python3 day05.py "[9] [3] [0->4] [/3]"   (or pipe the button list in)
"""
import re
import sys


def press(v, b):
    if b.isdigit():
        return int(str(v) + b) if v else int(b)
    if b == "oct":
        return int(oct(v)[2:])
    if b == "bksp":
        return int(str(v)[:-1] or 0)
    if b.startswith("*"):
        return v * int(b[1:])
    if b.startswith("/"):
        return v // int(b[1:])
    if "->" in b:
        a, c = b.split("->")
        return int(str(v).replace(a, c))
    raise ValueError(b)


def reachable(buttons, presses=3):
    seen = {0}
    frontier = {0}
    for _ in range(presses):
        frontier = {press(v, b) for v in frontier for b in buttons}
        seen |= frontier
    return seen


def press_limited(v, b, limit=9999):
    """Part 2: a button that would push the value past 4 digits does nothing."""
    r = press(v, b)
    return r if r <= limit else v


def reachable_any(buttons):
    seen = {0}
    stack = [0]
    while stack:
        v = stack.pop()
        for b in buttons:
            r = press_limited(v, b)
            if r not in seen:
                seen.add(r)
                stack.append(r)
    return seen


def parse(text):
    return re.findall(r"\[([^\]]+)\]", text)


def solve(text, presses=3):
    return sum(reachable(parse(text), presses))


def solve2(text):
    return sum(reachable_any(parse(text)))


if __name__ == "__main__":
    text = " ".join(sys.argv[1:]) or sys.stdin.read()
    print("Part 1:", solve(text))
    print("Part 2:", solve2(text))
