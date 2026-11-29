from .base import Block, TAU, regular


class Square(Block):
    """Four equal sides."""
    name, kind = 'square', 'polygon'
    outline = regular(4, TAU / 8)
    fills = True
