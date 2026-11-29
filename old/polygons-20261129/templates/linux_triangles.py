#!/usr/bin/env python3
"""linux-triangles, modeled: a wall of solid triangular tiles under a moving light.

Each Tile is a beveled block with a place, a height and a color. The Wall lays them
out (seed 7 is the published arrangement) and a wave moves through it, lifting and
tipping them. The Camera projects the Wall, as a picture or as a character grid.

    linux_triangles.py png [FILE]    a still           (--ascii for characters)
    linux_triangles.py gif [FILE]    the 8-second loop (--ascii for characters)
    linux_triangles.py terminal      play it here; Ctrl+C stops
"""
import argparse, math, os, random, shutil, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), 'polygons'))
from solid import TAU, area, dot, glyph, mix, normal, play, ramp, rgb, sub, text_picture, unit
from triangle import Triangle

LOOP = 8.0                                   # seconds; every motion closes after one loop
PALETTE = ['#f99b2d', '#e95420', '#c2185b', '#77216f', '#5e2750']
GROUT = (26, 15, 25)                         # '#1a0f19', the gap between tiles


# ---- the model ----------------------------------------------------------------
class Tile(Triangle):
    """A Triangle set in the wall. Its base never moves; its beveled top rises and tips."""

    def __init__(self, corners, side, glow, spark, color):
        super().__init__(corners, color=mix(GROUT, color, glow * (.2 + .8 * spark)))
        self.base = [(self.x + (a - self.x) * .97, self.y + (b - self.y) * .97, 0) for a, b in self.corners]
        self.side, self.glow, self.spark = side, glow, spark
        self.rest = side * (.07 + .34 * glow * spark)     # bright tiles stand taller

    def faces(self, wave):
        """The three bevels and the top, as (points in space, normal, is it the top)."""
        z = self.rest + self.side * .13 * self.glow * wave.lift(self)
        top = [(x, y, max(2, h)) for x, y, h in self.top(z, *wave.tip(self))]
        for q in self.band(self.base, top): yield q, normal(q), False
        yield top, normal(top), True


class Wave:
    """Two crossing swells. tip() is the slope of the first, so tiles lean as it passes."""
    def __init__(self, w, t):
        self.a, self.b, self.p = TAU / (w * .34), TAU / (w * .21), TAU * t / LOOP

    def lift(self, tile):
        return .7 * math.sin(self.a * (tile.x + .5 * tile.y) - self.p) + .3 * math.sin(self.b * (tile.x - tile.y) + 2 * self.p)

    def tip(self, tile):
        c = math.cos(self.a * (tile.x + .5 * tile.y) - self.p) * .22 * tile.glow
        return c, c * .5


class Wall:
    """All the tiles. The layout and the random stream match generate.py."""
    def __init__(self, w, h, seed, stops):
        self.w, self.h, self.tiles = w, h, []
        rng, edge = random.Random(seed), random.Random(f'edge:{seed}')
        s, th = 92, 92 * .866
        rows, cols = int(h / th) + 2, int(w / s * 2) + 3
        for j in range(-7, rows + 3):
            for i in range(-12, cols + 12):
                # tiles off the published canvas draw from their own stream
                inside = 0 <= j < rows and -1 <= i < cols
                spark = (rng if inside else edge).random()
                p = Triangle.place(i, j, s / 1.52)
                x, y = i * s / 2, j * th
                glow = max(0, 1 - abs(x / w - y / h * .45 - .28) * 2.3)
                self.tiles.append(Tile(p, s, glow, spark, ramp(stops, x / w * .7 + y / h * .3)))


class Light:
    """A fixed key light from the upper left, and a lamp that circles over the wall."""
    KEY = unit((-.5, -.65, .75))

    def __init__(self, wall, t):
        p = TAU * t / LOOP
        self.lamp = (wall.w * (.5 + .27 * math.cos(p)), wall.h * (.5 + .3 * math.sin(p)), wall.w * .17)
        self.reach = wall.w * .3

    def shade(self, tile, n, top):
        to = sub(self.lamp, (tile.x, tile.y, tile.rest))
        d = math.sqrt(dot(to, to))
        u = unit(to)
        lamp = max(0, dot(n, u)) / (1 + (d / self.reach) ** 2)
        c = tuple(v * (.34 + .72 * max(0, dot(n, self.KEY)) + .75 * lamp) for v in tile.color)
        half = unit((u[0], u[1], u[2] + 1))  # shine toward the viewer, strongest on the bevels
        shine = max(0, dot(n, half)) ** 28 / (1 + (d / self.reach) ** 2) * tile.glow
        return tuple(min(255, int(v)) for v in mix(c, tuple(min(255, v * 2.6 + 12) for v in tile.color), shine * (.5 if top else .7)))


