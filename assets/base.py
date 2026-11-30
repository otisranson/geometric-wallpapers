"""What every atomic part has in common. An Asset is built to fill one Slot of a template.

x is right, y is down, z is toward you. shapes(pose) gives what to draw, in order:
('face', points, color or (color, points) for tone(), is it a flat end) or ('line', points, width, color).
"""
import math

TAU = 2 * math.pi
KEY = (-.447, -.581, .680)                   # toward the light: upper left, in front

def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(x + (y - x) * t for x, y in zip(a, b))
BLACK, WHITE = (0, 0, 0), (255, 255, 255)
def area(p): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2
def normal(p):
    n = [0, 0, 0]
    for (ax, ay, az), (bx, by, bz) in zip(p, p[1:] + p[:1]):
        n[0] += ay * bz - az * by; n[1] += az * bx - ax * bz; n[2] += ax * by - ay * bx
    d = math.sqrt(sum(v * v for v in n)) or 1
    return [v / d for v in n]
def shade(c, p):
    """A face seen flat-on keeps its color; others lighten or darken by how they face the light."""
    k = .42 + .853 * max(0, sum(a * b for a, b in zip(normal(p), KEY)))
    return tuple(v * k for v in c)
def tone(c):
    """A face's color. Raised faces give (color, points), so that only the ones that show are ever shaded."""
    return shade(*c) if len(c) == 2 else c
def regular(n, turn=0.0): return [(math.sin(turn + TAU * k / n), -math.cos(turn + TAU * k / n)) for k in range(n)]


class Slot:
    """One place in a template. x, y, r, turn: where and how big. corners: the exact cell, if it has one.
    path: for things that run from place to place. role: what the template uses it for."""
    def __init__(s, x=0, y=0, r=1, asset='', color=(200, 200, 200), turn=0.0, height=0.0, corners=None, path=None,
                 width=1.0, role='main', layer=0, glow=0.0, unit=None, data=None, spark=0.0):
        s.x, s.y, s.r, s.asset, s.color, s.turn, s.height = x, y, r, asset, color, turn, height
        s.corners, s.path, s.width, s.role, s.layer, s.glow = corners, path, width, role, layer, glow
        s.move = 0.0                         # with --cymatics: how much this place swings, 0 to 1
        s.edge = None                        # outline color, drawn only if the template is flat
        s.cell = None                        # with --proportional: which equal share this is
        s.unit, s.data, s.spark = unit, data, spark      # unit: grid step, for gates. data: anything for the asset


class Pose:
    """How a template moves a slot at one moment."""
    def __init__(s, lift=0.0, tx=0.0, ty=0.0, light=1.0, turn=0.0): s.lift, s.tx, s.ty, s.light, s.turn = lift, tx, ty, light, turn


class Asset:
    name, kind = '', ''
    span = 0                                 # over 0: too big for one place, so it takes the room of several
    def __init__(self, slot): self.slot = slot
    def shapes(self, pose): return []

    def at(self, pts, k=1.0):
        """Unit points, turned and sized to the slot."""
        s = self.slot
        c, n = math.cos(s.turn) * s.r * k, math.sin(s.turn) * s.r * k
        return [(s.x + a * c - b * n, s.y + a * n + b * c) for a, b in pts]


class Block(Asset):
    """A raised body with a beveled top, from a 2D outline."""
    outline, bevel = [], .84
    fills = False                            # takes the exact cell when the corner count matches

    def __init__(self, slot):
        super().__init__(slot)
        c = slot.corners
        pts = list(c) if self.fills and c and len(c) == len(self.outline) else self.at(self.outline)
        self.base = pts if area(pts) > 0 else pts[::-1]
        self.x, self.y = (sum(v) / len(pts) for v in zip(*pts))

    def body(self, base, pose, color):
        z = self.slot.height + pose.lift
        if z <= .5: yield 'face', [(x, y, 0) for x, y in base], color, True; return
        top = []
        for x, y in base:
            dx, dy = (x - self.x) * self.bevel, (y - self.y) * self.bevel
            top.append((self.x + dx, self.y + dy, max(.5, z + pose.tx * dx + pose.ty * dy)))
        low = [(x, y, 0) for x, y in base]
        sides = [[low[k], low[j], top[j], top[k]] for k in range(len(low)) for j in [(k + 1) % len(low)]]
        for q in sorted(sides, key=lambda q: q[0][1] + q[1][1]): yield 'face', q, (color, q), False
        yield 'face', top, (color, top), True

    def shapes(self, pose):
        yield from self.body(self.base, pose, tuple(v * pose.light for v in self.slot.color))


