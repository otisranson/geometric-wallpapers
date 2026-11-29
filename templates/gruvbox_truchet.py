from .base import *


class GruvboxTruchet(Template):
    """Square tiles of quarter circles, each turned one of two ways."""
    name, background, seed, lean = 'gruvbox-truchet', '#1d2021', 33, 0
    solid = False
    palette = ['#83a598', '#8ec07c', '#fabd2f', '#fe8019', '#fb4934']

    def even(self):
        cols, rows, n = max(1, round(self.w / 88)), max(1, round(self.h / 88)), 13
        w, h = self.w / cols, self.h / rows
        for j in range(rows):
            for i in range(cols):
                x, y = i * w, j * h
                color, flip = self.grad(x, y), self.rng.random() < .5
                yield self.tile(x, y, x + w, y + h, color, (i, j))
                for k in (.25, .5, .75):
                    for cx, cy, sx, sy in ([(x, y, 1, 1), (x + w, y + h, -1, -1)] if flip else [(x + w, y, -1, 1), (x, y + h, 1, -1)]):
                        if k == .75 and sy < 0: continue
                        p = [(cx + sx * w * k * math.cos(v * math.pi / 24), cy + sy * h * k * math.sin(v * math.pi / 24)) for v in range(n)]
                        yield self.put(Slot(x + w / 2, y + h / 2, w * .3, 'arc', mix(self.ground, color, .8 if k == .5 else .33), path=p,
                                            width=7 if k == .5 else 3, role='main' if k == .5 else 'thin'), (i, j))

    def layout(self):
        s = 88
        for j in range(int(self.h // s) + 1):
            for i in range(int(self.w // s) + 1):
                x, y = i * s, j * s
                color, flip = self.grad(x, y), self.rng.random() < .5
                for k in (.25, .5, .75):
                    for cx, cy, sx, sy in ([(x, y, 1, 1), (x + s, y + s, -1, -1)] if flip else [(x + s, y, -1, 1), (x, y + s, 1, -1)]):
                        if k == .75 and (cx, cy) != (x, y) and (cx, cy) != (x + s, y): continue
                        p = [(cx + sx * s * k * math.cos(v * math.pi / 24), cy + sy * s * k * math.sin(v * math.pi / 24)) for v in range(13)]
                        main = k == .5
                        yield Slot(x + s / 2, y + s / 2, s * .3, 'arc', mix(self.ground, color, .8 if main else .33), path=p,
                                   width=7 if main else 3, role='main' if main else 'thin')

    def pose(self, s, t): return Pose(light=1 + .18 * self.wave(s, t))
