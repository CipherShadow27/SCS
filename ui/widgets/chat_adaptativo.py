"""Shim de compatibilidad: la implementación vive en ui/widgets/chat/chat_adaptativo.py."""
import sys as _sys
from ui.widgets.chat import chat_adaptativo as _impl
_sys.modules[__name__] = _impl
