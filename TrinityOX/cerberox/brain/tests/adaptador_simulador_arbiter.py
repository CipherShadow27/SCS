"""Adaptador para simulador_arbiter.py tras unificar el brain.

Uso en el simulador, sustituyendo la llamada a _ejecutar_pipeline:

    from TrinityOX.cerberox.brain.tests.adaptador_simulador_arbiter import deliberar_desde_simulador
    deliberar_desde_simulador(self.arbiter, consulta, agentes_fn, turno)

agentes_fn conserva el formato viejo del simulador:
{"pnx": fn, "xnx": fn, "cpx": fn} y cada fn devuelve un dict con
accion/confianza/riesgo/argumento. Aquí se convierte a VotoAgente.
"""
from TrinityOX.cerberox.brain.contract import VotoAgente

_RIESGO = {"BAJO": "INFO", "INFO": "INFO", "MEDIO": "MEDIO",
           "ALTO": "ALTO", "CRITICO": "CRITICO", "CRÍTICO": "CRITICO"}
_ACCION = {"permitir": "permitir", "aprobar": "permitir",
           "ejecutar_tarea": "permitir",
           "contener": "contener", "bloquear": "contener",
           "investigar": "investigar", "auditar": "investigar",
           "restringir": "restringir", "delegar": "delegar"}


def _adaptar(agente, fn):
    def votar(tarjeta):
        res = fn(tarjeta.get("resumen_redactado", ""))
        if isinstance(res, VotoAgente):
            return res
        return VotoAgente(
            agente=agente,
            caso_id=tarjeta["caso_id"],
            riesgo=_RIESGO.get(str(res.get("riesgo", "INFO")).upper(), "INFO"),
            accion_propuesta=_ACCION.get(
                str(res.get("accion", "investigar")).lower(), "investigar"),
            argumento_redactado=str(res.get("argumento", "sin argumento")),
            confianza=float(res.get("confianza", 0.0)),
            requiere_humano=bool(res.get("requiere_humano", False)),
        )
    return votar


def deliberar_desde_simulador(arbiter, consulta, agentes_fn, turno="NOCTURNO"):
    agentes = {clave.upper(): _adaptar(clave.upper(), fn)
               for clave, fn in agentes_fn.items()}
    return arbiter.deliberar(
        {"resumen_redactado": consulta}, agentes, turno)
