# brain/asistente.py — Asistente Trinity, capa lógica
#
# No es UI: decide QUÉ avisar y QUIÉN responde, según la estructura
# en asistente_trinity_estructura.md. La tarjeta en sí está en
# ui/widgets/notificacion_ia.py (AsistenteTrinity).
#
# Fase 1, sin LLM: mensajes por plantilla, en el tono de cada IA.
# PNX primero: error de script, guía, dudas. XNX: CPU/RAM.
# CPX: seguridad, riesgo alto actúa de inmediato y luego reporta.
#
# Uso en dashboard_frame.py:
#   from brain.asistente import AsistenteTrinity
#   self.asistente = AsistenteTrinity(self.main_area)
#   self.asistente.avisar("cpu_alto", "CPU en 87% desde hace 10 s.")

try:
    from ui.widgets.ia.notificacion_ia import AsistenteTrinity, EVENTO_IA, IAS, MENSAJES
except Exception:
    AsistenteTrinity = None
    EVENTO_IA = {}
    IAS = {}
    MENSAJES = {}

# Umbrales de Fase 1, los mismos de KERNEL > RED_NEURAL.
UMBRAL_CPU = 80   # % sostenido 10 s (5 lecturas de 2 s)
UMBRAL_RAM = 85   # % de RAM usada
COOLDOWN_MIN = 5
