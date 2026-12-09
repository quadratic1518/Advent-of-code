#!/usr/bin/env python3
"""Advent of Code 2026 - Day 4: Perilous Pier

Each line is a barcode of r/o/y/g/b/v with '?' for unreadable colours.
The printer repeats a list of instructions; find the shortest list (period p)
that matches every known colour. Part 1 = sum of those minimum lengths.
Part 2 = treat the whole file as one barcode (newlines removed).

Usage: python3 day04.py input.txt   (or pipe text in)
"""
import sys


def min_instructions(code):
    for p in range(1, len(code) + 1):
        seen = {}
        ok = True
        for i, ch in enumerate(code):
            if ch == "?":
                continue
            if seen.setdefault(i % p, ch) != ch:
                ok = False
                break
        if ok:
            return p
    return len(code)


def part1(text):
    return sum(min_instructions(l) for l in text.split())


def part2(text):
    """The whole document is really ONE barcode: remove all whitespace."""
    return min_instructions("".join(text.split()))


if __name__ == "__main__":
    text = open(sys.argv[1]).read() if len(sys.argv) > 1 else sys.stdin.read()
    print("Part 1:", part1(text))
    print("Part 2:", part2(text))
