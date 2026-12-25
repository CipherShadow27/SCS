"""Shim de compatibilidad: la implementación vive en core/red/red_transiciones.py."""
import sys as _sys
from core.red import red_transiciones as _impl
_sys.modules[__name__] = _impl
