#!/usr/bin/env python3
"""The square, modeled. Run it to see it turn: square.py terminal, or square.py png"""
import math
from solid import Solid, main, regular, rgb


class Square(Solid):
    """Four equal sides, in straight rows."""
    name, sides = 'square', 4
    color = rgb('#22d3ee')
    outline = regular(4, math.pi / 4)

    @classmethod
    def place(cls, i, j, s):
        return cls.ring(i * s, j * s, s * .7071)


if __name__ == '__main__': main(Square)
