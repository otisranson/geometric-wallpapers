from .base import Gate, OR_BODY


class NorGate(Gate):
    name, kind = 'nor-gate', 'gate'
    body_outline = OR_BODY
    bubble = True
