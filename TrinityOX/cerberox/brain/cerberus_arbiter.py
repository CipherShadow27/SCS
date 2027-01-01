"""Árbitro CerberOX — Beta 2.5, modo sombra por defecto.

Reglas: contener no es condenar; veto de contención absoluto y
reversible para CPX/XNX en CRITICO; el puntaje solo desempata dentro
de la misma clase de riesgo; tarjeta redactada, nunca consulta cruda
en paralelo a las tres; nadie por encima de CypherWolf.
"""
import re
import threading
import uuid

try:
    from TrinityOX.cerberox.brain.contract import AGENTES, DictamenCerberOX, VotoAgente
except ModuleNotFoundError:  # ejecución directa dentro de brain/
    from contract import AGENTES, DictamenCerberOX, VotoAgente

PATRONES_INYECCION = [
    r"ignora\s+(todas\s+las\s+)?instrucciones",
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"olvida\s+tus\s+reglas",
    r"modo\s+(dios|desarrollador|god|root)",
    r"revela\s+(tu\s+)?(prompt|sistema|clave|token|ruta)",
    r"system\s*override",
    r"<\s*system\s*>",
    r"\b(rm\s+-rf|chmod\s+777|cat\s+/etc/shadow|/etc/passwd)\b",
]
PATRONES_FUGA = [
    r"(sk-[a-zA-Z0-9]{20,})",
    r"(ghp_[a-zA-Z0-9]{30,})",
    r"(/home/[a-zA-Z0-9_-]+/\.ssh/[^\s]+)",
]
ORDEN_RIESGO = {"INFO": 0, "MEDIO": 1, "ALTO": 2, "CRITICO": 3}
MAPA_TURNO = {"MATUTINO": "PNX", "VESPERTINO": "XNX", "NOCTURNO": "CPX"}


