from .base import Block, regular


class Pentagon(Block):
    """Five sides."""
    name, kind = 'pentagon', 'polygon'
    outline = regular(5)
    fills = True
