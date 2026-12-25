"""Shim de compatibilidad: la implementación vive en core/registro/expediente.py."""
import sys as _sys
from core.registro import expediente as _impl
_sys.modules[__name__] = _impl
