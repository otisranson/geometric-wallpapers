from .base import Block, regular


class Circle(Block):
    """A 24-sided polygon, close enough to round."""
    name, kind = 'circle', 'polygon'
    outline = regular(24)
