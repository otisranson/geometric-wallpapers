import math
from .base import WHITE, Run, mix


class Bolt(Run):
    """A lightning bolt: jagged, thinning toward its end, with a white-hot core."""
    name, kind = 'bolt', 'path'
    sample = [(-1, -.15), (-.45, .2), (-.1, -.3), (.35, .15), (.6, -.1), (1, .25)]

    def shapes(self, pose):
        s, p = self.slot, self.points()
        w = s.width if s.path else s.r * .22
        z, c = s.height * .5 + pose.lift, tuple(v * pose.light for v in s.color)
        n = len(p) - 1
        for k, (a, b) in enumerate(zip(p, p[1:])):
            taper = 1 - .6 * k / max(1, n)               # thinner toward the end
            seg = [(a[0], a[1], z), (b[0], b[1], z)]
            yield 'line', seg, w * 2.2 * taper, c
            yield 'line', seg, w * taper, mix(c, WHITE, .65)
