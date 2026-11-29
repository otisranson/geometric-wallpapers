from .base import Asset, mix, regular, BLACK, WHITE


class Cube(Asset):
    """A cube seen corner-on: three faces that fill a hexagon."""
    name, kind = 'cube', 'solid'
    FACES = ((5, 0, 1), WHITE, .09), ((1, 2, 3), BLACK, .22), ((3, 4, 5), BLACK, .42)   # top, right, left

    def shapes(self, pose):
        s, c = self.slot, tuple(v * pose.light for v in self.slot.color)
        p = list(s.corners) if s.cell is not None and s.corners and len(s.corners) == 6 else [(x, y - pose.lift) for x, y in self.at(regular(6), .985)]
        mid = (s.x, s.y - pose.lift)
        for ks, to, t in self.FACES:
            q = [p[k] for k in ks] + [mid]
            yield 'face', [(x, y, 0) for x, y in q], mix(c, to, t), to == WHITE
