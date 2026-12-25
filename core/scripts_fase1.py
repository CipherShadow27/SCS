"""Shim de compatibilidad: la implementación vive en core/registro/scripts_fase1.py."""
import sys as _sys
from core.registro import scripts_fase1 as _impl
_sys.modules[__name__] = _impl
