"""Shim de compatibilidad: la implementación vive en core/red/red_en_vivo.py."""
import sys as _sys
from core.red import red_en_vivo as _impl
_sys.modules[__name__] = _impl
