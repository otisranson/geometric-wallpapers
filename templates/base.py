"""A Template paints nothing but its background. It hands out Slots, back to front, and says how they move."""
import copy, math, random
from PIL import Image, ImageFilter
from assets.base import BLACK, TAU, WHITE, Pose, Slot, mix, regular, rgb

LOOP = 8.0                                   # seconds; every motion closes after one loop

class Template:
    name, background, seed, palette = '', '#000000', 0, []
    lean = .35                               # how far raised things lean up the screen
    pitch = 0.0                              # degrees; over 0 gives a camera with perspective instead
    shadows = False
    casts = True                             # with shadows: False if parts only glow, and cast no shadow
    solid = True                             # covers the canvas, so upper layers need openings
    deep = 0.0                               # how far apart layers() put the layers; 0 without layers
    blur = ()                                # softness of layers 1, 2, as a share of the height

    def __init__(self, w, h, seed=None, colors=None):
        self.w, self.h = w, h
        self.rng = random.Random(self.seed if seed is None else seed)
        self.key, self.colors = self.seed if seed is None else seed, colors
        self.stops = [rgb(c) for c in colors or self.palette]
        self.ground = rgb(self.background)
        self.slots = list(self.layout())

    back_role, back_dim = 'tile', .55        # the tile behind a part that does not fill its cell; tiles lie under everything
    flat = False                             # with --layer: parts lie flat, without sides
    share = 0                                # with --proportional: x, where every part is 1/x of the picture

    def layout(self): raise NotImplementedError
    # ---- a standing wave, for --cymatics ----
    def vibrate(self, n):
        """Lay a sound over the slots. Places on its still lines light up and rise; the rest dims, and swings when it moves."""
        from .cymatics import sound
        sizes = sorted(min(max(s.r, 12), 90) for s in self.slots if s.role not in ('ground', 'tile'))
        if not sizes: return
        waves, cx, cy = sound(random.Random(n), self.w, self.h), self.w / 2, self.h / 2
        # coarse parts cannot show a fine figure, so slow the wave down until it spans several of them
        slow = min(1, TAU / (sizes[len(sizes) // 2] * 10) / max(math.hypot(a, b) for _, a, b in waves))
        waves, top = [(s, a * slow, b * slow) for s, a, b in waves], sum(abs(s) for s, *_ in waves)
        bright, far = sorted(self.stops, key=sum)[-3:][::-1], math.hypot(cx, cy)
        out = []
        for slot in self.slots:
            if slot.role in ('ground', 'tile'): out.append(slot); continue
            for s in self.pieces(slot, 44):
                f = gx = gy = 0
                for k, a, b in waves:
                    v = a * (s.x - cx) + b * (s.y - cy)
                    f += k * math.cos(v); m = k * math.sin(v); gx -= a * m; gy -= b * m
                reach = min(max(s.r, 14), 90) * .95
                still = math.exp(-(abs(f) / (math.hypot(gx, gy) + 1e-9) / reach) ** 2) if abs(f) < .5 * top else 0
                still *= (1, .6, .4)[s.layer]
                d = min(.9999, math.hypot(s.x - cx, s.y - cy) / far) * (len(bright) - 1)
                hot = mix(mix(bright[int(d)], bright[min(int(d) + 1, len(bright) - 1)], d % 1), WHITE, .2)
                s.color, s.move = mix(mix(self.ground, s.color, .6), hot, still * .85), min(1, abs(f) / top * 1.6)
                s.edge = s.edge and mix(mix(self.ground, s.edge, .6), hot, still * .85)
                s.glow, s.height = max(s.glow * .5, still), s.height * (.7 + .6 * still)
                out.append(s)
        self.slots = out

    @staticmethod
    def pieces(slot, size):
        """The slot by itself, or cut into short lengths if it is a long path."""
        p = slot.path
        total = sum(math.dist(a, b) for a, b in zip(p, p[1:])) if p else 0
        n = max(1, round(total / size))
        if n == 1: return [copy.copy(slot)]
        cuts, runs, run = [total * k / n for k in range(1, n)], [[p[0]]], 0
        for a, b in zip(p, p[1:]):
            d = math.dist(a, b)
            while cuts and cuts[0] <= run + d and d:
                f = (cuts.pop(0) - run) / d; c = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
                runs[-1].append(c); runs.append([c])
            runs[-1].append(b); run += d
        out = []
        for q in runs:
            s = copy.copy(slot); s.path = q; s.x, s.y = ((q[0][k] + q[-1][k]) / 2 for k in (0, 1)); out.append(s)
        return out

    # ---- equal shares, for --proportional ----
    def proportional(self):
        """Replace the slots with cells of exactly 1/x of the picture each, adding up to 1.
        Nothing leans or tilts, so each part covers its own cell and no other."""
        self.lean, self.pitch = 0, 0
        self.slots = list(self.even())
        self.share = len({s.cell for s in self.slots if s.cell is not None})

    def even(self):
        """Slots with a cell id and its corners. A cell cut by one edge has its other piece,
        with the same id, at the opposite edge."""
        raise NotImplementedError

    @staticmethod
    def put(slot, cell):
        slot.cell = cell
        return slot

    def tile(self, x0, y0, x1, y1, color, cell):
        """A plain cell, for templates whose parts run across it."""
        return self.put(Slot((x0 + x1) / 2, (y0 + y1) / 2, 1, 'slab', mix(color, self.ground, .9), role='tile',
                             corners=[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), cell)

    def honeycomb(self, r):
        """Whole columns and an even number of rows: (cell, x, y, corners)."""
        cols, rows = max(1, round(self.w / (r * math.sqrt(3)))), 2 * max(1, round(self.h / (3 * r)))
        dx, dy = self.w / cols, self.h / rows
        for j in range(rows + 1):
            for i in range(cols + 1 - j % 2):
                x, y = (i + j % 2 / 2) * dx, j * dy
                yield (i % cols, j % rows), x, y, [(x + a * dx / math.sqrt(3), y + b * dy / 1.5) for a, b in regular(6)]

    def share_out(self, n):
        """Depth for equal shares: each cell goes to one layer, the same number to each, so they still add up to 1."""
        rng, waves = random.Random(f'share {self.key}'), []
        for _ in range(7):
            a, f = rng.uniform(0, TAU), TAU / self.h * rng.uniform(1.1, 2.4)
            waves.append((math.cos(a) * f, math.sin(a) * f, rng.uniform(0, TAU)))
        where = {}
        for s in self.slots:
            if s.cell is not None: where.setdefault(s.cell, (s.x, s.y))
        order = sorted(where, key=lambda c: -sum(math.sin(a * where[c][0] + b * where[c][1] + p) for a, b, p in waves))
        layer = {c: k * n // len(order) for k, c in enumerate(order)}
        for s in self.slots:
            s.layer = layer.get(s.cell, 0)
            s.color = mix(s.color, self.ground, self.HAZE[s.layer])
            s.edge = s.edge and mix(s.edge, self.ground, self.HAZE[s.layer])
        self.slots.sort(key=lambda s: -s.layer)
        self.deep, self.blur = self.h * .016, self.blur or (.0016, .0036)

    # ---- flat shapes, for --layer ----
    def flatten(self):
        """Nothing stands up, leans or tilts. Layers keep their shadows, size, haze and blur."""
        self.flat, self.lean, self.pitch = True, 0, 0
        for s in self.slots: s.height = 0

    # ---- depth, for --layer ----
    SIZE, HAZE = (1, .72, .5), (0, .38, .62)  # per layer, near to far: scale, and how much fades into the ground
    KEEP = {2: (.55, 1), 3: (.45, .72, 1)}   # per layer: how much of a solid template is left

    def layers(self, n):
        """Rebuild the slots as n layers. Back ones are smaller copies of the layout, with their own seeds."""
        if n == 1: return
        if self.share: return self.share_out(n)
        out = []
        for k in reversed(range(n)):
            src, z, rng = self, self.SIZE[k], random.Random(f'layer {k}:{self.key}')
            if k: src = type(self)(self.w / z, self.h / z, rng.randrange(10 ** 9), self.colors)
            open_ = self.openings(rng, self.KEEP[n][k]) if self.solid else lambda s: True
            for s in src.slots:
                s = self.sink(s, z, k)
                if open_(s): out.append(s)
        self.slots, self.deep, self.blur = out, self.h * .016, self.blur or (.0016, .0036)

    def sink(self, slot, z, k):
        s = copy.copy(slot)
        pts = lambda p: p and [(x * z, y * z) for x, y in p]
        s.x, s.y, s.r, s.height, s.width, s.layer = s.x * z, s.y * z, s.r * z, s.height * z, s.width * z, k
        s.corners, s.path, s.unit = pts(s.corners), pts(s.path), s.unit and s.unit * z
        s.color = mix(s.color, self.ground, self.HAZE[k])
        s.edge = s.edge and mix(s.edge, self.ground, self.HAZE[k])
        return s

    def openings(self, rng, keep):
        """Which slots stay: smooth patches, so holes are places to look into and not just specks."""
        if keep >= 1: return lambda s: True
        waves = []
        for _ in range(7):
            a, f = rng.uniform(0, TAU), TAU / self.h * rng.uniform(1.1, 2.4)
            waves.append((math.cos(a) * f, math.sin(a) * f, rng.uniform(0, TAU)))
        value = lambda x, y: sum(math.sin(a * x + b * y + p) for a, b, p in waves)
        field = sorted(value(self.w * i / 48, self.h * j / 24) for i in range(49) for j in range(25))
        cut = field[int((1 - keep) * len(field))]
        return lambda s: value(s.x, s.y) >= cut

    def pose(self, slot, t): return Pose()
    def paint(self, size): return Image.new('RGB', size, self.ground)
    def finish(self, img): return img

    def ramp(self, t):
        s = self.stops
        if len(s) == 1: return s[0]
        t = max(0, min(.9999, t)) * (len(s) - 1)
        return mix(s[int(t)], s[int(t) + 1], t % 1)
    def grad(self, x, y): return self.ramp(x / self.w * .7 + y / self.h * .3)
    def wave(self, s, t): return math.sin(TAU * (s.x / self.w * 2 + s.y / self.h * .8 - t / LOOP))
