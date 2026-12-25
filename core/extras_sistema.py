"""Shim de compatibilidad: la implementación vive en core/kernel/extras_sistema.py."""
import sys as _sys
from core.kernel import extras_sistema as _impl
_sys.modules[__name__] = _impl
