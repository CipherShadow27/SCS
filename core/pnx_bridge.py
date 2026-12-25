"""Shim de compatibilidad: la implementación vive en core/ia/pnx_bridge.py."""
import sys as _sys
from core.ia import pnx_bridge as _impl
_sys.modules[__name__] = _impl
