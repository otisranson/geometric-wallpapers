#!/usr/bin/env python3
"""The pentagon, modeled. Run it to see it turn: pentagon.py terminal, or pentagon.py png"""
from solid import Solid, main, regular, rgb


class Pentagon(Solid):
    """Five sides. Regular pentagons cannot tile, so they are packed close."""
    name, sides = 'pentagon', 5
    color = rgb('#34d399')
    outline = regular(5)

    @classmethod
    def place(cls, i, j, s):
        # staggered rows; they touch but cannot tile
        return cls.ring((i + j % 2 / 2) * s * 1.0746, j * s * .9306, s * .5)


if __name__ == '__main__': main(Pentagon)
