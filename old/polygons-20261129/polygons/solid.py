"""What every polygon has in common: a solid body, a way to be lit, and a way to be shown.

A polygon file defines a class with an outline and a place(i, j, s) that says how it tiles.
Solid turns the outline into a block with a beveled top. x is right, y down, z toward you.
"""
import argparse, math, os, shutil, sys, time
from PIL import Image, ImageDraw, ImageFont

TAU = 2 * math.pi
RAMP = ' .,:;-~=+*ox%#&@'
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
KEY = (-.447, -.581, .680)                   # toward the light: upper left, in front

def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(x + (y - x) * t for x, y in zip(a, b))
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def ramp(stops, t):
    if len(stops) == 1: return stops[0]
    t = max(0.0, min(.9999, t)) * (len(stops) - 1)
    return mix(stops[int(t)], stops[int(t) + 1], t % 1)
def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def unit(a):
    n = math.sqrt(dot(a, a)) or 1
    return tuple(x / n for x in a)
def area(p): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2
def normal(p):
    """Outward normal, by summing around the face, so concave faces work too."""
    n = [0, 0, 0]
    for a, b in zip(p, p[1:] + p[:1]):
        for k in range(3): n[k] += a[(k + 1) % 3] * b[(k + 2) % 3] - a[(k + 2) % 3] * b[(k + 1) % 3]
    return unit(n)
def regular(n, turn=0.0):
    """n corners on a unit circle, the first at the top."""
    return [(math.sin(turn + TAU * k / n), -math.cos(turn + TAU * k / n)) for k in range(n)]
def glyph(q, c, top):
    """Tops fill by brightness; sides and bevels use a stroke along their edge."""
    if top: return RAMP[min(len(RAMP) - 1, int(max(0, (.3 * c[0] + .59 * c[1] + .11 * c[2]) / 110) ** .7 * len(RAMP)))]
    if max(c) <= 34: return ' '
    dx, dy = q[1][0] - q[0][0], q[1][1] - q[0][1]
    return '_' if abs(dy) < abs(dx) * .4 else '|' if abs(dx) < abs(dy) * .2 else '/' if dx * dy < 0 else '\\'
def ink(c): return tuple(min(255, int(v * 1.9 + 8)) for v in c)   # thin strokes need more light


class Solid:
    name, sides, outline = '', 0, []         # each polygon fills these in
    color = (200, 200, 200)
    bevel = .80                              # size of the top compared with the base

    @classmethod
    def place(cls, i, j, s):
        """Corners of cell (i, j) of this polygon's tiling, about s*s each."""
        raise NotImplementedError

    @classmethod
    def ring(cls, x, y, r, turn=0.0):
        c, s = math.cos(turn) * r, math.sin(turn) * r
        return [(x + a * c - b * s, y + a * s + b * c) for a, b in cls.outline]

    def __init__(self, corners=None, height=.5, color=None):
        corners = list(corners or self.outline)
        self.corners = corners if area(corners) > 0 else corners[::-1]     # one winding for all
        n = len(corners)
        self.x, self.y = sum(p[0] for p in corners) / n, sum(p[1] for p in corners) / n
        self.height, self.color = height, color or self.color

    def top(self, z, tx=0.0, ty=0.0):
        """The top at height z, tipped by the slopes tx and ty."""
        o = []
        for a, b in self.corners:
            dx, dy = (a - self.x) * self.bevel, (b - self.y) * self.bevel
            o.append((self.x + dx, self.y + dy, z + tx * dx + ty * dy))
        return o

    @staticmethod
    def band(low, high):
        for k in range(len(low)):
            j = (k + 1) % len(low)
            yield [low[k], low[j], high[j], high[k]]

    def faces(self):
        """The whole body, every face wound outward: (points, is it a flat end)."""
        h = self.height / 2
        low, mid = ([(a, b, z) for a, b in self.corners] for z in (-h, h * .4))
        top = self.top(h)
        for q in self.band(low, mid): yield q, False
        for q in self.band(mid, top): yield q, False
        yield top, True
        yield low[::-1], True

    def turned(self, t, loop=6.0):
        """Faces of the body as it turns once per loop, far to near: (screen points, color, is it an end)."""
        a, b = TAU * t / loop, math.radians(28)
        ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
        def spin(p):
            x, y, z = p[0] - self.x, p[1] - self.y, p[2]
            x, z = x * ca + z * sa, -x * sa + z * ca
            return x, y * cb - z * sb, y * sb + z * cb
        seen = []
        for pts, end in self.faces():
            q = [spin(p) for p in pts]
            n, mid = normal(q), tuple(sum(v) / len(q) for v in zip(*q))
            eye = sub((0, 0, 5), mid)
            if dot(n, eye) <= 0: continue
            half = unit(tuple(x + y for x, y in zip(KEY, unit(eye))))
            k = .22 + .85 * max(0, dot(n, KEY))
            c = mix(tuple(v * k for v in self.color), (255, 255, 255), .4 * max(0, dot(n, half)) ** 24)
            seen.append((dot(eye, eye), [(x * 5 / (5 - z), y * 5 / (5 - z)) for x, y, z in q], tuple(min(255, int(v)) for v in c), end))
        for _, q, c, end in sorted(seen, key=lambda v: -v[0]): yield q, c, end


