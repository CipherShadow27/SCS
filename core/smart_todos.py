"""Shim de compatibilidad: la implementación vive en core/ia/smart_todos.py."""
import sys as _sys
from core.ia import smart_todos as _impl
_sys.modules[__name__] = _impl