class Camera:
    """Looks at the wall, leaning over it a little so the blocks show their sides."""
    PITCH = math.radians(20)

    def __init__(self, wall):
        self.wall, self.dist = wall, wall.w * 1.5
        self.c, self.s = math.cos(self.PITCH), math.sin(self.PITCH)

    def project(self, p):
        x, y = p[0] - self.wall.w / 2, p[1] - self.wall.h / 2
        k = self.dist / (self.dist - p[2] * self.c - y * self.s) * 1.05
        return self.wall.w / 2 + x * k, self.wall.h / 2 + (y * self.c - p[2] * self.s) * k

    def faces(self, t):
        """Every visible face, far to near: (screen points, color, is it a top)."""
        wave, light = Wave(self.wall.w, t), Light(self.wall, t)
        for tile in sorted(self.wall.tiles, key=lambda v: v.y):
            for pts, n, top in tile.faces(wave):
                q = [self.project(p) for p in pts]
                if max(p[0] for p in q) < 0 or min(p[0] for p in q) > self.wall.w: continue
                if max(p[1] for p in q) < 0 or min(p[1] for p in q) > self.wall.h: continue
                if area(q) > 0: yield q, light.shade(tile, n, top), top   # facing us


# ---- drawing the model --------------------------------------------------------
def picture(cam, t, size, smooth=2):
    w, h = size[0] * smooth, size[1] * smooth
    kx, ky = w / cam.wall.w, h / cam.wall.h
    img = Image.new('RGB', (w, h), GROUT)
    d = ImageDraw.Draw(img)
    for q, c, _ in cam.faces(t): d.polygon([(x * kx, y * ky) for x, y in q], fill=c)
    return img.resize(size, Image.LANCZOS) if smooth > 1 else img

def grid(cam, t, cols, rows):
    """Characters and colors. Tops fill by brightness; bevels use a stroke along their edge."""
    kx, ky = cols / cam.wall.w, rows / cam.wall.h
    ids = Image.new('I', (cols, rows), 0)
    d, seen = ImageDraw.Draw(ids), [(' ', GROUT)]
    for q, c, top in cam.faces(t):
        d.polygon([(x * kx - .5, y * ky - .5) for x, y in q], fill=len(seen))
        seen.append((glyph(q, c, top), c))
    px = ids.load()
    return [[seen[px[x, y]] for x in range(cols)] for y in range(rows)]

def ascii_picture(cam, t, size, cw=8):
    cells = grid(cam, t, size[0] // cw + 1, size[1] // (cw * 12 // 7) + 1)
    return text_picture(cells, size, cw, tuple(v // 2 for v in GROUT))


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('mode', choices=['png', 'gif', 'terminal'])
    a.add_argument('file', nargs='?', help='output file (default: in the generated folder)')
    a.add_argument('--seed', type=int, default=7)
    a.add_argument('--size', default=None, metavar='WxH', help='default 2508x1174, or 960x450 for a gif')
    a.add_argument('--colors', default=','.join(PALETTE), help="hex colors, such as '#0f2027,#2c5364'")
    a.add_argument('--time', type=float, default=0.0, help='moment of the loop to draw, 0 to 8')
    a.add_argument('--ascii', action='store_true', help='draw with characters')
    v = a.parse_args()
    try: w, h = (int(n) for n in (v.size or ('960x450' if v.mode == 'gif' else '2508x1174')).lower().split('x'))
    except ValueError: a.error('--size: use WIDTHxHEIGHT, such as 3840x2160')
    if not (64 <= w <= 8192 and 64 <= h <= 8192): a.error('--size: each side must be 64 to 8192')
    try: stops = [rgb(c.strip()) for c in v.colors.split(',')]
    except ValueError: a.error("--colors: use hex colors, such as '#0f2027,#2c5364'")
    if v.mode == 'terminal':
        n = shutil.get_terminal_size()
        w, h = n.columns * 7, (n.lines - 1) * 12
    cam = Camera(Wall(1174 * w / h, 1174, v.seed, stops))   # the wall is always 1174 tall, in any size
    if v.mode == 'terminal': return play(lambda t, c, r: grid(cam, t % LOOP, c, r))
    path = v.file or os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), 'generated',
        f'model-linux-triangles-{w}x{h}-seed{v.seed}{"-ascii" if v.ascii else ""}.{v.mode}')
    if os.path.exists(path): a.error(f'{path} already exists')
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    draw = (lambda t: ascii_picture(cam, t, (w, h), 8 if v.mode == 'png' else 6)) if v.ascii else (lambda t: picture(cam, t, (w, h)))
    if v.mode == 'png': draw(v.time % LOOP).save(path)
    else:
        n = int(LOOP * 10)
        frames = [draw(k * LOOP / n) for k in range(n)]
        pal = frames[0].quantize(128)
        frames = [f.quantize(palette=pal, dither=0) for f in frames]
        frames[0].save(path, save_all=True, append_images=frames[1:], duration=100, loop=0)
    print(path)


if __name__ == '__main__': main()
