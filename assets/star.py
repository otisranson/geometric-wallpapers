from .base import Block, regular


class Star(Block):
    """Five points."""
    name, kind = 'star', 'polygon'
    outline = [(x * r, y * r) for (x, y), r in zip(regular(10), (1, .45) * 5)]
