"""Shim de compatibilidad: la implementación vive en core/sistema/coordinador_trabajos.py."""
import sys as _sys
from core.sistema import coordinador_trabajos as _impl
_sys.modules[__name__] = _impl
