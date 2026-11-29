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

    def even(self):
        """Cut triangles in two, from a corner to the middle of the far side: both halves are always equal."""
        r, w, h = self.rng, self.w, self.h
        a, b, c, d = (0, 0), (w, 0), (w, h), (0, h)
        tris = r.choice([[(a, b, c), (a, c, d)], [(a, b, d), (b, c, d)]])
        for _ in range(max(0, round(math.log2(w * h / (150 * 150 / 2))) - 1)):
            out = []
            for t in tris:
                sides = sorted(range(3), key=lambda k: -math.dist(t[k], t[(k + 1) % 3]))
                k = sides[0 if r.random() < .78 else 1]
                p, q, far = t[k], t[(k + 1) % 3], t[(k + 2) % 3]
                m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
                out += [(p, m, far), (m, q, far)]
            tris = out
        for n, p in enumerate(tris):
            x, y = (sum(v) / 3 for v in zip(*p))
            to = r.choice([BLACK, WHITE])
            yield self.put(Slot(x, y, 50, 'triangle', mix(self.grad(x, y), to, r.uniform(0, .11)), math.atan2(p[0][1] - y, p[0][0] - x) + math.pi / 2, corners=list(p)), n)

    def pose(self, s, t): return Pose(light=1 + .16 * self.wave(s, t))
