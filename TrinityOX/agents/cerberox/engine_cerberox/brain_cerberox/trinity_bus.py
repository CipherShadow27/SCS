# core/trinity_bus.py
class TrinityBus:
    """Bus de eventos interno para comunicar PNX, XNX, CPX y CerberusDaemon sin acoplarlos."""
    def __init__(self):
        self._suscriptores = {}

    def suscribir(self, evento: str, callback):
        self._suscriptores.setdefault(evento, []).append(callback)

    def emitir(self, evento: str, datos: dict = None):
        for fn in self._suscriptores.get(evento, []):
            try:
                fn(datos or {})
            except Exception as e:
                print(f"[BUS ERROR] En evento '{evento}': {e}")
