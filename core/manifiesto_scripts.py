"""Shim de compatibilidad: la implementación vive en core/registro/manifiesto_scripts.py."""
import sys as _sys
from core.registro import manifiesto_scripts as _impl
_sys.modules[__name__] = _impl
