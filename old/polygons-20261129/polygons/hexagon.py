#!/usr/bin/env python3
"""The hexagon, modeled. Run it to see it turn: hexagon.py terminal, or hexagon.py png"""
from solid import Solid, main, regular, rgb


class Hexagon(Solid):
    """Six sides, tiling like a honeycomb."""
    name, sides = 'hexagon', 6
    color = rgb('#facc15')
    outline = regular(6)

    @classmethod
    def place(cls, i, j, s):
        return cls.ring((i + j % 2 / 2) * s * 1.0746, j * s * .9306, s * .6204)


if __name__ == '__main__': main(Hexagon)