# ---- showing one polygon by itself ---------------------------------------------
BACK = (14, 12, 20)
def picture(solid, t, size):
    w, h = size[0] * 2, size[1] * 2
    k = min(w, h) * .34
    img = Image.new('RGB', (w, h), BACK)
    d = ImageDraw.Draw(img)
    for q, c, _ in solid.turned(t): d.polygon([(w / 2 + x * k, h / 2 + y * k) for x, y in q], fill=c)
    return img.resize(size, Image.LANCZOS)

def grid(solid, t, cols, rows):
    k = min(cols * 7, rows * 12) * .36
    ids = Image.new('I', (cols, rows), 0)
    d, seen = ImageDraw.Draw(ids), [(' ', BACK)]
    for q, c, end in solid.turned(t):
        d.polygon([(cols / 2 + x * k / 7, rows / 2 + y * k / 12) for x, y in q], fill=len(seen))
        seen.append((glyph(q, c, end), c))
    px = ids.load()
    return [[seen[px[x, y]] for x in range(cols)] for y in range(rows)]

def text_picture(cells, size, cw, back):
    font, img = ImageFont.truetype(FONT, cw * 1.6), Image.new('RGB', size, back)
    d = ImageDraw.Draw(img)
    for r, row in enumerate(cells):
        for k, (g, c) in enumerate(row):
            if g != ' ': d.text((k * cw, r * (cw * 12 // 7)), g, fill=ink(c), font=font)
    return img

def play(cells, fps=12):
    """cells(seconds, columns, rows) is drawn in the terminal until Ctrl+C."""
    out, start = sys.stdout, time.monotonic()
    out.write('\033[?1049h\033[?25l')
    try:
        while True:
            now, size, lines = time.monotonic(), shutil.get_terminal_size(), []
            for row in cells(now - start, size.columns, max(1, size.lines - 1)):
                last, line = None, []
                for g, c in row:
                    if g != ' ' and c != last: line.append('\033[38;2;%d;%d;%dm' % ink(c)); last = c
                    line.append(g)
                lines.append(''.join(line) + '\033[0m')
            out.write('\033[H' + '\n'.join(lines)); out.flush()
            time.sleep(max(0, 1 / fps - (time.monotonic() - now)))
    except KeyboardInterrupt: pass
    finally: out.write('\033[0m\033[?25h\033[?1049l'); out.flush()

def main(cls):
    a = argparse.ArgumentParser(description=f'{cls.name}: {cls.__doc__}')
    a.add_argument('mode', choices=['png', 'terminal'])
    a.add_argument('file', nargs='?')
    a.add_argument('--time', type=float, default=.6, help='moment of the 6-second turn')
    a.add_argument('--ascii', action='store_true')
    v = a.parse_args()
    solid = cls()
    if v.mode == 'terminal': return play(lambda t, c, r: grid(solid, t, c, r))
    root = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
    path = v.file or os.path.join(root, 'generated', f'polygon-{cls.name}{"-ascii" if v.ascii else ""}.png')
    if os.path.exists(path): a.error(f'{path} already exists')
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    img = text_picture(grid(solid, v.time, 100, 58), (700, 696), 7, BACK) if v.ascii else picture(solid, v.time, (700, 700))
    img.save(path); print(path)
