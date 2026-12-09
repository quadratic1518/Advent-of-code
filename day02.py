#!/usr/bin/env python3
"""Advent of Code 2026 - Day 2: Fulminating Farmland

Waypoints repeat as r o y g b v. The robot starts on red and each instruction
sends it to the next waypoint of that colour (same colour = full loop of 6).

Part 1: total distance following the program as given.
Part 2: rearrange the instructions so every move is as long as possible
        (greedy: always take the remaining colour with the longest move).

Usage:
    python3 day02.py input.txt
    echo "obbvb" | python3 day02.py
"""
import sys
from collections import Counter

ORDER = "roygbv"


def step(pos, color):
    """Distance from position index `pos` to the next waypoint of `color`."""
    return (ORDER.index(color) - pos) % 6 or 6


def part1(program):
    pos = total = 0
    for color in program:
        total += step(pos, color)
        pos = ORDER.index(color)
    return total


def part2(program):
    remaining = Counter(program)
    pos = total = 0
    for _ in range(len(program)):
        # pick the available colour giving the longest move
        color = max((c for c in ORDER if remaining[c] > 0),
                    key=lambda c: step(pos, c))
        total += step(pos, color)
        remaining[color] -= 1
        pos = ORDER.index(color)
    return total


def main():
    text = open(sys.argv[1]).read() if len(sys.argv) > 1 else sys.stdin.read()
    program = "".join(ch for ch in text if ch in ORDER)
    print("Part 1:", part1(program))
    print("Part 2:", part2(program))


if __name__ == "__main__":
    main()
