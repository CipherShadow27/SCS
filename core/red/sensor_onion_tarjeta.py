# core/sensor_onion_tarjeta.py — XentinelX detecta, CypherX dictamina
#
# Conecta el sensor .onion (TrinityOX/xnx/sentinel_watch/scs_xnx_onion_sensor.py)
# a la tarjeta de notificación. Fase solo-aviso: NINGUNA acción
# automática, ni matar procesos ni contención. La regla de riesgo
# alto de CypherX (matar proceso sospechoso, contención solo con
# persistencia, reportar evidencia) queda para la fase siguiente,
# cuando Adamska valide esta.
#
# Ritmo ligero para el Core2Quad: chequeo --ligero del sensor cada
# 5 min (procesos, puertos, torrc, persistencia y crontab; sin
# barrer los archivos del home, eso tarda hasta 60 s y sigue siendo
# manual desde el módulo de XentinelX).
#
# Dictamen CypherX según nivel máximo detectado por XentinelX:
#   INFO  Tor Browser abierto normal: silencio, sin tarjeta.
#   BAJO  solo log, sin alarma.
#   MEDIO tarjeta CPX que propone y espera confirmación.
#   ALTO  tarjeta CPX de alerta (tipo "seguridad": la tarjeta suena
#         alerta_cpx si el toggle de sonido está activo).
# Mismo evento no repite cada ciclo: solo avisa al cambiar la huella
# de eventos o al escalar de nivel, con cooldown de 5 min por nivel.
#
# Simulación segura (sin tocar nada real):
#   SCS_ONION_SIMULAR=medio python3 main.py   (o =alto / =bajo)
#   python3 core/sensor_onion_tarjeta.py --simular alto
#   python3 core/sensor_onion_tarjeta.py --revisar   (chequeo ligero)

import hashlib
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

NIVELES = {"INFO": 0, "BAJO": 1, "MEDIO": 2, "ALTO": 3}
COOLDOWN_SEG = 5 * 60

_SIMULADOS = {
    "bajo": [("BAJO", "BAJO direccion .onion v3 en nota de prueba")],
    "medio": [("MEDIO", "MEDIO proceso desconocido hablando a Tor: "
                        "simulacion segura, sin proceso real")],
    "alto": [("ALTO", "ALTO direccion .onion v3 en autostart: "
                      "simulacion segura, sin archivo real")],
}


def parsear_salida(texto):
    """[(nivel, linea)] desde la salida del sensor. Solo [!!]."""
    eventos = []
    for linea in (texto or "").splitlines():
        if "[!!]" not in linea:
            continue
        resto = linea.split("[!!]", 1)[1].strip()
        palabra = resto.split(" ", 1)[0].upper() if resto else ""
        if palabra in NIVELES:
            eventos.append((palabra, resto))
    return eventos


def nivel_maximo(eventos):
    nivel = "INFO"
    for n, _ in eventos:
        if NIVELES[n] > NIVELES[nivel]:
            nivel = n
    return nivel


def huella(eventos):
    """Huella de los eventos BAJO+; INFO (Tor abierto) no cuenta."""
    graves = sorted(linea for n, linea in eventos if NIVELES[n] >= 1)
    return hashlib.sha1("\n".join(graves).encode()).hexdigest()


def _evidencia(eventos, nivel):
    for n, linea in eventos:
        if n == nivel:
            texto = linea[len(nivel):].strip()
            return texto[:90] + ("..." if len(texto) > 90 else "")
    return "sin detalle"


def mensaje_tarjeta(eventos, nivel):
    ev = _evidencia(eventos, nivel)
    if nivel == "ALTO":
        return ("XentinelX detectó señal .onion. Riesgo ALTO: " + ev +
                ". Alerta sin acción automática en esta fase; "
                "revisa y decide tú.")
    return ("XentinelX detectó señal .onion. Riesgo MEDIO: " + ev +
            ". Propongo revisar; espero tu confirmación, "
            "sin acción automática.")


