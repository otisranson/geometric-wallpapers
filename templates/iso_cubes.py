from .base import *


class IsoCubes(Template):
    """Cubes stacked in a honeycomb, a few of them lit."""
    name, background, seed = 'iso-cubes', '#0b0d14', 4
    palette = ['#8b5cf6', '#22d3ee', '#ec4899', '#f59e0b', '#34d399']
    DARK = [rgb('#11131c'), rgb('#16182a'), rgb('#1c1a35')]

    def layout(self):
        r, dx = 74, 74 * math.sqrt(3)
        for j in range(-1, int(self.h / (1.5 * r)) + 2):
            for i in range(-1, int(self.w / dx) + 2):
                x, y = i * dx + j % 2 * dx / 2, j * 1.5 * r
                f = max(0, 1 - math.hypot(x - self.w * .72, y - self.h * .5) / 1500)
                h = self.rng.random()
                t = max(0, min(.9999, x / self.w * .7 + y / self.h * .3)) * 2
                acc = self.rng.choice(self.stops)
                lit = h < .09 * f * 2
                color = mix(mix(self.DARK[int(t)], self.DARK[int(t) + 1], t % 1), acc, .75 if lit else .06 * h)
                yield Slot(x, y, r, 'cube', color, height=r * .3, glow=float(lit), spark=h,
                           corners=[(x + r * a, y + r * b) for a, b in regular(6)])     # the honeycomb cell, for parts that do not fill it

    def even(self):
        pick = {}
        for cell, x, y, corners in self.honeycomb(74):
            h, acc = pick.setdefault(cell, (self.rng.random(), self.rng.choice(self.stops)))
            f = max(0, 1 - math.hypot(x - self.w * .72, y - self.h * .5) / 1500)
            t, lit = max(0, min(.9999, x / self.w * .7 + y / self.h * .3)) * 2, h < .09 * f * 2
            color = mix(mix(self.DARK[int(t)], self.DARK[int(t) + 1], t % 1), acc, .75 if lit else .06 * h)
            yield self.put(Slot(x, y, 74, 'cube', color, height=22, corners=corners, glow=float(lit), spark=h), cell)

    def pose(self, s, t):
        v = self.wave(s, t)
        return Pose(s.glow * 5 * (1 + v), light=1 + (.2 if s.glow else .1) * v)
