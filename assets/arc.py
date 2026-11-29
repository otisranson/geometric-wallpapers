import math
from .base import Run


class Arc(Run):
    """A quarter circle."""
    name, kind = 'arc', 'path'
    sample = [(-1 + 2 * math.sin(k * math.pi / 24), 1 - 2 * math.cos(k * math.pi / 24)) for k in range(13)]
