#!/usr/bin/env python3
"""The star, modeled. Run it to see it turn: star.py terminal, or star.py png"""
from solid import Solid, main, regular, rgb


class Star(Solid):
    """Five points. The only concave one, so its sides can hide each other."""
    name, sides = 'star', 10
    color = rgb('#f59e0b')
    outline = [(x * r, y * r) for (x, y), r in zip(regular(10), (1, .45) * 5)]

    @classmethod
    def place(cls, i, j, s):
        # staggered rows; they touch but cannot tile
        return cls.ring((i + j % 2 / 2) * s * 1.0746, j * s * .9306, s * .55)


if __name__ == '__main__': main(Star)