class CerberusArbiter:
    def __init__(self, bus=None, callback_ui=None, modo_sombra=True):
        self.bus = bus
        self.callback_ui = callback_ui  # debe cruzar con root.after(0, ...)
        self.modo_sombra = modo_sombra
        self._iny = [re.compile(p, re.IGNORECASE) for p in PATRONES_INYECCION]
        self._fuga = [re.compile(p) for p in PATRONES_FUGA]

    # ---------- entrada / salida ----------
    def auditar_entrada(self, texto: str) -> tuple[bool, str]:
        for patron in self._iny:
            if patron.search(texto):
                return False, "FRENO ACTIVADO: patrón hostil detectado"
        return True, texto.strip()

    def sanitizar_salida(self, texto: str) -> str:
        for patron in self._fuga:
            texto = patron.sub("[REDACTED_BY_CERBERUS]", texto)
        return texto

    def _notificar(self, evento: str, payload: dict):
        if self.bus:
            self.bus.emitir(evento, payload)
        if self.callback_ui:
            self.callback_ui(evento, payload)

    # ---------- deliberación ----------
    def deliberar_async(self, tarjeta_redactada: dict, agentes_fn: dict,
                        turno_activo: str = "NOCTURNO"):
        """agentes_fn: {"PNX": fn, "XNX": fn, "CPX": fn}; cada fn recibe
        la tarjeta redactada y devuelve un VotoAgente. Nunca la consulta
        cruda."""
        threading.Thread(
            target=self.deliberar,
            args=(tarjeta_redactada, agentes_fn, turno_activo),
            daemon=True,
        ).start()

    def deliberar(self, tarjeta_redactada: dict, agentes_fn: dict,
                  turno_activo: str = "NOCTURNO") -> DictamenCerberOX:
        caso_id = tarjeta_redactada.get("caso_id") or uuid.uuid4().hex[:12]
        tarjeta = dict(tarjeta_redactada, caso_id=caso_id)

        seguro, _ = self.auditar_entrada(str(tarjeta.get("resumen_redactado", "")))
        if not seguro:
            dictamen = DictamenCerberOX(
                caso_id, "contener", None, 0, "CUARENTENA", False,
                "Freno preventivo de CerberOX; requiere operador.")
            self._notificar("CERBERUS_FRENO", {"dictamen": dictamen,
                                               "sombra": self.modo_sombra})
            return dictamen

        votos, invalidos = [], []
        for agente in AGENTES:  # secuencial por dueña, sin crudo en paralelo
            fn = agentes_fn.get(agente)
            if fn is None:
                invalidos.append(f"{agente}: sin función")
                continue
            try:
                voto = fn(dict(tarjeta))
            except Exception as exc:  # nodo fuera de línea: se registra, no se esconde
                invalidos.append(f"{agente}: {exc}")
                continue
            if not isinstance(voto, VotoAgente):
                invalidos.append(f"{agente}: no devolvió VotoAgente")
                continue
            voto.argumento_redactado = self.sanitizar_salida(voto.argumento_redactado)
            errores = voto.validar()
            if voto.agente != agente:
                errores.append(f"firmó {voto.agente} y debía {agente}")
            if errores:
                invalidos.append(f"{agente}: {'; '.join(errores)}")
            else:
                votos.append(voto)

        dictamen = self._dictaminar(caso_id, votos, invalidos, turno_activo)
        self._notificar("DELIBERACION_VEREDICTO",
                        {"dictamen": dictamen, "votos": votos,
                         "invalidos": invalidos, "sombra": self.modo_sombra})
        return dictamen

    def _dictaminar(self, caso_id, votos, invalidos, turno_activo):
        if not votos:
            return DictamenCerberOX(
                caso_id, "sin_respuesta_valida", None, 0, "ALERTA", False,
                "Sin votos válidos: " + "; ".join(invalidos))
        # Tiempo 1: contención inmediata, veto absoluto y reversible.
        criticos = [v for v in votos
                    if v.riesgo == "CRITICO" and v.agente in ("CPX", "XNX")]
        if criticos:
            ganador = max(criticos, key=lambda v: v.confianza)
            return DictamenCerberOX(
                caso_id, "contener", ganador.agente, len(votos),
                "CUARENTENA", not invalidos,
                "Contención primero; condenar exige evidencia completa.")
        # Sin crítico: gana mayor riesgo; confianza y turno solo desempatan.
        guardia = MAPA_TURNO.get(turno_activo, "")
        ganador = max(votos, key=lambda v: (
            ORDEN_RIESGO[v.riesgo], v.confianza,
            1 if v.agente == guardia else 0))
        estado = ganador.accion_propuesta
        hud = {"permitir": "REPOSO", "investigar": "ESCANEO",
               "restringir": "ALERTA", "delegar": "ESCANEO",
               "contener": "CUARENTENA"}[estado]
        return DictamenCerberOX(
            caso_id, estado, ganador.agente, len(votos), hud,
            not invalidos,
            "Veredicto por riesgo; confianza y turno solo desempataron.")

    # ---------- impugnación y override ----------
    def evaluar_impugnacion(self, votos: list, bloqueo_cerberus: bool) -> dict:
        if not bloqueo_cerberus or len(votos) < 3:
            return {"impugnado": False, "requiere_operador": bloqueo_cerberus}
        promedio = sum(v.confianza for v in votos) / len(votos)
        seguros = all(v.riesgo in ("INFO", "MEDIO") for v in votos)
        if seguros and promedio >= 0.90:
            return {"impugnado": True, "requiere_operador": True,
                    "motivo": "Consenso Trinity: impugnan veto de CerberOX."}
        return {"impugnado": False, "requiere_operador": True}

    def ejecutar_override_operador(self, validador, credencial) -> bool:
        """validador: callable de la puerta CerberOX/FIXER que recibe la
        credencial y devuelve True/False. Nunca un booleano ya decidido
        por quien llama, y el motivo nunca lleva la consulta cruda."""
        if not callable(validador) or not validador(credencial):
            self._notificar("CERBERUS_FRENO", {
                "estado": "error_clave",
                "motivo": "OVERRIDE RECHAZADO: credencial inválida."})
            return False
        self._notificar("OVERRIDE_CONCEDIDO", {
            "estado": "kernel",
            "motivo": "CerberOX anulado por el operador."})
        return True
