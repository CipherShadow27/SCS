"""Shim de compatibilidad: la implementación vive en core/ia/acciones_pnx.py."""
import sys as _sys
from core.ia import acciones_pnx as _impl
_sys.modules[__name__] = _impl
