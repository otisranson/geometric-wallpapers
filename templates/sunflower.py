from .base import *
from .spirals import GOLDEN, Spirals


class Sunflower(Spirals):
    """A sunflower head: every part is turned by the golden angle from the one before, and arms appear by themselves.
    Its equal cells and its motion are those of Spirals."""
    name = 'sunflower'

    def layout(self):
        cx, cy = self.w * self.rng.uniform(.34, .66), self.h * self.rng.uniform(.38, .62)
        far = math.hypot(max(cx, self.w - cx), max(cy, self.h - cy)) + 60
        out, k = [], 1
        while 14 * k ** .6 < far:
            r, a, spark = 14 * k ** .6, k * GOLDEN, self.rng.random()
            s = r * math.sqrt(TAU * .6 / k)
            arm = .5 + .5 * math.cos(TAU * 3 * (8 * k % 21) / 21)
            color = mix(self.ground, self.ramp(r / far), .16 + .7 * arm * (.55 + .45 * spark) + .14 * spark)
            out.append(Slot(cx + r * math.cos(a), cy + r * math.sin(a), s * .72, 'diamond', color, a + math.pi / 2, s * (.1 + .3 * arm * spark), glow=arm, spark=k))
            k += 1
        return sorted(out, key=lambda s: s.y)
