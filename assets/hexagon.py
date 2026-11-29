from .base import Block, regular


class Hexagon(Block):
    """Six sides."""
    name, kind = 'hexagon', 'polygon'
    outline = regular(6)
    fills = True
