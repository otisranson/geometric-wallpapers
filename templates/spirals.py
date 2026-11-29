from .base import *

GOLDEN = math.pi * (3 - math.sqrt(5))
FIB = [1, 2, 3, 5, 8, 13, 21, 34, 55]


def weave(a, b):
    """Two neighboring Fibonacci numbers make two families of spirals. Returns the growth per part at
    which they cross squarely, and the step along each family as (log of the radius, angle)."""
    near = lambda n: (n * GOLDEN + math.pi) % TAU - math.pi      # n golden angles land almost where they began
    grow = math.sqrt(-near(a) * near(b) / (a * b))
    return grow, (grow * a, near(a)), (grow * b, near(b))


class Spirals(Template):
    """Parts turned by the golden angle, each a constant factor farther out, so the two Fibonacci
    families of spirals line up edge to edge all the way to the middle."""
    name, background, seed = 'spirals', '#0d0a1a', 13
    palette = ['#ffd166', '#ff7a18', '#f107a3', '#7b2ff7', '#2b2a8c']
    PAIR, EYE, GAP = 6, 12, .93              # FIB[6], FIB[7] = 21 and 34; radius of the middle; size of a part in its cell

    def layout(self):
        cx, cy = self.w * self.rng.uniform(.34, .66), self.h * self.rng.uniform(.38, .62)
        far = math.hypot(max(cx, self.w - cx), max(cy, self.h - cy)) * 1.12
        a, b = FIB[self.PAIR], FIB[self.PAIR + 1]
        grow, u, v = weave(a, b)
        spot = lambda q, t: (cx + self.EYE * math.exp(q) * math.cos(t), cy + self.EYE * math.exp(q) * math.sin(t))
        out, k = [Slot(cx, cy, self.EYE * .8, 'circle', self.ramp(0), height=4, glow=1.0)], 0
        while self.EYE * math.exp(grow * k) < far:
            q, t, spark = grow * k, k * GOLDEN, self.rng.random()
            r = self.EYE * math.exp(q)
            s = r * math.hypot(*u)           # side of the cell
            x, y = spot(q, t)
            corners = [spot(q + (m * u[0] + n * v[0]) / 2, t + (m * u[1] + n * v[1]) / 2) for m, n in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            mx, my = (sum(c) / 4 for c in zip(*corners))
            arm = .5 + .5 * math.cos(TAU * 3 * (8 * k % 21) / 21)
            color = mix(self.ground, self.ramp((r / far) ** .6), .16 + .7 * arm * (.55 + .45 * spark) + .14 * spark)
            out.append(Slot(x, y, s * .5, 'diamond', color, t + math.pi / 2, s * (.06 + .16 * arm * spark), [(mx + (p - mx) * self.GAP, my + (w - my) * self.GAP) for p, w in corners], glow=arm, spark=k))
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
