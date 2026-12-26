# CORRECCIONES-PERSONALIDAD-IA-V4
# PNX-CHAT-DECK-V1 chat escribible, titulo PrimeNodeX-Deck
# PNX-4-SECCIONES-AJUSTE-V2 sin anotaciones de desarrollo
# PNX-4-SECCIONES-VISUAL-V1 chat zona 3 siempre visible, sin Volver duplicado
# PNX-LAYOUT-PERSISTENCIA-V1
"""Chat amplio PNX: zona de trabajo grande, no cuadrito flotante.

Historial con scroll a todo el ancho, caja multilinea grande,
contexto del paso cargado, Plan siempre visible al mismo paso. Cada
mensaje se guarda redactado en el expediente IA+plan+paso+usuario
y se reanuda al volver, incluso tras reiniciar SCS.
"""
import threading
try:
    import customtkinter as ctk
except Exception:
    ctk=None
COLOR="#4dff88"

if ctk is not None:
    # CORRECCIONES-PERSONALIDAD-IA-V4 PrimeNodeX-Deck con personalidad.
    from ui.widgets.ia.ia_personalidad import (
        DeckPersonalidad as _DeckPNX)
    class PNXChatAmplio(_DeckPNX):
        def __init__(self, master, on_volver=None, usuario=None, **kw):
            super().__init__(master, ia="pnx", on_volver=on_volver, usuario=usuario, **kw)
else:
    PNXChatAmplio=None
