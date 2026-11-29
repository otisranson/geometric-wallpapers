from .base import Block, TAU, regular


class Octagon(Block):
    """Eight sides."""
    name, kind = 'octagon', 'polygon'
    outline = regular(8, TAU / 16)
    fills = True
