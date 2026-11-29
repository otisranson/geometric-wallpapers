from .base import *


class NordPeaks(Template):
    """Level rows of zigzag peaks, each row in front of the last."""
    name, background, lean = 'nord-peaks', '#2e3440', 0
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

    def layers(self, n):
        """The rows already run from far to near, so share them out instead of copying them."""
        if n == 1: return
        rows = sum(s.role == 'ground' for s in self.slots); row = -1
        for s in self.slots:
            row += s.role == 'ground'
            s.layer = n - 1 - min(n - 1, row * n // rows)
            s.color = mix(s.color, self.ground, self.HAZE[s.layer] * .6)
        self.deep, self.blur = self.h * .016, (.0016, .0036)

    def pose(self, s, t): return Pose(light=1 + .05 * math.sin(TAU * (s.y / self.h * 2 - t / LOOP)))
