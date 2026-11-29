#!/usr/bin/env python3
"""The octagon, modeled. Run it to see it turn: octagon.py terminal, or octagon.py png"""
import math
from solid import Solid, main, regular, rgb


class Octagon(Solid):
    """Eight sides. Tiles with small square gaps at the corners."""
    name, sides = 'octagon', 8
    color = rgb('#fb7185')
    outline = regular(8, math.pi / 8)

    @classmethod
    def place(cls, i, j, s):
        return cls.ring(i * s, j * s, s * .5412)


if __name__ == '__main__': main(Octagon)
