from .base import *

GOLDEN = math.pi * (3 - math.sqrt(5))


class Spirals(Template):
    """A sunflower head: every part is turned by the golden angle from the one before, and arms appear by themselves."""
    name, background, seed = 'spirals', '#0d0a1a', 13
    palette = ['#ffd166', '#ff7a18', '#f107a3', '#7b2ff7', '#2b2a8c']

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

    def even(self):
        """Equal cells, colored along one square spiral that winds in from the edge."""
        cols, rows = max(1, round(self.w / 62)), max(1, round(self.h / 62))
        w, h, x, y, dx, dy = self.w / cols, self.h / rows, 0, 0, 1, 0
        seen, n = set(), cols * rows
        for k in range(n):
            seen.add((x, y))
            spark, arm = self.rng.random(), .5 + .5 * math.cos(TAU * k / 13)
            color = mix(self.ground, self.ramp(1 - k / n), .16 + .7 * arm * (.55 + .45 * spark) + .14 * spark)
            yield self.put(Slot((x + .5) * w, (y + .5) * h, w * .5, 'spiral', color, math.atan2(dy, dx), 4 + 10 * arm * spark, glow=arm, spark=k,
                                corners=[(x * w, y * h), (x * w + w, y * h), (x * w + w, y * h + h), (x * w, y * h + h)]), (x, y))
            if not (0 <= x + dx < cols and 0 <= y + dy < rows) or (x + dx, y + dy) in seen: dx, dy = -dy, dx
            x, y = x + dx, y + dy

    def pose(self, s, t):
        v = math.sin(TAU * (s.spark % 34 / 34 - 2 * t / LOOP))
        return Pose(3 * s.glow * v, light=1 + .22 * v * s.glow, turn=TAU * t / LOOP)
