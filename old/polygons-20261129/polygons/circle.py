#!/usr/bin/env python3
"""The circle, modeled. Run it to see it turn: circle.py terminal, or circle.py png"""
from solid import Solid, main, regular, rgb


class Circle(Solid):
    """A 24-sided polygon, close enough to round."""
    name, sides = 'circle', 24
    color = rgb('#60a5fa')
    outline = regular(24)

    @classmethod
    def place(cls, i, j, s):
        # staggered rows; they touch but cannot tile
        return cls.ring((i + j % 2 / 2) * s * 1.0746, j * s * .9306, s * .5)


if __name__ == '__main__': main(Circle)
