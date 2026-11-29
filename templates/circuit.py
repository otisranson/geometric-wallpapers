import heapq
from .board import *


class Circuit(Board):
    """Logic gates wired together, output to input. A signal with no clear path jumps through a via."""
    name = 'circuit'

    def layout(self):
        near, far, mid = self.gates(34, .3, 0), self.gates(34 * .46, .3 * .8, 2, 34 * .2), self.gates(34 * .68, .3 * .9, 1, 34 * .45)
        return far + mid + near

    def even(self):
        """Equal cells, with one gate in each and the wires running between them."""
        cols, rows = max(1, round(self.w / 340)), max(1, round(self.h / 204))
        return self.gates(min(self.w / cols / 10, self.h / rows / 6), .3, 0, even=(cols, rows))

    def gates(self, g, hotp, layer, shift=0, even=None):
        r, lw, lift, fog = self.rng, g / 34, 0 if layer else g * .3, FOG[layer]
        nx, ny, used, out, tops = int(self.w // g) + 1, int(self.h // g) + 1, set(), [], []
        hues = [mix(c, MASK, fog) for c in self.stops]
        trace, silk = mix(rgb('#2b6053'), MASK, fog * .8), mix(rgb('#7d9c91'), MASK, fog)
        X = lambda n: (n[0] * g + 8 - shift, n[1] * g + 8 - shift)
        if even:
            nx, ny = even[0] * 10, even[1] * 6
            gx, gy = self.w / nx, self.h / ny
            X = lambda n: ((n[0] + .5) * gx, (n[1] + .5) * gy)
            spots = [(i * 10 + 2, j * 6 + 1) for i in range(even[0]) for j in range(even[1])]
        step = lambda n, d: (n[0] + DIRS[d][0], n[1] + DIRS[d][1])
        half = lambda a, b: (a[0] + b[0], a[1] + b[1], 'm')
        inside = lambda n: 0 <= n[0] < nx and 0 <= n[1] < ny
        def cable(pts, c, hot, role='wire'): out.append(self.wire(pts, c, 4.2 if not layer else 2.6, lw, hot, layer, lift, role))

        # where the gates go: seven nodes long and three wide, with their ports
        nets, gates, inputs = {}, [], []
        if not even: spots = [(x, y) for x in range(-2, nx) for y in range(-2, ny)]
        r.shuffle(spots)
        for x, y in spots:
            d = r.choice([0, 0, 0, 4] if even else [0, 0, 0, 4, 2, 6]); w, h = (7, 3) if d in (0, 4) else (3, 7)
            if any((i, j) in used for i in range(x - 1, x + w + 1) for j in range(y - 1, y + h + 1)): continue
            (dx, dy), ox, oy = DIRS[d], x + (w - 1) / 2, y + (h - 1) / 2
            T = lambda a, b, dx=dx, dy=dy, ox=ox, oy=oy: (ox + a * dx - b * dy, oy + a * dy + b * dx)
            N = lambda a, b, T=T: tuple(round(v) for v in T(a, b))
            kind = r.choice(['and', 'nand', 'or', 'nor', 'xor', 'and', 'or', 'not'])
            hot, k = r.random() < hotp, len(gates)
            used.update(N(a, b) for a in range(-2, 3) for b in (-1, 0, 1))
            gates.append((kind, hot, hues[k * 2 % len(hues)] if hot else trace, T, N, d))
            ports = [0] if kind == 'not' else [-1, 1]
            used.update(N(-3, b) for b in ports); used.add(N(3, 0)); nets[N(3, 0)] = k
            inputs += [(k, N(-3, b), N(-2, b)) for b in ports]

        # wire every input back to the nearest signal it can reach
        fan, fed, stuck, lead = [0] * len(gates), [set() for _ in gates], [], {}
        joins = lambda n, k: n in nets and nets[n] != k and nets[n] not in fed[k] and fan[nets[n]] < 4
        def link(k, start, first):
            best, heap, t, done = {}, [(0, 0, start, first, None)], 0, 0
            low_x, high_x, low_y, high_y = max(0, start[0] - 30), min(nx - 1, start[0] + 30), max(0, start[1] - 30), min(ny - 1, start[1] + 30)
            while heap and done < 2600:
                cost, _, n, d, prev = heapq.heappop(heap)
                if (n, d) in best: continue
                best[n, d] = prev; done += 1
                if n != start and joins(n, k):
                    path, p = [n], prev
                    while p: path.append(p[0]); p = best[p]
                    return path
                if n in nets and n != start: continue
                i, j = n
                for turn in (0, 1, -1, 2, -2):
                    e = (d + turn) % 8; dx, dy = DIRS[e]; m = x, y = i + dx, j + dy
                    if not (low_x <= x <= high_x and low_y <= y <= high_y) or (i + x, j + y, 'm') in used: continue
                    if m in used and not joins(m, k) or (m, e) in best: continue
                    t += 1; heapq.heappush(heap, (cost + (1.41 if e % 2 else 1) + (0, .8, 2.4)[abs(turn)], t, m, e, (n, d)))
        inputs.sort(key=lambda v: v[1][0] + v[1][1] * .35)
        for k, n, g_in in inputs:
            first = DIRS.index((n[0] - g_in[0], n[1] - g_in[1])); path = link(k, n, first)
            if not path: stuck.append((k, n, first)); continue
            s = nets[path[0]]; used.update(path); used.update(half(p, q) for p, q in zip(path, path[1:]))
            lead[n] = col, hot = gates[s][2], gates[s][1]
            cable([X(p) for p in path], col, hot)
            fan[s] += 1; fed[k].add(s)
            for p in path: nets.setdefault(p, s)
        def stub(n, d, col, hot):            # a wire with nowhere to go ends in a via
            path, left = [n], r.randint(1, 5)
            while left:
                m = step(path[-1], d)
                if not inside(m) or m in used or half(path[-1], m) in used: break
                used.update((m, half(path[-1], m))); path.append(m); left -= 1
            if len(path) > 1: cable([X(p) for p in path], col, hot)
            tops.append(self.via(X(path[-1]), col if hot else mix(trace, silk, .45), lw, layer, lift))
        loose = [k for k in range(len(gates)) if not fan[k]]; r.shuffle(loose); jumps = dict.fromkeys(loose, 0)
        for k, n, d in stuck:
            c = [j for j in loose if j != k and j not in fed[k]]
            if c: j = min(c, key=lambda v: (jumps[v], not gates[v][1])); jumps[j] += 1; fed[k].add(j); lead[n] = gates[j][2], gates[j][1]
            stub(n, d, *lead.get(n, (trace, False)))
        for k, (kind, hot, col, T, N, d) in enumerate(gates):
            if not fan[k]: a, b = N(3, 0), N(2, 0); stub(a, DIRS.index((a[0] - b[0], a[1] - b[1])), col, hot)
            # legs are wires of their own, so they meet whatever asset stands here
            for b in ([0] if kind == 'not' else [-1, 1]):
                cable([X(T(*q)) for q in ((-3, b), (-2.2, b), (-1.75, b * .62), (-.5, b * .62))], *lead.get(N(-3, b), (trace, False)), 'leg')
            cable([X(T(.9, 0)), X(T(3, 0))], col, hot, 'leg')
            x, y = X(T(0, 0))
            tops.append(Slot(x, y, g * 1.35, kind + '-gate', col if hot else mix(trace, silk, .75), d * math.pi / 4, lift * 1.1, layer=layer, glow=float(hot), unit=g, role='main', data='board'))
        if even:
            mains = [s for s in tops if s.role == 'main']
            for s in mains: s.cell = int(s.x // (gx * 10)), int(s.y // (gy * 6))
            out = [self.tile(s.cell[0] * gx * 10, s.cell[1] * gy * 6, (s.cell[0] + 1) * gx * 10, (s.cell[1] + 1) * gy * 6, s.color, s.cell) for s in mains] + out
        return out + tops
