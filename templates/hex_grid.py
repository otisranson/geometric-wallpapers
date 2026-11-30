from .base import *


class HexGrid(Template):
    """A honeycomb that fades in from the left along a wavy edge."""
    name, background, seed = 'hex-grid', '#0a0f14', 9
    palette = ['#1d4ed8', '#0e7490', '#14b8a6', '#84cc16', '#facc15']

    def fade(self, x, y): return max(0, min(1, (x / self.w + .25 * math.sin(y / 170) - .35) * 1.4))

    def tint(self, x, y, f, h):
        base = rgb('#0c1218')
        if self.colors: return mix(base, self.spread(x, y), f * (.45 + .5 * h))
        c = self.grad(x, y)
        return mix(mix(base, c, f * (.08 + .55 * h ** 3)), c, f * .06)

    def ring(self, x, y, f, slot):
        c = self.spread(x, y) if self.colors else self.grad(x, y)
        slot.edge = mix(rgb('#16202a'), c, f * (.95 if self.colors else .55))
        return slot

    def spread(self, x, y):
        """The gradient for --colors: each color gets an equal share of the light the fade lets through, so none is lost in the dark."""
        if not hasattr(self, 'sums'):
            bins = [0.0] * 200
            for i in range(100):
                for j in range(50):
                    u, v = (i + .5) / 100, (j + .5) / 50
                    bins[int((u * .7 + v * .3) * 200)] += self.fade(u * self.w, v * self.h)
            total, self.sums = sum(bins) or 1, [0.0]
            for b in bins: self.sums.append(self.sums[-1] + b / total)
        d = max(0, min(199.999, (x / self.w * .7 + y / self.h * .3) * 200)); k = int(d)
        share = self.sums[k] + (self.sums[k + 1] - self.sums[k]) * (d - k)
        n = len(self.stops)
        return self.ramp((share * n - .5) / max(1, n - 1))

    def layout(self):
        r, gap, dx = 52, 5, 52 * math.sqrt(3)
        for j in range(-1, int(self.h / (1.5 * r)) + 2):
            for i in range(-1, int(self.w / dx) + 2):
                x, y = i * dx + j % 2 * dx / 2, j * 1.5 * r
                f, h = self.fade(x, y), self.rng.random()
                yield self.ring(x, y, f, Slot(x, y, r - gap, 'hexagon', self.tint(x, y, f, h), height=4 + 16 * f * h ** 3, glow=f, spark=h,
                           corners=[(x + (r - gap) * a, y + (r - gap) * b) for a, b in regular(6)]))

    def even(self):
        pick = {}
        for cell, x, y, corners in self.honeycomb(52):
            h = pick.setdefault(cell, self.rng.random())
            f = self.fade(x, y)
            yield self.put(self.ring(x, y, f, Slot(x, y, 52, 'hexagon', self.tint(x, y, f, h), height=4 + 16 * f * h ** 3, corners=corners, glow=f, spark=h)), cell)

    def pose(self, s, t):
        v = self.wave(s, t)
        return Pose(4 * s.glow * (1 + v), light=1 + .25 * s.glow * v)
