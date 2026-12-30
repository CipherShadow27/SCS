from dataclasses import dataclass, field
from typing import Literal, Optional

AgenteID = Literal["PrimeNodeX", "XentinelX", "CypherX", "CerberOX"]
Veredicto = Literal["APPROVE", "REJECT", "DELEGATE_WATCH", "QUARANTINE"]

@dataclass
class VotoAgente:
    agente: AgenteID
    voto: Veredicto
    riesgo_estimado: int          # Escala 0 a 10
    razonamiento_breve: str       # Justificación auditada
    prediccion_preventiva: str    # Qué podría salir mal si se ejecuta (anticipación)

@dataclass
class DictamenCerberOX:
    id_operacion: str
    accion_solicitada: str
    agente_delegado: Optional[AgenteID]
    estado_final: Veredicto
    quorum_alcanzado: bool        # True solo si los 4 emitieron voto válido
    modo_hud_sugerido: str        # "REPOSO", "ESCANEO", "CUARENTENA", "ALERTA"
    condiciones_vigilancia: list[str] = field(default_factory=list)
