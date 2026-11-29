from .base import Block


class Diamond(Block):
    """A tall rhombus."""
    name, kind = 'diamond', 'polygon'
    outline = [(0, -1), (.62, 0), (0, 1), (-.62, 0)]
    fills = True
