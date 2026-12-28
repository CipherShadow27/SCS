from dataclasses import dataclass, field
from typing import Literal, Optional

AgenteID = Literal["PNX", "XNX", "CPX"]
NivelRiesgo = Literal["INFO", "WARN", "STRIKE", "CRITICAL"]

@dataclass
class RespuestaAgente:
    origen: AgenteID
    mensaje_ui: str                          # Texto limpio para el Deck / Tarjeta
    nivel_riesgo: NivelRiesgo = "INFO"
    comando_sugerido: Optional[str] = None   # Siempre en solo lectura salvo autorización CPX
    pasos_plan: list[str] = field(default_factory=list)  # Solo PNX lo llena; XNX/CPX lo dejan vacío []
    strikes_acumulados: int = 0              # Usado por XNX (0 a 3); PNX/CPX lo dejan en 0
    delegar_a: Optional[AgenteID] = None     # Si un agente pasa la estafeta a otro
    motivo_delegacion: str = ""
