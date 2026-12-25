"""Shim de compatibilidad: la implementación vive en core/sistema/procesos_scs.py."""
import sys as _sys
from core.sistema import procesos_scs as _impl
_sys.modules[__name__] = _impl
