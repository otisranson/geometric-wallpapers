from .base import Block, mix, regular


class Die(Block):
    """A chip as it is cut from a wafer: a raised square with a core block, bond pads around its edge,
    and an ink dot if it failed its test (slot.data == 'bad')."""
    name, kind = 'die', 'solid'
    outline, bevel = regular(4, 3.14159265 / 4), .96
    fills = True

    def shapes(self, pose):
        s = self.slot
        c = tuple(v * pose.light for v in s.color)
        yield from self.body(self.base, pose, c)
        z = s.height + pose.lift
        z = z if z > .5 else 0
        a, b, d, e = self.base if len(self.base) == 4 else self.at(self.outline)
        def spot(u, v):                      # 0..1 across the top, between the four corners
            k = self.bevel if z else 1
            x = (a[0] * (1 - u) + b[0] * u) * (1 - v) + (e[0] * (1 - u) + d[0] * u) * v
            y = (a[1] * (1 - u) + b[1] * u) * (1 - v) + (e[1] * (1 - u) + d[1] * u) * v
            return self.x + (x - self.x) * k, self.y + (y - self.y) * k, z
        box = lambda u0, v0, u1, v1: [spot(u0, v0), spot(u1, v0), spot(u1, v1), spot(u0, v1)]
        yield 'face', box(.2, .22, .8, .78), mix(c, (18, 23, 34), .4), True
        pad, w = tuple(min(255, v * 1.5 + 10) for v in c), .06    # brighter than the die, so a dark die keeps dark pads
        for k in range(5):
            u = .14 + .72 * k / 4
            for v in (.06, .94 - w): yield 'face', box(u - w / 2, v, u + w / 2, v + w), pad, True
        for k in range(1, 4):
            v = .14 + .72 * k / 4
            for u in (.05, .95 - w): yield 'face', box(u, v - w / 2, u + w, v + w / 2), pad, True
        if s.data == 'bad':
            r = min(abs(b[0] - a[0]) + abs(b[1] - a[1]), abs(e[0] - a[0]) + abs(e[1] - a[1])) * .16
            yield 'face', [(self.x + x * r, self.y + y * r, z) for x, y in regular(16)], (10, 12, 16), True
