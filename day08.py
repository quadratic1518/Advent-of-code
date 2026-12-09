#!/usr/bin/env python3
"""Advent of Code 2026 - Day 8: Word Pass (parts 1 and 2)

Step N copies the N letters starting at the Nth letter (1-indexed), reversed,
to the end of the string. Extend the seed until the password is inside it.

Part 2: the start is +100000000000000, far too big to build, so each letter is
found by walking back through the steps (see char_at).

Usage: python3 day08.py SEED START LENGTH     e.g. python3 day08.py abcde 60 8
"""
import sys


def password(seed, start, length):
    s = seed
    n = 1
    while len(s) < start - 1 + length:
        s += s[n - 1:2 * n - 1][::-1]
        n += 1
    return s[start - 1:start - 1 + length]


from math import isqrt

OFFSET = 100000000000000


def char_at(seed, p):
    """Letter at 0-indexed position p of the infinitely extended string."""
    l0 = len(seed)
    while p >= l0:
        # step n appended positions [L(n-1), L(n)), where L(n) = l0 + n(n+1)/2
        n = max(1, isqrt(2 * (p - l0)))
        while l0 + n * (n + 1) // 2 <= p:
            n += 1
        while n > 1 and l0 + (n - 1) * n // 2 > p:
            n -= 1
        k = p - (l0 + (n - 1) * n // 2)   # offset inside the appended block
        p = 2 * n - 2 - k                 # reversed copy of letters n-1 .. 2n-2
    return seed[p]


def password_big(seed, start, length):
    return "".join(char_at(seed, start - 1 + i) for i in range(length))


if __name__ == "__main__":
    seed, start, length = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    print("Part 1:", password(seed, start, length))
    print("Part 2:", password_big(seed, start + OFFSET, length))
