"""Shim de compatibilidad: la implementación vive en ui/widgets/chat/chat_overlay.py."""
import sys as _sys
from ui.widgets.chat import chat_overlay as _impl
_sys.modules[__name__] = _impl
