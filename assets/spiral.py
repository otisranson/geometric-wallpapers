import math
from .base import Asset, Slot
from .wire import Wire


class Spiral(Asset):
    """A coil, wound outward from its middle. It turns when the template turns it."""
    name, kind = 'spiral', 'solid'
    TURNS, STEPS = 2.75, 44

    def shapes(self, pose):
        s, pts = self.slot, []
        for k in range(self.STEPS + 1):
            t = (k / self.STEPS) ** .7       # closer steps outside, where the curve is long
            a = s.turn + pose.turn + math.tau * self.TURNS * t
            pts.append((s.x + s.r * .92 * t * math.cos(a), s.y + s.r * .92 * t * math.sin(a)))
        coil = Slot(s.x, s.y, s.r, color=s.color, path=pts, width=s.r * .15, height=min(s.height, s.r * .3), glow=s.glow, layer=s.layer)
        yield from Wire(coil).shapes(pose)
