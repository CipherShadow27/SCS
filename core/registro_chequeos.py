"""Shim de compatibilidad: la implementación vive en core/registro/registro_chequeos.py."""
import sys as _sys
from core.registro import registro_chequeos as _impl
_sys.modules[__name__] = _impl
