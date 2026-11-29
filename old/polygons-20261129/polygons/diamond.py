#!/usr/bin/env python3
"""The diamond, modeled. Run it to see it turn: diamond.py terminal, or diamond.py png"""
from solid import Solid, main, regular, rgb


class Diamond(Solid):
    """A tall rhombus. Tiles in staggered rows."""
    name, sides = 'diamond', 4
    color = rgb('#c084fc')
    outline = [(0, -1), (.62, 0), (0, 1), (-.62, 0)]

    @classmethod
    def place(cls, i, j, s):
        x, y = (i + j % 2 / 2) * s * 1.11, j * s * .9
        return [(x, y - s * .9), (x + s * .555, y), (x, y + s * .9), (x - s * .555, y)]


if __name__ == '__main__': main(Diamond)
