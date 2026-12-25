"""Shim de compatibilidad: la implementación vive en core/sistema/resource_manager.py."""
import sys as _sys
from core.sistema import resource_manager as _impl
_sys.modules[__name__] = _impl
