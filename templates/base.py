"""A Template paints nothing but its background. It hands out Slots, back to front, and says how they move."""
import math, random
from PIL import Image, ImageFilter
from assets.base import BLACK, TAU, WHITE, Pose, Slot, mix, regular, rgb

LOOP = 8.0                                   # seconds; every motion closes after one loop

class Template:
    name, background, seed, palette = '', '#000000', 0, []
    lean = .35                               # how far raised things lean up the screen
    pitch = 0.0                              # degrees; over 0 gives a camera with perspective instead
    shadows = False
    blur = ()                                # softness of layers 1, 2, as a share of the height

    def __init__(self, w, h, seed=None, colors=None):
        self.w, self.h = w, h
        self.rng = random.Random(self.seed if seed is None else seed)
        self.stops = [rgb(c) for c in colors or self.palette]
        self.ground = rgb(self.background)
        self.slots = list(self.layout())

    def layout(self): raise NotImplementedError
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
