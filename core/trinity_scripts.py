"""Shim de compatibilidad: la implementación vive en core/registro/trinity_scripts.py."""
import sys as _sys
from core.registro import trinity_scripts as _impl
_sys.modules[__name__] = _impl