class Run(Asset):
    """Something that follows a path. In a slot with no path it draws its own, in sample."""
    sample = [(-1, 0), (1, 0)]
    def points(self): return list(self.slot.path) if self.slot.path else self.at(self.sample)
    def shapes(self, pose):
        s, p = self.slot, self.points()
        w = s.width if s.path else s.r * .3
        z, c = s.height * .5 + pose.lift, tuple(v * pose.light for v in s.color)
        put = lambda dx=0, dy=0: [(x + dx * w, y + dy * w, z) for x, y in p]
        if s.height > .5: yield 'line', put(.25, .4), w * 1.3, mix(c, BLACK, .62)
        yield 'line', put(), w, c
        if s.height > .5: yield 'line', put(-.14, -.21), w * .28, mix(c, WHITE, .28 + .3 * s.glow)


class Gate(Block):
    """A logic gate. body is drawn in grid steps, inputs to the left and the output to the right."""
    body_outline, inputs, bubble, back = [], (-1, 1), False, None
    half = 2.4

    def __init__(self, slot):
        Asset.__init__(self, slot)
        self.k = slot.unit or slot.r / self.half
        pts = self.unit(self.body_outline)
        self.base = pts if area(pts) > 0 else pts[::-1]
        self.x, self.y = (sum(v) / len(pts) for v in zip(*pts))

    def unit(self, pts):
        s = self.slot
        c, n = math.cos(s.turn) * self.k, math.sin(s.turn) * self.k
        return [(s.x + a * c - b * n, s.y + a * n + b * c) for a, b in pts]

    def shapes(self, pose):
        s, c = self.slot, tuple(v * pose.light for v in self.slot.color)
        z, w = s.height * .5 + pose.lift, self.k * .12
        leg = c if s.data == 'board' else mix(c, WHITE, .25)
        wire = lambda pts: ('line', [(x, y, z) for x, y in self.unit(pts)], w, leg)
        if not s.unit:                       # standing alone: show its legs
            for b in self.inputs: yield wire([(-2.4, b * .62), (-.9, b * .62)])
            yield wire([(1.4, 0), (2.4, 0)])
        if self.back: yield wire(self.back)
        # on a board the body is dark and the edge glows; anywhere else it is as bright as any other part
        inside, c = (mix((14, 28, 24), c, .4), c) if s.data == 'board' else (c, mix(c, WHITE, .4))
        yield from self.body(self.base, pose, inside)
        top = [(self.x + (x - self.x) * self.bevel, self.y + (y - self.y) * self.bevel) for x, y in self.base]
        lift = s.height + pose.lift if s.height + pose.lift > .5 else 0
        yield 'line', [(x, y, lift) for x, y in top + top[:1]], w * .75, c
        if self.bubble:
            (x, y), = self.unit([(1.78, 0)])
            for r, f in ((.25, c), (.14, inside)): yield 'face', [(x + a * r * self.k, y + b * r * self.k, z) for a, b in regular(16)], f, True

ARC = [k / 14 for k in range(15)]
AND_BODY = [(-1.5, -1.12), (.35, -1.12)] + [(.35 + 1.15 * math.sin(v * math.pi), -1.12 * math.cos(v * math.pi)) for v in ARC] + [(-1.5, 1.12)]
OR_BODY = [(-1.6 + 3.2 * v, -1.12 * (1 - v ** 2.1)) for v in ARC] + [(1.6 - 3.2 * v, 1.12 * (1 - (1 - v) ** 2.1)) for v in ARC] + [(-1.6 + .55 * math.sin(v * math.pi), 1.12 - 2.24 * v) for v in ARC]
XOR_BACK = [(-1.95 + .55 * math.sin(v * math.pi), 1.12 - 2.24 * v) for v in ARC]
NOT_BODY = [(-1.3, -1), (1.35, 0), (-1.3, 1)]
