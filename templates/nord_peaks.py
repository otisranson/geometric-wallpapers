from .base import *


class NordPeaks(Template):
    """Level rows of zigzag peaks, each row in front of the last."""
    name, background, lean = 'nord-peaks', '#2e3440', 0
    back_role, back_dim = 'ground', .12      # rows overlap, so the tile keeps its place in the order
    palette = ['#353c4a', '#434c5e', '#4f6384', '#5e81ac', '#7fa8bd']

    def __init__(self, w, h, seed=None, colors=None):
        self.seeded = seed is not None       # the published picture has no randomness
        super().__init__(w, h, seed, colors)

    def layout(self):
        sp, step, zig, slide = 88, 66, 34, 0
        if self.seeded:
            zig, slide = self.rng.uniform(18, 52), self.rng.random()
            step *= self.rng.uniform(.6, 1.6); sp *= self.rng.uniform(.75, 1.25)
        n = max(5, int((self.h - 110 + zig) / sp) + 2)
        for k in range(n):
            b, color = 110 + k * sp, self.ramp(k / (n - 1))
            X = lambda i: (i - 2 * slide) * step
            m = range(-1, int(self.w // step) + 5)
            a, z = X(-1), X(m[-1])
            yield Slot((a + z) / 2, b + zig, self.w, 'slab', color, corners=[(a, b + zig - 1), (z, b + zig - 1), (z, self.h + 10), (a, self.h + 10)], role='ground')
            for i in m:
                if i % 2 == 0: yield Slot(X(i), b + zig * .3, min(step * .88, sp * 1.1), 'triangle', color,
                                          corners=[(X(i), b - zig), (X(i + 1), b + zig), (X(i - 1), b + zig)], spark=k / n)

    def even(self):
        """The shares are the rows. A whole number of teeth makes every zigzag average out to a straight line."""
        zig, n, teeth = 34, max(3, round(self.h / 88)), max(2, round(self.w / 132))
        if self.seeded: zig = self.rng.uniform(18, 40)
        sp, step = self.h / n, self.w / teeth / 2
        zig = min(zig, sp * .48)
        for k in range(n):
            b, color = k * sp, self.ramp(k / (n - 1))
            top = b + zig if k else 0
            yield self.put(Slot(self.w / 2, top, self.w, 'slab', color, corners=[(0, top), (self.w, top), (self.w, self.h), (0, self.h)], role='ground'), k)
            for i in range(teeth + 1):
                x = 2 * i * step
                if k: yield self.put(Slot(x, b + zig / 3, step * .88, 'triangle', color, corners=[(x, b - zig), (x + step, b + zig), (x - step, b + zig)], spark=k / n), k)

    def layers(self, n):
        """The rows already run from far to near, so share them out instead of copying them.
        They are one landscape, so the haze fades row by row, with no step where one layer meets the next, and
        no layer casts a shadow on the one behind: it would show through the gaps between the peaks."""
        if n == 1: return
        rows = sum(s.role == 'ground' for s in self.slots); row = -1
        for s in self.slots:
            row += s.role == 'ground'
            s.layer = n - 1 - min(n - 1, row * n // rows)
            c = mix(s.color, self.ground, self.HAZE[n - 1] * .6 * (1 - row / max(1, rows - 1)))
            # each back layer is blended 15% into the ground once for every layer drawn after it: undo that here
            s.color = tuple(max(0, min(255, g + (v - g) / .85 ** s.layer)) for v, g in zip(c, self.ground))
        self.deep, self.blur = 0.0, (.0016, .0036)

    def pose(self, s, t): return Pose(light=1 + .05 * math.sin(TAU * (s.y / self.h * 2 - t / LOOP)))
