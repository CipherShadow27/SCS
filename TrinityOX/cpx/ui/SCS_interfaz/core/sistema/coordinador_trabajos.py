# OPT-P0-V1 coordinador unico de trabajos SCS.
"""Un trabajo a la vez entre PNX/XNX/CPX y UTIL_DECK.

Contrato decidido: sensores una vez por su IA duena, sin
escaneos paralelos. El dueno es el objeto pantalla; tomar()
es reentrante para el mismo dueno y liberar() solo libera
si el dueno coincide, para que una pantalla no suelte el
trabajo de otra.
"""
import threading

_candado = threading.Lock()
_dueno = None
_nombre = ""


def tomar(dueno, nombre="trabajo"):
    global _dueno, _nombre
    with _candado:
        if _dueno is None or _dueno is dueno:
            _dueno = dueno
            _nombre = nombre
            return True
        return False


def liberar(dueno):
    global _dueno, _nombre
    with _candado:
        if _dueno is dueno:
            _dueno = None
            _nombre = ""
    return False


def ocupado_por_otro(dueno):
    with _candado:
        return _dueno is not None and _dueno is not dueno


def dueno_actual():
    with _candado:
        return _nombre if _dueno is not None else ""
