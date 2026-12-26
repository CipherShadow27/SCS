# CHAT-ADAPTATIVO-V1
"""Panel de chat Genesis/asistente: adaptativo, no fijo.

Se abre desde la tarjeta de la IA en guardia en Genesis (o desde
Preguntar en una tarjeta de aviso), dentro de la misma ventana.
La implementacion vive en ui/widgets/chat_adaptativo.py.
"""
try:
    from ui.widgets.chat.chat_adaptativo import ChatOverlay
except Exception:
    ChatOverlay = None

__all__ = ["ChatOverlay"]
