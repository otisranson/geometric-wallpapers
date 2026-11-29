"""The layouts, one per file. A template has a background and a list of slots; assets fill the slots."""
import importlib, pkgutil
from .base import Template

def catalog():
    found = {}
    for m in sorted(pkgutil.iter_modules(__path__), key=lambda m: m.name):
        if m.name == 'base': continue
        for c in vars(importlib.import_module(f'{__name__}.{m.name}')).values():
            if isinstance(c, type) and issubclass(c, Template) and c.__module__ == f'{__name__}.{m.name}' and c.name: found[c.name] = c
    return found
