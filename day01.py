#!/usr/bin/env python3
"""Advent of Code 2026 - Day 1: Dusty Shed

Input: container IDs, one per line.
Part 1: product of the three most common IDs.
Part 2: product of the three least common IDs.

Usage:
    python3 day01.py input.txt
    cat input.txt | python3 day01.py
    python3 day01.py            # no input given: reads stdin until Ctrl-D
"""
import sys
from collections import Counter
from math import prod


def solve(text):
    ids = [int(tok) for tok in text.split()]
    ranked = Counter(ids).most_common()  # sorted by count, highest first
    part1 = prod(n for n, _ in ranked[:3])
    part2 = prod(n for n, _ in ranked[-3:])
    return part1, part2


def main():
    text = open(sys.argv[1]).read() if len(sys.argv) > 1 else sys.stdin.read()
    p1, p2 = solve(text)
    print("Part 1:", p1)
    print("Part 2:", p2)


if __name__ == "__main__":
    main()
