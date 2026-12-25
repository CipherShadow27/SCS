"""Shim de compatibilidad: la implementación vive en core/kernel/kernel_salud.py."""
import sys as _sys
from core.kernel import kernel_salud as _impl
_sys.modules[__name__] = _impl
