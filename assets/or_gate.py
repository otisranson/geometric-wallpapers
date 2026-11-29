from .base import Gate, OR_BODY


class OrGate(Gate):
    name, kind = 'or-gate', 'gate'
    body_outline = OR_BODY
    bubble = False
