"""Shim de compatibilidad: la implementación vive en ui/widgets/ia/pnx_guided_audit.py."""
import sys as _sys
from ui.widgets.ia import pnx_guided_audit as _impl
_sys.modules[__name__] = _impl
