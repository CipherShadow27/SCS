"""Shim de compatibilidad: la implementación vive en core/registro/registro_eventos.py."""
import sys as _sys
from core.registro import registro_eventos as _impl
_sys.modules[__name__] = _impl
