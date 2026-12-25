"""Shim de compatibilidad: la implementación vive en ui/widgets/ia/notificacion_ia.py."""
import sys as _sys
from ui.widgets.ia import notificacion_ia as _impl
_sys.modules[__name__] = _impl
