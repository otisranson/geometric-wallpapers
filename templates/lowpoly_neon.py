from .base import *


class LowpolyNeon(Template):
    """A shaken grid, each cell cut into two facets."""
    name, background, seed = 'lowpoly-neon', '#0a0614', 2
    palette = ['#0a0614', '#1d1145', '#5b1a7a', '#b3246f', '#1b6f9c']

    def layout(self):
        s, jit, g, r = 150, 55, {}, self.rng
        for j in range(-1, int(self.h // s) + 3):
            for i in range(-1, int(self.w // s) + 3): g[i, j] = (i * s + r.uniform(-jit, jit), j * s + r.uniform(-jit, jit))
        for i, j in list(g):
            if (i + 1, j + 1) not in g: continue
            a, b, c, d = g[i, j], g[i + 1, j], g[i, j + 1], g[i + 1, j + 1]
            for p in ([(a, b, c), (b, d, c)] if r.random() < .5 else [(a, b, d), (a, d, c)]):
                x, y = (sum(v) / 3 for v in zip(*p))
                to = r.choice([BLACK, WHITE])
                color = mix(self.grad(x, y), to, r.uniform(0, .11))
                yield Slot(x, y, s * .5, 'triangle', color, math.atan2(p[0][1] - y, p[0][0] - x) + math.pi / 2, corners=list(p))

    def pose(self, s, t): return Pose(light=1 + .16 * self.wave(s, t))
