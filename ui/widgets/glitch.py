"""Shim de compatibilidad: la implementación vive en ui/widgets/efectos/glitch.py."""
import sys as _sys
from ui.widgets.efectos import glitch as _impl
_sys.modules[__name__] = _impl
