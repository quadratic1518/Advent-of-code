#!/usr/bin/env python3
"""Advent of Code 2026 - Day 3: Foggy Forest

Input: a grid where '#' is a tree and '.' is ground.
Part 1: count squares whose 4 corners are trees and whose sides are grid-aligned.
Part 2: count squares at ANY rotation.

Usage:
    python3 day03.py input.txt
    cat input.txt | python3 day03.py
"""
import sys


def parse(text):
    return {(r, c)
            for r, line in enumerate(text.split())
            for c, ch in enumerate(line) if ch == "#"}


def part1(trees):
    """For each tree as the top-left corner and each side length k."""
    rows = max(r for r, _ in trees) + 1
    cols = max(c for _, c in trees) + 1
    size = max(rows, cols)
    count = 0
    for r, c in trees:
        for k in range(1, size):
            if (r, c + k) in trees and (r + k, c) in trees and (r + k, c + k) in trees:
                count += 1
    return count


def part2(trees):
    """Treat every ordered pair of trees as one side of a square, rotate it
    90 degrees to find the other two corners. Each square is found 4 times
    (once per side), so divide by 4."""
    count = 0
    for r1, c1 in trees:
        for r2, c2 in trees:
            if (r1, c1) == (r2, c2):
                continue
            dr, dc = r2 - r1, c2 - c1
            if (r2 - dc, c2 + dr) in trees and (r1 - dc, c1 + dr) in trees:
                count += 1
    return count // 4


def main():
    text = open(sys.argv[1]).read() if len(sys.argv) > 1 else sys.stdin.read()
    trees = parse(text)
    print("Part 1:", part1(trees))
    print("Part 2:", part2(trees))


if __name__ == "__main__":
    main()
