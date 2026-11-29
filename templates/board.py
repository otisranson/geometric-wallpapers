"""What the two circuit templates share: three layers, the far two sinking out of focus."""
from PIL import ImageChops, ImageDraw
from .base import *

DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
FOG, MASK = (0, .5, .72), rgb('#08130f')

class Board(Template):
    background, seed, shadows, blur = '#050d0a', 21, True, (.0013, .003)
    palette = ['#39ff88', '#22d3ee', '#f5c542', '#ff8a3d', '#a78bfa']

    def paint(self, size):                   # a lamp over the upper left
        w, h = 160, 90
        img, px = Image.new('RGB', (w, h)), None
        px = img.load()
        for y in range(h):
            for x in range(w):
                d = math.hypot((x / w - .28) * 1.7, y / h - .1)
                px[x, y] = tuple(round(v) for v in mix(mix(self.ground, rgb('#2b6a58'), .42), self.ground, d / 1.35))
        return img.resize(size, Image.BICUBIC)

    def finish(self, img):                   # darker toward the edges
        w, h = 160, 90
        m = Image.new('L', (w, h)); px = m.load()
        for y in range(h):
            for x in range(w): px[x, y] = round(255 * (1 - .6 * max(0, min(1, (math.hypot((x / w - .45) * 1.5, y / h - .42) - .45) / .6))))
        return ImageChops.multiply(img, m.resize(img.size, Image.BICUBIC).convert('RGB'))

    def pose(self, s, t):
        if not s.glow or s.layer: return Pose()
        return Pose(light=1 + .25 * math.sin(TAU * ((s.x + s.y) / 900 - 2 * t / LOOP)))

    def layers(self, n):
        """The layout already has three; keep the nearest n."""
        if self.share: return self.share_out(n) if n > 1 else None
        self.slots = [s for s in self.slots if s.layer < n]

    def wire(self, pts, c, w, lw, hot, layer, lift, role='wire'):
        m = pts[len(pts) // 2]
        return Slot(m[0], m[1], lw * 12, 'wire', c, path=pts, width=w * lw, role=role, layer=layer, height=lift, glow=float(hot))
    def via(self, p, c, lw, layer, lift):
        return Slot(p[0], p[1], (6.5 if layer else 9.4) * lw, 'via', c, role='via', layer=layer, height=lift * .5)
