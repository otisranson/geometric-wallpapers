from .base import Block, regular


class Via(Block):
    """A raised collar around a hole."""
    name, kind = 'via', 'circuit'
    outline, bevel = regular(20), .9

    def shapes(self, pose):
        yield from super().shapes(pose)
        z = self.slot.height + pose.lift
        yield 'face', [(x, y, z if z > .5 else 0) for x, y in self.at(regular(20), .56)], (1, 3, 2), True
