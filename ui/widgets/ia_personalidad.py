"""Shim de compatibilidad: la implementación vive en ui/widgets/ia/ia_personalidad.py."""
import sys as _sys
from ui.widgets.ia import ia_personalidad as _impl
_sys.modules[__name__] = _impl
