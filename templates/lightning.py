from .base import *


class Lightning(Template):
    """Bolts from the clouds to the ground, a few flashing sideways through the clouds, each strike flickering on its own."""
    name, background, seed, lean = 'lightning', '#05050d', 41, 0
    solid, shadows, casts = False, True, False   # what glows spills light onto the sky, and nothing casts a shadow
    palette = ['#f0f6ff', '#9ad7ff', '#7c8cff', '#b26bff', '#ff6bd6']
    SKY = ('#1b1838', '#0b0a1c', '#05050d')

    def strike(self, x, y, turn, step, n, w, depth, out):
        """The same walk as strike() in generate.py, in the same random order."""
        r, pts, bend = self.rng, [(x, y)], 0
        for k in range(n):
            bend = bend * .55 + r.uniform(-.6, .6); t = turn + bend; d = step * r.uniform(.45, 1.25)
            x, y = x + math.cos(t) * d, y + math.sin(t) * d; pts.append((x, y))
            if depth < 2 and r.random() < (.2, .11)[depth]:
                self.strike(x, y, turn + r.choice((-1, 1)) * r.uniform(.4, 1), step * .75, int((n - k) * r.uniform(.2, .5)) + 3, w * .55, depth + 1, out)
            if y > self.h + step: break
        out.append((pts, w, depth))

    def storm(self):
        r, n, step, bolts = self.rng, 3, self.h / 30, []
        for k in range(n):
            out = []; self.strike(self.w * (k + r.uniform(.2, .8)) / n, -step, math.pi / 2, step, int(self.h / step * 2), 4.5, 0, out); bolts.append((out, 1))
        for k in range(2):
            out = []; left = r.random() < .5
            self.strike(r.uniform(.1, .9) * self.w, self.h * r.uniform(.05, .3), 0 if left else math.pi, step * .8, int(r.uniform(8, 16)), 2.6, 1, out); bolts.append((out, .8))
        return bolts

    def layout(self):
        self.lit = []                        # where each strike starts, to light the cloud
        for g, (out, f) in enumerate(self.storm()):
            x, y = out[-1][0][0]; self.lit.append((x, max(0, y), f))
            for pts, w, depth in out:
                c = mix(self.ground, self.ramp(pts[0][0] / self.w * .75 + depth * .12), f * (1, .8, .62)[depth])
                m = pts[len(pts) // 2]
                yield Slot(m[0], m[1], 12, 'bolt', c, path=pts, width=w, role='main' if depth == 0 else 'branch', glow=1.0, spark=g)

    def even(self):
        """Equal cells, each with one short bolt from its top edge to its bottom edge."""
        r = self.rng
        cols, rows = max(1, round(self.w / 120)), max(1, round(self.h / 150))
        w, h = self.w / cols, self.h / rows
        self.lit, tiles, bolts = [], [], []
        for j in range(rows):
            for i in range(cols):
                x0, y0, c = i * w, j * h, self.grad(i * w, j * h)
                x, pts = x0 + w * r.uniform(.3, .7), []
                for k in range(9):
                    pts.append((x, y0 + h * k / 8))
                    x = min(x0 + w * .85, max(x0 + w * .15, x + w * r.uniform(-.22, .22)))
                tiles.append(self.tile(x0, y0, x0 + w, y0 + h, c, (i, j)))
                bolts.append(self.put(Slot(x0 + w / 2, y0 + h / 2, 12, 'bolt', mix(self.ground, c, .85), path=pts, width=2.4, glow=1.0,
                                           spark=r.randrange(5)), (i, j)))
        return tiles + bolts

    def paint(self, size):                   # the sky, darker toward the ground, lit where each strike leaves the cloud
        w, h = 160, 75
        img = Image.new('RGB', (w, h)); px = img.load()
        sky = [rgb(c) for c in self.SKY]
        for y in range(h):
            v = y / (h - 1)
            base = mix(sky[0], sky[1], v / .45) if v < .45 else mix(sky[1], sky[2], (v - .45) / .55)
            for x in range(w):
                c = base
                for lx, ly, f in getattr(self, 'lit', ()):
                    d = math.hypot(x / w * self.w - lx, y / h * self.h - ly) / (self.h * .55 * f)
                    if d < 1: c = mix(c, self.ramp(lx / self.w * .6 + .2), .16 * f * (1 - d) ** 2)
                px[x, y] = tuple(round(v) for v in c)
        return img.resize(size, Image.BICUBIC)

    def pose(self, s, t):
        """Each strike flashes twice a loop, at its own moment, and then glows dimly."""
        v = (2 * t / LOOP - s.spark * .37) % 1
        flash = math.exp(-v * 9) + .6 * math.exp(-((v - .14) * 25) ** 2)
        return Pose(light=.5 + .75 * min(1, flash))
