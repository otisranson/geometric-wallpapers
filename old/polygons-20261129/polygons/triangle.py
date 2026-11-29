#!/usr/bin/env python3
"""The triangle, modeled. Run it to see it turn: triangle.py terminal, or triangle.py png"""
from solid import Solid, main, regular, rgb


class Triangle(Solid):
    """Three sides. Alternates up and down to tile edge to edge."""
    name, sides = 'triangle', 3
    color = rgb('#e95420')
    outline = regular(3)

    @classmethod
    def place(cls, i, j, s):
        a = s * 1.52
        h, x = a * .866, i * a / 2
        y = j * h
        if (i + j) % 2 == 0: return [(x, y + h), (x + a / 2, y), (x + a, y + h)]
        return [(x, y), (x + a, y), (x + a / 2, y + h)]


if __name__ == '__main__': main(Triangle)
