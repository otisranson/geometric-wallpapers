from .base import Gate, OR_BODY, XOR_BACK


class XorGate(Gate):
    name, kind = 'xor-gate', 'gate'
    body_outline = OR_BODY
    bubble = False
    back = XOR_BACK
