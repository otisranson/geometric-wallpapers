import copy, random
from .base import Asset, Slot, mix, WHITE
from .and_gate import AndGate
from .nand_gate import NandGate
from .nor_gate import NorGate
from .not_gate import NotGate
from .or_gate import OrGate
from .via import Via
from .wire import Wire
from .xor_gate import XorGate

PAIR = (AndGate, NandGate, OrGate, NorGate, XorGate)
# In grid steps, inputs on the left: gates (which, x, y), and wires that run from part to part.
# A wire end listed in vias finishes in a via.
JOIN = dict(                                 # two gates feed a third
    gates=[(PAIR, -2.9, -2), (PAIR, -2.9, 2), (PAIR, 2.7, 0)],
    wires=[[(-6.2, -2.62), (-4, -2.62)], [(-6.2, -1.38), (-4, -1.38)], [(-6.2, 1.38), (-4, 1.38)], [(-6.2, 2.62), (-4, 2.62)],
           [(-1.6, -2), (-.2, -2), (1, -.62), (1.8, -.62)], [(-1.6, 2), (-.2, 2), (1, .62), (1.8, .62)], [(4, 0), (6.2, 0)]],
    vias=[(-6.2, -2.62), (-6.2, -1.38), (-6.2, 1.38), (-6.2, 2.62), (6.2, 0)])
CHAIN = dict(                                # an inverter into one input of a gate
    gates=[((NotGate,), -3, -.62), (PAIR, 2.4, 0)],
    wires=[[(-6.2, -.62), (-3.6, -.62)], [(-2, -.62), (1.5, -.62)], [(-5, 2.6), (-.9, 2.6), (.4, 1.2), (.4, .62), (1.5, .62)], [(3.7, 0), (6.2, 0)]],
    vias=[(-6.2, -.62), (-5, 2.6), (6.2, 0)])
FORK = dict(                                 # one gate drives two
    gates=[(PAIR, -2.9, 0), (PAIR, 3, -2.3), ((NotGate,), 3, 2.3)],
    wires=[[(-6.2, -.62), (-4, -.62)], [(-6.2, .62), (-4, .62)], [(-1.6, 0), (0, 0), (1, -1.68), (2.1, -1.68)], [(0, 0), (1, 2.3), (2.4, 2.3)],
           [(-1.6, -2.92), (2.1, -2.92)], [(4.3, -2.3), (6, -2.3)], [(4.3, 2.3), (6, 2.3)]],
    vias=[(-6.2, -.62), (-6.2, .62), (-1.6, -2.92), (6, -2.3), (6, 2.3)])


class Circuit(Asset):
    """A small circuit: gates wired together, with vias at its ends. Where it stands picks which one."""
    name, kind = 'circuit', 'circuit'
    span = 3

    def __init__(self, slot):
        if slot.unit: slot = copy.copy(slot); slot.r, slot.unit = slot.unit * 3.2, None   # the room of a gate on a board
        super().__init__(slot)
        rng, k = random.Random(f'circuit {slot.x:.0f},{slot.y:.0f}'), slot.r / 6.9
        plan, high = rng.choice((JOIN, CHAIN, FORK)), min(slot.height, k * .8) if k > 12 else 0    # too small to show sides
        put = lambda pts: self.at([(x / 6.9, y / 6.9) for x, y in pts])
        def part(cls, x, y, r, **more):
            (px, py), = put([(x, y)])
            return cls(Slot(px, py, r, color=slot.color, turn=slot.turn, height=high, glow=slot.glow, layer=slot.layer, **more))
        self.parts = [Wire(Slot(slot.x, slot.y, slot.r, color=mix(slot.color, WHITE, .25), path=put(p), width=k * .18, height=high, glow=slot.glow, layer=slot.layer)) for p in plan['wires']]
        self.parts += [part(Via, x, y, k * .34) for x, y in plan['vias']]
        for v in self.parts[-len(plan['vias']):]: v.slot.color = mix(slot.color, WHITE, .25)
        self.parts += [part(rng.choice(kinds), x, y, k * 2.4, unit=k) for kinds, x, y in plan['gates']]

    def shapes(self, pose):
        for p in self.parts: yield from p.shapes(pose)
