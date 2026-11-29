from .base import Block


class Slab(Block):
    """A flat sheet cut to whatever outline the slot gives."""
    name, kind = 'slab', 'solid'
    outline = [(-1, -.5), (1, -.5), (1, .5), (-1, .5)]

    def __init__(self, slot):
        super().__init__(slot)
        if slot.corners: self.base = list(slot.corners)
