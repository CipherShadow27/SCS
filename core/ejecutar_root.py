"""Shim de compatibilidad: la implementación vive en core/sistema/ejecutar_root.py."""
import sys as _sys
from core.sistema import ejecutar_root as _impl
_sys.modules[__name__] = _impl
