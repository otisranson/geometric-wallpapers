from .base import *


def sound(rng, w, h):
    """A standing wave, as a list of cosines (strength, x rate, y rate): a square metal plate, or a round dish of water."""
    if rng.random() < .5:
        side, waves = h * rng.uniform(.8, 1.1), []
        for strength in (1, rng.uniform(.25, .6)):
            n, m = rng.sample(range(2, 10), 2)
            sign = rng.choice([-1, 1])       # cos a * cos b is half of cos(a+b) + cos(a-b)
            for a, b, s in ((n, m, 1), (m, n, sign)):
                for q in (1, -1): waves.append((strength * s / 2, math.pi * a / side, math.pi * b * q / side))
        return waves
    fold, rate, waves = rng.choice([5, 6, 7, 8, 9, 10, 12]), TAU / rng.uniform(95, 190), []
    for strength, k, turn in ((1, rate, 0), (rng.uniform(.3, .9), rate * rng.uniform(.38, .64), math.pi / fold)):
        for j in range(fold): a = TAU * j / fold + turn - math.pi / 2; waves.append((strength / fold * 2, k * math.cos(a), k * math.sin(a)))
    return waves


class Cymatics(Template):
    """A vibrating surface. Parts scattered over it slide until they reach a line that stays still, like sand."""
    name, background, seed, solid = 'cymatics', '#070b14', 5, False
    palette = ['#fff3c4', '#f6c667', '#4fd1c5', '#3b82f6', '#312e81']
    GRAIN = 13

    def field(self, x, y):
        f = gx = gy = 0
        x, y, sin, cos = x - self.cx, y - self.cy, math.sin, math.cos
        for s, a, b in self.waves:
            v = a * x + b * y
            n = s * sin(v); f += s * cos(v); gx -= a * n; gy -= b * n
        return f, gx, gy

    def start(self):
        self.waves, self.cx, self.cy = sound(self.rng, self.w, self.h), self.w / 2, self.h / 2
        self.top, self.far = sum(abs(s) for s, *_ in self.waves), math.hypot(self.w, self.h) / 2
        self.rate = max(math.hypot(a, b) for _, a, b in self.waves)
    def out(self, x, y): return math.hypot(x - self.cx, y - self.cy) / self.far

    def layout(self):
        self.start()
        r, g, slots, grid = self.rng, self.GRAIN, [], {}
        dx, dy = 24 * math.sqrt(3), 36       # the surface: small hexagons, brighter where it moves more
        for j in range(-1, int(self.h / dy) + 2):
            for i in range(-1, int(self.w / dx) + 2):
                x, y = (i + j % 2 / 2) * dx, j * dy
                f = abs(self.field(x, y)[0]) / self.top
                slots.append(Slot(x, y, 24, 'hexagon', mix(self.ground, self.ramp(.25 + .75 * self.out(x, y)), .04 + .5 * f), role='plate', glow=f,
                                  corners=[(x + 23.2 * a, y + 23.2 * b) for a, b in regular(6)]))
        for j in range(int(self.h / g) + 2):
            for i in range(int(self.w / g) + 2):
                x, y = (i + r.random() - .5) * g, (j + r.random() - .5) * g
                spark = r.random()
                for _ in range(7):           # slide straight toward the nearest still line
                    f, gx, gy = self.field(x, y)
                    d = gx * gx + gy * gy + 1e-12
                    k = f / d; far = abs(k) * math.sqrt(d)
                    if far > g * 2: k *= g * 2 / far
                    last, x, y = (x, y), x - k * gx, y - k * gy
                    if (x, y) == last: break     # settled
                f, gx, gy = self.field(x, y)
                if abs(f) > .02 * self.top or not (-g < x < self.w + g and -g < y < self.h + g): continue
                steep = math.hypot(gx, gy) / (self.top * self.rate)
                size = g * (.62 + 1.1 * min(1, steep * 1.6)) / 2
                c, l = int(x // g), int(y // g)
                if any(math.hypot(x - a, y - b) < g * .82 for u in (-1, 0, 1) for v in (-1, 0, 1) for a, b in grid.get((c + u, l + v), ())): continue
                grid.setdefault((c, l), []).append((x, y))
                color = mix(self.ground, self.ramp(self.out(x, y)), .5 + .5 * spark)
                slots.append(Slot(x, y, size, 'circle', color, math.atan2(gy, gx), 3 + size * .5, glow=min(1, steep * 1.6), spark=spark))
        return slots

    def layers(self, n):
        super().layers(n)
        deepest = max(s.layer for s in self.slots)
        if not self.share: self.slots = [s for s in self.slots if s.role != 'plate' or s.layer == deepest]

    def even(self):
        self.rng = random.Random(self.key); self.start(); pick = {}
        for cell, x, y, corners in self.honeycomb(20):
            spark, f = pick.setdefault(cell, self.rng.random()), abs(self.field(x, y)[0]) / self.top
            still = max(0, 1 - f * 5)
            yield self.put(Slot(x, y, 20, 'hexagon', mix(self.ground, self.ramp(self.out(x, y)), .05 + .25 * f + still * (.55 + .4 * spark)), height=2 + 10 * still,
                                corners=corners, glow=still, spark=spark), cell)

    def pose(self, s, t):
        if s.role == 'plate': return Pose(light=1 + .6 * s.glow * math.sin(TAU * 4 * t / LOOP))
        v = math.sin(TAU * (2 * t / LOOP + s.spark))
        return Pose(1.5 * (1 + v), light=1 + .12 * v)
