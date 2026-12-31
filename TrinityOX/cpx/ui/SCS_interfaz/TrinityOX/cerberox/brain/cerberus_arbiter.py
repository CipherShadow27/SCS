import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor

class CerberusArbiter:
    """
    Motor de deliberación y firewall de contexto en segundo plano.
    1. Frena inyecciones de prompt y fugas de rutas/credenciales antes de analizar.
    2. Recoge veredictos de PNX, XNX y CPX en paralelo.
    3. Decide qué guardián gana la deliberación según riesgo, confianza y turno.
    """

    # Patrones de intento de manipulación o extracción de contexto interno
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

    # Patrones sensibles que nunca deben salir en respuestas o logs externos
    PATRONES_FUGA = [
        r"(sk-[a-zA-Z0-9]{20,})",               # API Keys tipo OpenAI
        r"(ghp_[a-zA-Z0-9]{30,})",              # Tokens GitHub
        r"(/home/[a-zA-Z0-9_-]+/\.ssh/[^\s]+)",  # Rutas de llaves SSH
    ]

    def __init__(self, bus=None, callback_ui=None):
        self.bus = bus
        self.callback_ui = callback_ui  # Función segura con root.after(0, ...)
        self._compilados_iny = [re.compile(p, re.IGNORECASE) for p in self.PATRONES_INYECCION]
        self._compilados_fuga = [re.compile(p) for p in self.PATRONES_FUGA]

    def auditar_entrada(self, texto: str) -> tuple[bool, str]:
        """Valida que la entrada del usuario no contenga inyecciones ni comandos destructivos."""
        for patron in self._compilados_iny:
            if patron.search(texto):
                return False, f"FRENO ACTIVADO: Patrón hostil detectado ('{patron.pattern}')"
        return True, texto.strip()

    def sanitizar_salida(self, texto: str) -> str:
        """Redacta cualquier posible fuga de tokens o rutas privadas en los argumentos."""
        limpio = texto
        for patron in self._compilados_fuga:
            limpio = patron.sub("[REDACTED_BY_CERBERUS]", limpio)
        return limpio

    def deliberar_async(self, consulta: str, agentes_fn: dict, turno_activo: str = "NOCTURNO"):
        """
        Lanza la auditoría y deliberación en segundo plano sin congelar Tkinter.
        agentes_fn = {"pnx": fn_pnx, "xnx": fn_xnx, "cpx": fn_cpx}
        """
        threading.Thread(
            target=self._ejecutar_pipeline,
            args=(consulta, agentes_fn, turno_activo),
            daemon=True
        ).start()

    def _notificar(self, evento: str, payload: dict):
        if self.bus:
            self.bus.emitir(evento, payload)
        if self.callback_ui:
            self.callback_ui(evento, payload)

    def _ejecutar_pipeline(self, consulta: str, agentes_fn: dict, turno_activo: str):
        # FASE 1: Freno preventivo de Cerberus
        es_seguro, detalle = self.auditar_entrada(consulta)
        if not es_seguro:
            self._notificar("CERBERUS_FRENO", {
                "estado": "bloqueo",
                "motivo": detalle,
                "ganador": "CERBERUS",
            })
            return

        self._notificar("DELIBERACION_INICIO", {"estado": "tor", "consulta": detalle})

        # FASE 2: Consulta simultánea a PNX, XNX y CPX con timeout de seguridad
        veredictos = []
        with ThreadPoolExecutor(max_workers=3) as pool:
            futuros = {
                pool.submit(fn, detalle): clave.upper()
                for clave, fn in agentes_fn.items()
            }
            for futuro, nombre_agente in futuros.items():
                try:
                    res = futuro.result(timeout=8.0)
                    res["agente"] = nombre_agente
                    res["argumento"] = self.sanitizar_salida(res.get("argumento", ""))
                    veredictos.append(res)
                except Exception as e:
                    veredictos.append({
                        "agente": nombre_agente,
                        "accion": "SIN_RESPUESTA",
                        "confianza": 0.0,
                        "riesgo": "BAJO",
                        "argumento": f"Nodo fuera de línea: {e}",
                    })

        # FASE 3: Arbitraje ponderado ("A ver quién gana")
        ganador = self._calcular_ganador(veredictos, turno_activo)

        self._notificar("DELIBERACION_VEREDICTO", {
            "ganador": ganador["agente"],
            "veredicto": ganador,
            "todos": veredictos,
        })

    def _calcular_ganador(self, veredictos: list, turno_activo: str) -> dict:
        """
        Reglas de arbitraje:
        - Si CPX o XNX detectan riesgo CRÍTICO con confianza >= 0.80, tienen prioridad de veto.
        - El guardián que esté en su turno activo recibe un bono de +0.10 en ponderación.
        """
        mapa_turno = {"MATUTINO": "PNX", "VESPERTINO": "XNX", "NOCTURNO": "CPX"}
        agente_en_guardia = mapa_turno.get(turno_activo, "")

        mejor_score = -1.0
        elegido = veredictos[0]

        for v in veredictos:
            score = float(v.get("confianza", 0.0))
            riesgo = v.get("riesgo", "BAJO").upper()

            # Bono por turno activo
            if v["agente"] == agente_en_guardia:
                score += 0.10

            # Prioridad de defensa si hay amenaza real
            if riesgo == "CRITICO" and v["agente"] in ("CPX", "XNX") and v.get("confianza", 0) >= 0.80:
                score += 0.35
            elif riesgo == "ALTO":
                score += 0.15

            if score > mejor_score:
                mejor_score = score
                elegido = v

        elegido["puntaje_final"] = round(mejor_score, 2)
        return elegido

    def evaluar_impugnacion(self, veredictos: list, bloqueo_cerberus: bool) -> dict:
        """
        Permite que la Trinidad impugne un freno preventivo de Cerberus
        si los 3 guardianes coinciden con confianza >= 0.90.
        """
        if not bloqueo_cerberus or len(veredictos) < 3:
            return {"impugnado": False, "requiere_operador": bloqueo_cerberus}

        promedio_confianza = sum(v.get("confianza", 0.0) for v in veredictos) / len(veredictos)
        todos_seguros = all(v.get("riesgo", "ALTO") in ("BAJO", "MEDIO") for v in veredictos)

        if todos_seguros and promedio_confianza >= 0.90:
            return {
                "impugnado": True,
                "requiere_operador": True,  # Eleva la decisión final a ti (Human-in-the-Loop)
                "motivo": f"CONSENSO TRINITY ({promedio_confianza:.0%}): Impugnan veto de Cerberus."
            }
        return {"impugnado": False, "requiere_operador": True}

    def ejecutar_override_operador(self, pin_valido: bool, consulta: str) -> bool:
        """Freno supremo del Arquitecto sobre Cerberus."""
        if not pin_valido:
            self._notificar("CERBERUS_FRENO", {
                "estado": "error_clave",
                "motivo": "OVERRIDE RECHAZADO: Credencial del Operador inválida."
            })
            return False

        self._notificar("OVERRIDE_CONCEDIDO", {
            "estado": "kernel",
            "motivo": f"AUTORIZACIÓN ROOT: Cerberus anulado por el Operador para '{consulta}'."
        })
        return True

