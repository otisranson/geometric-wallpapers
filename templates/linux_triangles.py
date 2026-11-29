from .base import *


class LinuxTriangles(Template):
    """Rows of up and down triangles, lit along a diagonal band."""
    name, background, seed, pitch = 'linux-triangles', '#1a0f19', 7, 20
    palette = ['#f99b2d', '#e95420', '#c2185b', '#77216f', '#5e2750']

    def layout(self):
        s, h = 92, 92 * .866
        edge = random.Random(f'edge:{self.rng.getstate()[1][0]}')
        rows, cols = int(self.h / h) + 2, int(self.w / s * 2) + 3
        for j in range(-7, rows + 3):
            for i in range(-12, cols + 12):
                spark = (self.rng if 0 <= j < rows and -1 <= i < cols else edge).random()
                up, x, y = (i + j) % 2 == 0, i * s / 2, j * h
                p = [(x, y + h), (x + s / 2, y), (x + s, y + h)] if up else [(x, y), (x + s, y), (x + s / 2, y + h)]
                cx, cy = x + s / 2, y + h * (2 / 3 if up else 1 / 3)
                f = max(0, 1 - abs(x / self.w - y / self.h * .45 - .28) * 2.3)
                yield Slot(cx, cy, s * .46, 'triangle', mix(self.ground, self.grad(x, y), f * (.2 + .8 * spark)), 0 if up else math.pi,
                           s * (.07 + .3 * f * spark), [(cx + (a - cx) * .97, cy + (b - cy) * .97) for a, b in p], glow=f, spark=spark)

    def even(self):
        cols, rows = max(1, round(self.w / 92)), max(1, round(self.h / (92 * .866)))
        s, h, spark = self.w / cols, self.h / rows, {}
        for j in range(rows):
            for i in range(-1, 2 * cols):
                cell = i % (2 * cols), j
                k = spark.setdefault(cell, self.rng.random())
                up, x, y = (i + j) % 2 == 0, i * s / 2, j * h
                f = max(0, 1 - abs(x / self.w - y / self.h * .45 - .28) * 2.3)
                yield self.put(Slot(x + s / 2, y + h * (2 / 3 if up else 1 / 3), s * .46, 'triangle', mix(self.ground, self.grad(x, y), f * (.2 + .8 * k)),
                                    0 if up else math.pi, s * (.07 + .3 * f * k), [(x, y + h), (x + s / 2, y), (x + s, y + h)] if up else [(x, y), (x + s, y), (x + s / 2, y + h)],
                                    glow=f, spark=k), cell)

    def pose(self, s, t):
        v = TAU * ((s.x + .5 * s.y) / (self.w * .34) - t / LOOP)
        c = math.cos(v) * .2 * s.glow
        return Pose(10 * s.glow * math.sin(v), c, c * .5, 1 + .15 * math.sin(v) * s.glow)
