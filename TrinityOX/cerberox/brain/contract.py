"""Contrato único de veredicto SCS (scs.veredicto/1).

Vive en TrinityOX/cerberox/brain/. Los .md son documentación y van a
docs/; este archivo es el contrato ejecutable que PNX/XNX/CPX cumplen.
"""
from dataclasses import dataclass, field
from typing import Literal, Optional

AgenteID = Literal["PNX", "XNX", "CPX"]
Riesgo = Literal["INFO", "MEDIO", "ALTO", "CRITICO"]
Accion = Literal["permitir", "contener", "investigar", "restringir", "delegar"]

AGENTES = ("PNX", "XNX", "CPX")
RIESGOS = ("INFO", "MEDIO", "ALTO", "CRITICO")
ACCIONES = ("permitir", "contener", "investigar", "restringir", "delegar")


@dataclass
class VotoAgente:
    agente: AgenteID
    caso_id: str
    riesgo: Riesgo
    accion_propuesta: Accion
    argumento_redactado: str
    confianza: float
    requiere_humano: bool
    contrato: str = "scs.veredicto/1"
    evidencia_ref: Optional[str] = None
    pasos_plan: list[str] = field(default_factory=list)   # solo PNX
    strikes: int = 0                                       # solo XNX
    delegar_a: Optional[AgenteID] = None

    def validar(self) -> list[str]:
        errores = []
        if self.contrato != "scs.veredicto/1":
            errores.append("contrato distinto de scs.veredicto/1")
        if self.agente not in AGENTES:
            errores.append(f"agente no exacto: {self.agente!r}")
        if not self.caso_id:
            errores.append("caso_id vacío")
        if self.riesgo not in RIESGOS:
            errores.append(f"riesgo inválido: {self.riesgo!r}")
        if self.accion_propuesta not in ACCIONES:
            errores.append(f"acción inválida: {self.accion_propuesta!r}")
        if not self.argumento_redactado.strip():
            errores.append("argumento_redactado vacío")
        if not 0.0 <= self.confianza <= 1.0:
            errores.append("confianza fuera de 0.0-1.0")
        if self.pasos_plan and self.agente != "PNX":
            errores.append("pasos_plan solo lo llena PNX")
        if self.strikes and self.agente != "XNX":
            errores.append("strikes solo lo llena XNX")
        if self.accion_propuesta == "delegar" and self.delegar_a not in AGENTES:
            errores.append("delegar exige delegar_a exacto")
        return errores


@dataclass
class DictamenCerberOX:
    caso_id: str
    estado_final: str            # contener/investigar/permitir/restringir/delegar/sin_respuesta_valida
    ganador: Optional[AgenteID]
    votos_validos: int
    modo_hud_sugerido: str       # REPOSO/ESCANEO/CUARENTENA/ALERTA
    nada_fuera_de_vista: bool
    motivo: str
    condiciones_vigilancia: list[str] = field(default_factory=list)
