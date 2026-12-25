"""Shim de compatibilidad: la implementación vive en ui/widgets/chat/pnx_chat_amplio.py."""
import sys as _sys
from ui.widgets.chat import pnx_chat_amplio as _impl
_sys.modules[__name__] = _impl
