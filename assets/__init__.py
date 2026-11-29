"""The atomic parts, one per file. Drop a file in here that defines an Asset and it can be used anywhere."""
import importlib, pkgutil
from .base import Asset

def catalog():
    found = {}
    for m in sorted(pkgutil.iter_modules(__path__), key=lambda m: m.name):
        if m.name == 'base': continue
        for c in vars(importlib.import_module(f'{__name__}.{m.name}')).values():
            if isinstance(c, type) and issubclass(c, Asset) and c.__module__ == f'{__name__}.{m.name}': found[c.name] = c
    return found
