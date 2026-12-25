"""Shim de compatibilidad: la implementación vive en ui/widgets/carga/loading_frame.py."""
import sys as _sys
from ui.widgets.carga import loading_frame as _impl
_sys.modules[__name__] = _impl
