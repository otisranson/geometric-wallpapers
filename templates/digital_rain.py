from .base import *
from assets.glyph import Glyph


class DigitalRain(Template):
    """Falling columns, each brightest at its tip."""
    name, background, seed, lean = 'digital-rain', '#020806', 17, 0
    solid = False
    back_dim = .92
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

    def even(self):
        """Every place gets a glyph. The ones between streams are faint."""
        r, cols, rows = self.rng, max(1, round(self.w / 24)), max(1, round(self.h / 30))
        w, h, glyphs = self.w / cols, self.h / rows, [Glyph.invent(r) for _ in range(64)]
        for i in range(cols):
            depth, y, lit = r.choice([.3, .5, .75, 1]), r.randint(-12, 8), {}
            while y < rows + 10:
                length = r.randint(8, 26)
                for j in range(length): lit.setdefault(y + j, ((j + 1) / length, j == length - 1 and depth > .45))
                y += length + r.randint(3, 14)
            for j in range(rows):
                f, head = lit.get(j, (0, False))
                x, py = i * w, j * h
                c = self.grad(x, py)
                color = mix(self.ground, mix(c, WHITE, .78), depth) if head else mix(self.ground, c, (.08 + .82 * f ** 1.5) * depth if f else .05)
                yield self.put(Slot(x + w / 2, py + h / 2, 10.5, 'glyph', color, data=r.choice(glyphs), glow=float(head), spark=f,
                                    corners=[(x, py), (x + w, py), (x + w, py + h), (x, py + h)]), (i, j))

    def pose(self, s, t):
        v = (s.y / self.h * 2 + s.x / 24 * .382 - 2 * t / LOOP) % 1   # a bright pulse falls down each column
        return Pose(light=.8 + .6 * max(0, 1 - 5 * min(v, 1 - v)))
