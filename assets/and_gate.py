from .base import Gate, AND_BODY


class AndGate(Gate):
    name, kind = 'and-gate', 'gate'
    body_outline = AND_BODY
    bubble = False
