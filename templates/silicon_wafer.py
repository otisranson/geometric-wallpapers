from PIL import ImageDraw
from .base import *


def clip(pts, cx, cy, r, n=96):
    """The polygon cut down to the inside of a circle (an n-sided one)."""
    ring = [(cx + r * math.cos(TAU * k / n), cy + r * math.sin(TAU * k / n)) for k in range(n)]
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
        inside = lambda p: (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax) >= 0
        out = []
        for p, q in zip(pts, pts[1:] + pts[:1]):
            if inside(q):
                if not inside(p): out.append(cross(p, q, (ax, ay), (bx, by)))
                out.append(q)
            elif inside(p): out.append(cross(p, q, (ax, ay), (bx, by)))
        pts = out
        if not pts: break
    return pts

def cross(p, q, a, b):
    d = (q[0] - p[0]) * (b[1] - a[1]) - (q[1] - p[1]) * (b[0] - a[0])
    t = ((a[0] - p[0]) * (b[1] - a[1]) - (a[1] - p[1]) * (b[0] - a[0])) / d if d else 0
    return p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t


class SiliconWafer(Template):
    """A wafer under a lamp, covered in a grid of dies. Its thin films shine in bands of color, a stripe of light crosses it,
    and the dies the rim cuts off are blank."""
    name, background, seed = 'silicon-wafer', '#05070b', 61
    palette = ['#22d3ee', '#3b82f6', '#8b5cf6', '#ec4899', '#f59e0b']
    BASE = rgb('#121722')

    def dies(self):
        """The same grid as dies() in generate.py, in the same random order."""
        r, w, h = self.rng, self.w, self.h
        R = h * .46; cx, cy = w * r.uniform(.4, .6), h * r.uniform(.49, .51)
        dw = 21; dh = dw * r.uniform(.72, .95); gap = max(2, dw * .07); ox, oy = r.random(), r.random()
        self.turn, self.tilt, self.off = r.uniform(0, TAU), r.uniform(-2.5, -1.9), r.uniform(-.35, .15)
        self.disc, out = (cx, cy, R), []
        for j in range(-int(R / dh) - 2, int(R / dh) + 3):
            for i in range(-int(R / dw) - 2, int(R / dw) + 3):
                x0, y0 = cx + (i - ox) * dw + gap / 2, cy + (j - oy) * dh + gap / 2; x1, y1 = x0 + dw - gap, y0 + dh - gap
                if math.hypot(min(max(cx, x0), x1) - cx, min(max(cy, y0), y1) - cy) >= R: continue
                whole = all(math.hypot(x - cx, y - cy) < R * .97 for x in (x0, x1) for y in (y0, y1)); spark = r.random(); bad = r.random() < .05
                out.append((whole, x0, y0, x1, y1, spark, bad and whole))
        return out

    def tint(self, x, y, spark):
        cx, cy, R = self.disc
        u, v = (x - cx) / R, (y - cy) / R
        t = .5 + .5 * math.sin(math.atan2(v, u) + 2.4 * math.hypot(u, v) + self.turn)
        band = math.exp(-((u * math.cos(self.tilt) + v * math.sin(self.tilt)) - self.off) ** 2 * 5)
        return mix(self.BASE, self.ramp(t), .16 + .62 * band + .08 * spark)

    def layout(self):
        out = self.dies()
        cx, cy, R = self.disc
        for whole, x0, y0, x1, y1, spark, bad in out:
            rect = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            c = self.tint((x0 + x1) / 2, (y0 + y1) / 2, spark)
            if whole: yield Slot((x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) / 2, 'die', c, height=2, corners=rect, data='bad' if bad else None, spark=spark)
            else:
                cut = clip(rect, cx, cy, R)
                if len(cut) > 2: yield Slot((x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) / 2, 'slab', mix(self.BASE, c, .45), corners=cut, role='edge', spark=spark)

    def even(self):
        """Equal dies over the whole picture; the ones off the wafer are dark."""
        self.dies()
        cx, cy, R = self.disc
        cols, rows = max(1, round(self.w / 21)), max(1, round(self.h / 18))
        w, h = self.w / cols, self.h / rows
        for j in range(rows):
            for i in range(cols):
                x0, y0, spark = i * w, j * h, self.rng.random()
                x, y = x0 + w / 2, y0 + h / 2
                on = math.hypot(x - cx, y - cy) < R
                c = self.tint(x, y, spark) if on else mix(self.ground, self.BASE, .2)
                yield self.put(Slot(x, y, h / 2, 'die', c, height=2, corners=[(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)],
                                    data='bad' if on and self.rng.random() < .05 else None, spark=spark), (i, j))

    def layers(self, n):
        """There is one wafer, so the layers share out patches of its dies instead of copying it smaller."""
        if n == 1: return
        if self.share: return self.share_out(n)
        rng, waves = random.Random(f'layer {self.key}'), []
        for _ in range(7):
            a, f = rng.uniform(0, TAU), TAU / self.h * rng.uniform(1.6, 3.2)
            waves.append((math.cos(a) * f, math.sin(a) * f, rng.uniform(0, TAU)))
        value = lambda s: sum(math.sin(a * s.x + b * s.y + p) for a, b, p in waves)
        order = sorted(self.slots, key=value)
        for k, s in enumerate(order):
            s.layer = k * n // len(order)
            s.color = mix(s.color, self.ground, self.HAZE[s.layer] * .6)
        self.slots = sorted(order, key=lambda s: -s.layer)
        self.deep, self.blur = self.h * .006, (.0008, .0018)

    def paint(self, size):                   # the bare wafer, its rim and its notch
        if not hasattr(self, 'disc'): self.dies()
        img = Image.new('RGB', size, self.ground); d = ImageDraw.Draw(img)
        k = size[0] / self.w; cx, cy, R = (v * k for v in self.disc)
        d.ellipse([cx - R, cy - R, cx + R, cy + R], tuple(round(v) for v in self.BASE), tuple(round(v) for v in mix(self.BASE, self.stops[min(1, len(self.stops) - 1)], .5)), max(1, round(2 * k)))
        n = R * .03
        d.polygon([(cx - n, cy + R + 2 * k), (cx, cy + R - n * 1.3), (cx + n, cy + R + 2 * k)], self.background)
        return img

    def pose(self, s, t):
        """The lamp's stripe of light sweeps across the wafer."""
        cx, cy, R = self.disc
        u, v = (s.x - cx) / R, (s.y - cy) / R
        p = u * math.cos(self.tilt) + v * math.sin(self.tilt)
        w = (p - (2.4 * t / LOOP - 1.2)) * 3
        return Pose(light=1 + .35 * math.exp(-w * w))
