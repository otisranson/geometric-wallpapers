from .base import *


class HexGrid(Template):
    """A honeycomb that fades in from the left along a wavy edge."""
    name, background, seed = 'hex-grid', '#0a0f14', 9
    palette = ['#1d4ed8', '#0e7490', '#14b8a6', '#84cc16', '#facc15']

    def layout(self):
        r, gap, dx = 52, 5, 52 * math.sqrt(3)
        for j in range(-1, int(self.h / (1.5 * r)) + 2):
            for i in range(-1, int(self.w / dx) + 2):
                x, y = i * dx + j % 2 * dx / 2, j * 1.5 * r
                f = max(0, min(1, (x / self.w + .25 * math.sin(y / 170) - .35) * 1.4))
                c, h = self.grad(x, y), self.rng.random()
                color = mix(rgb('#0c1218'), c, f * (.08 + .55 * h ** 3))
                yield Slot(x, y, r - gap, 'hexagon', mix(color, c, f * .06), height=4 + 16 * f * h ** 3, glow=f, spark=h,
                           corners=[(x + (r - gap) * a, y + (r - gap) * b) for a, b in regular(6)])

    def even(self):
        pick = {}
        for cell, x, y, corners in self.honeycomb(52):
            h = pick.setdefault(cell, self.rng.random())
            f = max(0, min(1, (x / self.w + .25 * math.sin(y / 170) - .35) * 1.4))
            c = self.grad(x, y)
            color = mix(mix(rgb('#0c1218'), c, f * (.08 + .55 * h ** 3)), c, f * .06)
            yield self.put(Slot(x, y, 52, 'hexagon', color, height=4 + 16 * f * h ** 3, corners=corners, glow=f, spark=h), cell)

    def pose(self, s, t):
        v = self.wave(s, t)
        return Pose(4 * s.glow * (1 + v), light=1 + .25 * s.glow * v)
