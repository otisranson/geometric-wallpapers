import random
from .base import Asset, regular


class Glyph(Asset):
    """A made-up character: strokes on a 3x4 grid, and sometimes a dot."""
    name, kind = 'glyph', 'text'

    @staticmethod
    def invent(rng):
        n = [(rng.randrange(3), rng.randrange(4))]
        while len(n) < rng.choice([3, 4, 4, 5]):
            x, y = n[-1]
            c = [(a, b) for a in range(3) for b in range(4) if (a, b) != (x, y) and abs(a - x) <= 1 and abs(b - y) <= 2 and (a, b) not in n]
            if not c: break
            n.append(rng.choice(c))
        return n, ((rng.randrange(3), rng.randrange(4)) if rng.random() < .35 else None)

    def shapes(self, pose):
        s = self.slot
        strokes, dot = s.data if isinstance(s.data, tuple) else self.invent(random.Random(f'{s.x:.0f},{s.y:.0f}'))
        c, k = tuple(v * pose.light for v in s.color), s.r / 10.5
        spot = lambda q: ((q[0] - 1) * 7 * k, (q[1] - 1.5) * 6.6 * k)
        put = lambda pts: [(x, y, s.height + pose.lift) for x, y in self.at([(a / s.r, b / s.r) for a, b in pts])]
        yield 'line', put([spot(q) for q in strokes]), 2.1 * k, c
        if dot: a, b = spot(dot); yield 'face', put([(a + u * 1.8 * k, b + v * 1.8 * k) for u, v in regular(10)]), c, True
