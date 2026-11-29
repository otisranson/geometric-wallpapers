from .base import Gate, AND_BODY


class NandGate(Gate):
    name, kind = 'nand-gate', 'gate'
    body_outline = AND_BODY
    bubble = True
