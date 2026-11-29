from .base import Gate, NOT_BODY


class NotGate(Gate):
    name, kind = 'not-gate', 'gate'
    body_outline = NOT_BODY
    bubble = True
    inputs = (0,)
