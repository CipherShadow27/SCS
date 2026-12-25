"""Shim de compatibilidad: la implementación vive en core/red/sensor_onion_tarjeta.py."""
import sys as _sys
from core.red import sensor_onion_tarjeta as _impl
_sys.modules[__name__] = _impl