class VigilanteOnion:
    """Estado entre ciclos: huella, nivel y cooldown por nivel."""

    def __init__(self, raiz=None, reloj=time.time):
        self.raiz = Path(raiz) if raiz else Path(__file__).resolve().parents[1]
        self._reloj = reloj
        self._huella = None
        self._nivel = "INFO"
        self._ultima_tarjeta = {}  # nivel -> timestamp
        self._simulado = False

    def evaluar(self, eventos):
        """Decide: accion nada|log|tarjeta, nivel, mensaje, tipo."""
        nivel = nivel_maximo(eventos)
        h = huella(eventos)
        cambio = h != self._huella
        escalada = NIVELES[nivel] > NIVELES[self._nivel]
        resuelto = (self._huella is not None and cambio
                    and NIVELES[nivel] == 0 and NIVELES[self._nivel] >= 1)
        self._huella = h
        self._nivel = nivel
        decision = {"accion": "nada", "nivel": nivel,
                    "mensaje": None, "tipo": None, "eventos": eventos}
        if NIVELES[nivel] == 0:
            if resuelto:
                decision["accion"] = "log"
            return decision
        if nivel == "BAJO":
            if cambio:
                decision["accion"] = "log"
            return decision
        # MEDIO / ALTO: tarjeta solo si cambió o escaló, con cooldown.
        if not (cambio or escalada):
            return decision
        ahora = self._reloj()
        if ahora - self._ultima_tarjeta.get(nivel, 0) < COOLDOWN_SEG:
            decision["accion"] = "log"
            return decision
        self._ultima_tarjeta[nivel] = ahora
        decision["accion"] = "tarjeta"
        decision["mensaje"] = mensaje_tarjeta(eventos, nivel)
        # ALTO usa tipo "seguridad": notificacion_ia suena alerta_cpx
        # con ese tipo si el toggle de sonido está activo.
        decision["tipo"] = "seguridad" if nivel == "ALTO" else "onion_medio"
        return decision

    def registrar_log(self, decision):
        try:
            from core.registro import registro_eventos as _reg
            _nivel = decision.get('nivel', 'INFO')
            _reg.seguridad(
                'sensor_onion',
                resultado=str(decision.get('accion', 'log')),
                detalle=f"nivel={_nivel} "
                        f"{decision.get('mensaje') or ''}",
                nivel={'ALTO': 'error', 'MEDIO': 'warn'}
                .get(_nivel, 'info'))
        except Exception:
            pass
        try:
            carpeta = self.raiz / "logs"
            carpeta.mkdir(exist_ok=True)
            ruta = carpeta / ("asistente_%s.log"
                              % datetime.now().strftime("%Y-%m-%d"))
            lineas = ["%s [onion/%s] accion=%s" % (
                datetime.now().strftime("%H:%M:%S"),
                decision["nivel"], decision["accion"])]
            lineas += ["  " + linea for _, linea in decision["eventos"]]
            with ruta.open("a", encoding="utf-8") as f:
                f.write("\n".join(lineas) + "\n")
        except Exception:
            pass

    def _eventos(self):
        simular = os.environ.get("SCS_ONION_SIMULAR", "").strip().lower()
        if simular in _SIMULADOS and not self._simulado:
            self._simulado = True
            return list(_SIMULADOS[simular])
        sensor = (self.raiz / "TrinityOX" / "xnx" / "sentinel_watch"
                  / "scs_xnx_onion_sensor.py")
        try:
            salida = subprocess.run(
                [sys.executable, str(sensor), "--ligero"],
                capture_output=True, text=True, timeout=30).stdout
        except Exception:
            return []
        return parsear_salida(salida)

    def revisar(self):
        """Un ciclo completo. Llamar desde hilo, nunca desde la UI."""
        decision = self.evaluar(self._eventos())
        if decision["accion"] in ("log", "tarjeta"):
            self.registrar_log(decision)
        return decision


if __name__ == "__main__":
    args = sys.argv[1:]
    vigilante = VigilanteOnion()
    if len(args) == 2 and args[0] == "--simular" and args[1] in _SIMULADOS:
        d = vigilante.evaluar(list(_SIMULADOS[args[1]]))
        print("nivel=%s accion=%s tipo=%s" % (d["nivel"], d["accion"], d["tipo"]))
        print(d["mensaje"] or "(sin tarjeta)")
        print("FIN: OK")
    elif args == ["--revisar"]:
        d = vigilante.revisar()
        print("nivel=%s accion=%s" % (d["nivel"], d["accion"]))
        for _, linea in d["eventos"]:
            print("[!!]", linea)
        print("FIN: OK")
    else:
        print("Uso: sensor_onion_tarjeta.py --simular bajo|medio|alto | --revisar")
        raise SystemExit(2)
