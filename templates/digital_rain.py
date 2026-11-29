from .base import *
from assets.glyph import Glyph


class DigitalRain(Template):
    """Falling columns, each brightest at its tip."""
    name, background, seed, lean = 'digital-rain', '#020806', 17, 0
    solid = False
    palette = ['#00b894', '#00d95f', '#19ff7d', '#7dff5a', '#c6ff4d']

    def layout(self):
        r, cw, ch = self.rng, 24, 30
        glyphs, rows = [Glyph.invent(r) for _ in range(64)], int(self.h // ch) + 1
        for i in range(int(self.w // cw) + 1):
            depth, y, taken = r.choice([.3, .5, .75, 1]), r.randint(-12, 8), set()
            while y < rows + 10:
                length = r.randint(8, 26); tip = y + length
                for j in range(length):
                    k = y + j
                    if not 0 <= k < rows or k in taken: continue
                    taken.add(k)
                    x, py = i * cw, k * ch
                    c, head = self.grad(x, py), k == tip - 1 and depth > .45
                    color = mix(self.ground, mix(c, WHITE, .78), depth) if head else mix(self.ground, c, (.08 + .82 * ((j + 1) / length) ** 1.5) * depth)
                    yield Slot(x + 12, py + 14.9, 10.5, 'glyph', color, data=r.choice(glyphs), glow=float(head), spark=j / length)
                y = tip + r.randint(3, 14)

    def pose(self, s, t):
        v = (s.y / self.h * 2 + s.x / 24 * .382 - 2 * t / LOOP) % 1   # a bright pulse falls down each column
        return Pose(light=.8 + .6 * max(0, 1 - 5 * min(v, 1 - v)))
