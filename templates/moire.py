from .base import *

# The same math as moire() in generate.py: keep the two in step.


def poles(standard, rand, w, h):
    """Two poles, how many rays each sends out (even: half are lit), and where each fan starts turning."""
    if standard: return (w * .4, h * .5), (w * .6, h * .5), 180, 0.0, 0.0
    mx, my = w * rand.uniform(.4, .6), h * rand.uniform(.4, .6); d = w * rand.uniform(.06, .16); t = rand.uniform(-.35, .35)
    n = 2 * rand.randint(60, 110)
    return (mx - d * math.cos(t), my - d * math.sin(t)), (mx + d * math.cos(t), my + d * math.sin(t)), n, rand.random(), rand.random()


def wedge(c, n, spin, k, far):
    a0, a1 = TAU * (k + 2 * spin) / n, TAU * (k + 1 + 2 * spin) / n
    return [c, (c[0] + far * math.cos(a0), c[1] + far * math.sin(a0)), (c[0] + far * math.cos(a1), c[1] + far * math.sin(a1))]


def clip(poly, a, b, inside):
    """The part of a convex polygon on the same side of the line a-b as the point inside."""
    side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    keep = 1 if side(inside) > 0 else -1
    out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        sp, sq = side(p) * keep, side(q) * keep
        if sp >= 0: out.append(p)
        if sp * sq < 0:
            t = sp / (sp - sq); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def cut(poly, shape):
    """poly cut down to the inside of a convex shape."""
    cx, cy = sum(x for x, _ in shape) / len(shape), sum(y for _, y in shape) / len(shape)
    for a, b in zip(shape, shape[1:] + shape[:1]):
        if len(poly) < 3: return []
        poly = clip(poly, a, b, (cx, cy))
    return poly


def area(p): return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]))) / 2


class Moire(Template):
    """Two magnetic poles: each sends out a fan of straight rays, and only where one fan's rays cross the other's gaps is lit,
    so the crossings make a moire of diamonds and ripples. North of the poles is one color, south a fade between two more."""
    name, background, seed = 'moire', '#0d0221', 1
    palette = ['#ff2a6d', '#00b5b8', '#0076f7']
    lean = 0

    def __init__(self, w, h, seed=None, colors=None):
        self.standard = seed is None         # the standard one has the poles side by side in the middle
        super().__init__(w, h, seed, colors)

    def layout(self):
        w, h = self.w, self.h
        p1, p2, n, s1, s2 = poles(self.standard, self.rng, w, h)
        north, south, deep = self.stops[0], self.stops[1 % len(self.stops)], self.stops[2 % len(self.stops)]
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2; ux, uy = p2[0] - p1[0], p2[1] - p1[1]; l = math.hypot(ux, uy)
        vx, vy = -uy / l, ux / l
        if vy < 0: vx, vy = -vx, -vy
        reach = max(1, max((x - mx) * vx + (y - my) * vy for x in (0, w) for y in (0, h)))
        frame, far = [(0, 0), (w, 0), (w, h), (0, h)], math.hypot(w, h) * 2
        fans = []
        for c, s in ((p1, s1), (p2, s2)):
            # every ray of this pole, lit or not, cut to the picture
            fans.append([(k, cut(wedge(c, n, s, k, far), frame)) for k in range(n)])
        # a lit cell is where a lit ray of one pole crosses an unlit ray of the other
        for k1, a in fans[0]:
            if len(a) < 3: continue
            ax0, ay0, ax1, ay1 = min(x for x, _ in a), min(y for _, y in a), max(x for x, _ in a), max(y for _, y in a)
            for k2, b in fans[1]:
                if (k1 + k2) % 2 == 0 or len(b) < 3: continue
                if max(x for x, _ in b) < ax0 or min(x for x, _ in b) > ax1 or max(y for _, y in b) < ay0 or min(y for _, y in b) > ay1: continue
                cell = cut(a, b)
                if len(cell) < 3 or area(cell) < .5: continue
                x, y = sum(p[0] for p in cell) / len(cell), sum(p[1] for p in cell) / len(cell)
                d = (x - mx) * vx + (y - my) * vy
                color = north if d < 0 else mix(south, deep, d / reach)
                size = math.sqrt(area(cell))
                yield Slot(x, y, max(1, size / 2), 'slab', color, math.atan2(y - p1[1], x - p1[0]), corners=cell)
