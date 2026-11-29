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

    def layout(self): raise NotImplementedError
    # ---- depth, for --layer ----
    SIZE, HAZE = (1, .72, .5), (0, .38, .62)  # per layer, near to far: scale, and how much fades into the ground
    KEEP = {2: (.55, 1), 3: (.45, .72, 1)}   # per layer: how much of a solid template is left

    def layers(self, n):
        """Rebuild the slots as n layers. Back ones are smaller copies of the layout, with their own seeds."""
        if n == 1: return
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
