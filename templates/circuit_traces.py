from .board import *


class CircuitTraces(Board):
    """Board traces running between vias."""
    name = 'circuit-traces'

    def layout(self):
        near, far, mid = self.traces(34, .13, 0), self.traces(17, .13 * 1.3, 2, 34 * .2), self.traces(34 * .7, .13 * 1.2, 1, 34 * .45)
        return far + mid + near

    def traces(self, g, hotp, layer, shift=0):
        r, lw, lift = self.rng, g / 34, 0 if layer else g * .3
        hues = [mix(c, MASK, FOG[layer]) for c in self.stops]
        dim = mix(rgb('#2b6053'), MASK, FOG[layer] * .8)
        used, wires, vias, lit = set(), [], [], 0
        nx, ny = int((self.w + shift) // g) + 1, int((self.h + shift) // g) + 1
        for _ in range(round(1500 * self.w * self.h / (2508 * 1174) * (34 / g) ** 2)):
            x, y = r.randrange(nx), r.randrange(ny)
            if (x, y) in used: continue
            d = r.choice([0, 0, 4, 2, 6]); path, mid = [(x, y)], set()
            for _ in range(r.randint(5, 26)):
                if r.random() < .16: d = (d + r.choice([-1, 1])) % 8
                a = path[-1]; n = (a[0] + DIRS[d][0], a[1] + DIRS[d][1]); m = (a[0] + n[0], a[1] + n[1], 'm')
                if n in used or n in path or m in used or not (0 <= n[0] < nx and 0 <= n[1] < ny): break
                path.append(n); mid.add(m)
            if len(path) < 4: continue
            used |= set(path) | mid
            pts = [(a * g + 8 - shift, b * g + 8 - shift) for a, b in path]
            hot, c = r.random() < hotp, dim
            if hot: r.choice((0, 1)); c = hues[lit * 2 % len(hues)]; lit += 1     # the choice keeps the published layout
            wires.append(self.wire(pts, c, 4.2 if not layer else 2.6, lw, hot, layer, lift))
            vias += [self.via(p, c, lw, layer, lift) for p in (pts[0], pts[-1])]
        return wires + vias
