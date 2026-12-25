"""Shim de compatibilidad: la implementación vive en core/ia/plan_pnx_pendiente.py."""
import sys as _sys
from core.ia import plan_pnx_pendiente as _impl
_sys.modules[__name__] = _impl
