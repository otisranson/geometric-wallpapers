from .base import Block, regular


class Triangle(Block):
    """Three sides."""
    name, kind = 'triangle', 'polygon'
    outline = regular(3)
    fills = True
