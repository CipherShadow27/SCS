"""Shim de compatibilidad: la implementación vive en core/kernel/roles_db.py."""
import sys as _sys
from core.kernel import roles_db as _impl
_sys.modules[__name__] = _impl
