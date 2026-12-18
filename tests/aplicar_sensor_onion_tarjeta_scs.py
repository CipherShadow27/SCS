#!/usr/bin/env python3
# aplicar_sensor_onion_tarjeta_scs.py — BigShadow Labs / SCS
#
# Conecta el sensor .onion a la tarjeta de notificación, fase
# solo-aviso: XentinelX detecta, CypherX dictamina y firma la
# tarjeta. Ninguna acción automática (ni matar procesos ni
# contención) hasta que Adamska valide esta fase.
#
# Qué toca, sin reemplazar archivos enteros:
#   1. Crea core/sensor_onion_tarjeta.py (módulo nuevo, lógica de
#      niveles/cooldown/cambio de estado, log y simulación).
#   2. TrinityOX/xnx/scs_sensor_onion_xentinelx.py: modo --ligero
#      (procesos/puertos/torrc/persistencia/crontab; sin barrer los
#      archivos del home). El escaneo completo queda manual.
#   3. ui/dashboard_frame.py: chequeo ligero en hilo cada 5 min
#      (primero a los 15 s), tarjeta CPX según nivel. La UI nunca
#      se bloquea: el hilo deja el resultado y un poll lo recoge.
#
# Uso, desde la raíz de SCS (donde está main.py):
#   python3 aplicar_sensor_onion_tarjeta_scs.py
#
# Idempotente y todo-o-nada: si falta un ancla, no escribe nada.
# Antes de tocar, respalda en /tmp/scs_sensor_onion_tarjeta_respaldo/.
# Después: git diff --stat

import shutil
import sys
from pathlib import Path

RAIZ = Path.cwd()

ARCHIVOS = {
    "sensor": RAIZ / "TrinityOX" / "xnx" / "scs_sensor_onion_xentinelx.py",
    "dashboard": RAIZ / "ui" / "dashboard_frame.py",
}
MODULO = RAIZ / "core" / "sensor_onion_tarjeta.py"
MARCA = "Sensor .onion -> tarjeta CPX (solo aviso)"

CONTENIDO_MODULO = '# core/sensor_onion_tarjeta.py — XentinelX detecta, CypherX dictamina\n#\n# Conecta el sensor .onion (TrinityOX/xnx/scs_sensor_onion_xentinelx.py)\n# a la tarjeta de notificación. Fase solo-aviso: NINGUNA acción\n# automática, ni matar procesos ni contención. La regla de riesgo\n# alto de CypherX (matar proceso sospechoso, contención solo con\n# persistencia, reportar evidencia) queda para la fase siguiente,\n# cuando Adamska valide esta.\n#\n# Ritmo ligero para el Core2Quad: chequeo --ligero del sensor cada\n# 5 min (procesos, puertos, torrc, persistencia y crontab; sin\n# barrer los archivos del home, eso tarda hasta 60 s y sigue siendo\n# manual desde el módulo de XentinelX).\n#\n# Dictamen CypherX según nivel máximo detectado por XentinelX:\n#   INFO  Tor Browser abierto normal: silencio, sin tarjeta.\n#   BAJO  solo log, sin alarma.\n#   MEDIO tarjeta CPX que propone y espera confirmación.\n#   ALTO  tarjeta CPX de alerta (tipo "seguridad": la tarjeta suena\n#         alerta_cpx si el toggle de sonido está activo).\n# Mismo evento no repite cada ciclo: solo avisa al cambiar la huella\n# de eventos o al escalar de nivel, con cooldown de 5 min por nivel.\n#\n# Simulación segura (sin tocar nada real):\n#   SCS_ONION_SIMULAR=medio python3 main.py   (o =alto / =bajo)\n#   python3 core/sensor_onion_tarjeta.py --simular alto\n#   python3 core/sensor_onion_tarjeta.py --revisar   (chequeo ligero)\n\nimport hashlib\nimport os\nimport subprocess\nimport sys\nimport time\nfrom datetime import datetime\nfrom pathlib import Path\n\nNIVELES = {"INFO": 0, "BAJO": 1, "MEDIO": 2, "ALTO": 3}\nCOOLDOWN_SEG = 5 * 60\n\n_SIMULADOS = {\n    "bajo": [("BAJO", "BAJO direccion .onion v3 en nota de prueba")],\n    "medio": [("MEDIO", "MEDIO proceso desconocido hablando a Tor: "\n                        "simulacion segura, sin proceso real")],\n    "alto": [("ALTO", "ALTO direccion .onion v3 en autostart: "\n                      "simulacion segura, sin archivo real")],\n}\n\n\ndef parsear_salida(texto):\n    """[(nivel, linea)] desde la salida del sensor. Solo [!!]."""\n    eventos = []\n    for linea in (texto or "").splitlines():\n        if "[!!]" not in linea:\n            continue\n        resto = linea.split("[!!]", 1)[1].strip()\n        palabra = resto.split(" ", 1)[0].upper() if resto else ""\n        if palabra in NIVELES:\n            eventos.append((palabra, resto))\n    return eventos\n\n\ndef nivel_maximo(eventos):\n    nivel = "INFO"\n    for n, _ in eventos:\n        if NIVELES[n] > NIVELES[nivel]:\n            nivel = n\n    return nivel\n\n\ndef huella(eventos):\n    """Huella de los eventos BAJO+; INFO (Tor abierto) no cuenta."""\n    graves = sorted(linea for n, linea in eventos if NIVELES[n] >= 1)\n    return hashlib.sha1("\\n".join(graves).encode()).hexdigest()\n\n\ndef _evidencia(eventos, nivel):\n    for n, linea in eventos:\n        if n == nivel:\n            texto = linea[len(nivel):].strip()\n            return texto[:90] + ("..." if len(texto) > 90 else "")\n    return "sin detalle"\n\n\ndef mensaje_tarjeta(eventos, nivel):\n    ev = _evidencia(eventos, nivel)\n    if nivel == "ALTO":\n        return ("XentinelX detectó señal .onion. Riesgo ALTO: " + ev +\n                ". Alerta sin acción automática en esta fase; "\n                "revisa y decide tú.")\n    return ("XentinelX detectó señal .onion. Riesgo MEDIO: " + ev +\n            ". Propongo revisar; espero tu confirmación, "\n            "sin acción automática.")\n\n\nclass VigilanteOnion:\n    """Estado entre ciclos: huella, nivel y cooldown por nivel."""\n\n    def __init__(self, raiz=None, reloj=time.time):\n        self.raiz = Path(raiz) if raiz else Path(__file__).resolve().parents[1]\n        self._reloj = reloj\n        self._huella = None\n        self._nivel = "INFO"\n        self._ultima_tarjeta = {}  # nivel -> timestamp\n        self._simulado = False\n\n    def evaluar(self, eventos):\n        """Decide: accion nada|log|tarjeta, nivel, mensaje, tipo."""\n        nivel = nivel_maximo(eventos)\n        h = huella(eventos)\n        cambio = h != self._huella\n        escalada = NIVELES[nivel] > NIVELES[self._nivel]\n        resuelto = (self._huella is not None and cambio\n                    and NIVELES[nivel] == 0 and NIVELES[self._nivel] >= 1)\n        self._huella = h\n        self._nivel = nivel\n        decision = {"accion": "nada", "nivel": nivel,\n                    "mensaje": None, "tipo": None, "eventos": eventos}\n        if NIVELES[nivel] == 0:\n            if resuelto:\n                decision["accion"] = "log"\n            return decision\n        if nivel == "BAJO":\n            if cambio:\n                decision["accion"] = "log"\n            return decision\n        # MEDIO / ALTO: tarjeta solo si cambió o escaló, con cooldown.\n        if not (cambio or escalada):\n            return decision\n        ahora = self._reloj()\n        if ahora - self._ultima_tarjeta.get(nivel, 0) < COOLDOWN_SEG:\n            decision["accion"] = "log"\n            return decision\n        self._ultima_tarjeta[nivel] = ahora\n        decision["accion"] = "tarjeta"\n        decision["mensaje"] = mensaje_tarjeta(eventos, nivel)\n        # ALTO usa tipo "seguridad": notificacion_ia suena alerta_cpx\n        # con ese tipo si el toggle de sonido está activo.\n        decision["tipo"] = "seguridad" if nivel == "ALTO" else "onion_medio"\n        return decision\n\n    def registrar_log(self, decision):\n        try:\n            carpeta = self.raiz / "logs"\n            carpeta.mkdir(exist_ok=True)\n            ruta = carpeta / ("asistente_%s.log"\n                              % datetime.now().strftime("%Y-%m-%d"))\n            lineas = ["%s [onion/%s] accion=%s" % (\n                datetime.now().strftime("%H:%M:%S"),\n                decision["nivel"], decision["accion"])]\n            lineas += ["  " + linea for _, linea in decision["eventos"]]\n            with ruta.open("a", encoding="utf-8") as f:\n                f.write("\\n".join(lineas) + "\\n")\n        except Exception:\n            pass\n\n    def _eventos(self):\n        simular = os.environ.get("SCS_ONION_SIMULAR", "").strip().lower()\n        if simular in _SIMULADOS and not self._simulado:\n            self._simulado = True\n            return list(_SIMULADOS[simular])\n        sensor = (self.raiz / "TrinityOX" / "xnx"\n                  / "scs_sensor_onion_xentinelx.py")\n        try:\n            salida = subprocess.run(\n                [sys.executable, str(sensor), "--ligero"],\n                capture_output=True, text=True, timeout=30).stdout\n        except Exception:\n            return []\n        return parsear_salida(salida)\n\n    def revisar(self):\n        """Un ciclo completo. Llamar desde hilo, nunca desde la UI."""\n        decision = self.evaluar(self._eventos())\n        if decision["accion"] in ("log", "tarjeta"):\n            self.registrar_log(decision)\n        return decision\n\n\nif __name__ == "__main__":\n    args = sys.argv[1:]\n    vigilante = VigilanteOnion()\n    if len(args) == 2 and args[0] == "--simular" and args[1] in _SIMULADOS:\n        d = vigilante.evaluar(list(_SIMULADOS[args[1]]))\n        print("nivel=%s accion=%s tipo=%s" % (d["nivel"], d["accion"], d["tipo"]))\n        print(d["mensaje"] or "(sin tarjeta)")\n        print("FIN: OK")\n    elif args == ["--revisar"]:\n        d = vigilante.revisar()\n        print("nivel=%s accion=%s" % (d["nivel"], d["accion"]))\n        for _, linea in d["eventos"]:\n            print("[!!]", linea)\n        print("FIN: OK")\n    else:\n        print("Uso: sensor_onion_tarjeta.py --simular bajo|medio|alto | --revisar")\n        raise SystemExit(2)\n'


def _sensor(texto):
    if "'--ligero' in sys.argv" in texto:
        return texto, []
    cambios = [
        (
            "    tras_cerrar = '--tras-cerrar' in sys.argv\n",
            "    tras_cerrar = '--tras-cerrar' in sys.argv\n"
            "    ligero = '--ligero' in sys.argv\n",
        ),
        (
            "    print('Modo: ' + ('tras cerrar Tor Browser' if tras_cerrar else 'estado actual'), flush=True)\n",
            "    print('Modo: ' + ('tras cerrar Tor Browser' if tras_cerrar else 'ligero (sin barrer archivos)' if ligero else 'estado actual'), flush=True)\n",
        ),
        (
            "    for raiz in (home, '/etc/tor', '/var/lib/tor'):\n",
            "    for raiz in (() if ligero else (home, '/etc/tor', '/var/lib/tor')):\n",
        ),
        (
            "    for dp, dn, fn in os.walk(home, followlinks=False):\n",
            "    for dp, dn, fn in (os.walk(home, followlinks=False) if not ligero else []):\n",
        ),
    ]
    for viejo, nuevo in cambios:
        if texto.count(viejo) != 1:
            return None, [
                "TrinityOX/xnx/scs_sensor_onion_xentinelx.py: ancla no "
                "encontrada o repetida: " + viejo.strip()[:70]
            ]
        texto = texto.replace(viejo, nuevo, 1)
    return texto, ["sensor: modo --ligero agregado (allowlist intacta)"]


def _dashboard(texto):
    if MARCA in texto:
        return texto, []
    import_viejo = (
        "# CPX Fase 1a: solo aviso, nunca actúa.\n"
        "try:\n"
        "    from brain.seguridad import revisar_seguridad_basica\n"
        "except Exception:\n"
        "    revisar_seguridad_basica = None\n"
    )
    import_nuevo = import_viejo + (
        "\n# " + MARCA + ": XentinelX detecta, CypherX firma la tarjeta.\n"
        "try:\n"
        "    from core.sensor_onion_tarjeta import VigilanteOnion\n"
        "except Exception:\n"
        "    VigilanteOnion = None\n"
    )
    arranque_viejo = (
        "        # CPX Fase 1a: primer chequeo a los 10 s, luego cada 5 min.\n"
        "        # Solo aviso, nunca actúa. Si hay conflicto, se ve ahora.\n"
        "        try:\n"
        "            self.after(10000, self._revisar_seguridad)\n"
        "        except Exception:\n"
        "            pass\n"
    )
    arranque_nuevo = arranque_viejo + (
        "\n        # " + MARCA + ". Chequeo ligero en hilo cada 5 min,\n"
        "        # primero a los 15 s. Solo aviso, sin acción automática.\n"
        "        self._vigilante_onion = None\n"
        "        self._onion_en_curso = False\n"
        "        self._onion_resultado = None\n"
        "        if VigilanteOnion is not None:\n"
        "            try:\n"
        "                self._vigilante_onion = VigilanteOnion()\n"
        "                self.after(15000, self._revisar_onion)\n"
        "            except Exception:\n"
        "                self._vigilante_onion = None\n"
    )
    metodos = (
        "    def _revisar_onion(self):\n"
        "        \"\"\"Sensor .onion ligero en hilo; tarjeta CPX si dictamina.\"\"\"\n"
        "        if not self.winfo_exists():\n"
        "            return\n"
        "        try:\n"
        "            self.after(5 * 60 * 1000, self._revisar_onion)\n"
        "        except Exception:\n"
        "            pass\n"
        "        if getattr(self, \"_vigilante_onion\", None) is None:\n"
        "            return\n"
        "        if getattr(self, \"_onion_en_curso\", False):\n"
        "            return\n"
        "        self._onion_en_curso = True\n"
        "        self._onion_resultado = None\n"
        "        threading.Thread(target=self._hilo_onion, daemon=True).start()\n"
        "        self.after(500, self._poll_onion)\n"
        "\n"
        "    def _hilo_onion(self):\n"
        "        try:\n"
        "            self._onion_resultado = self._vigilante_onion.revisar()\n"
        "        except Exception:\n"
        "            self._onion_resultado = {\"accion\": \"nada\"}\n"
        "\n"
        "    def _poll_onion(self):\n"
        "        if not self.winfo_exists():\n"
        "            return\n"
        "        decision = getattr(self, \"_onion_resultado\", None)\n"
        "        if decision is None:\n"
        "            self.after(500, self._poll_onion)\n"
        "            return\n"
        "        self._onion_en_curso = False\n"
        "        self._onion_resultado = None\n"
        "        if decision.get(\"accion\") == \"tarjeta\" and getattr(self, \"asistente\", None) is not None:\n"
        "            # Cooldown y cambio de estado ya los decide el vigilante;\n"
        "            # sin_cooldown para que una escalada no quede tapada.\n"
        "            self.asistente.avisar(decision[\"tipo\"], decision[\"mensaje\"],\n"
        "                                  ia=\"cpx\", sin_cooldown=True)\n"
        "\n"
    )
    ancla_metodos = "    def probar_asistente_pnx(self):\n"
    for viejo in (import_viejo, arranque_viejo, ancla_metodos):
        if texto.count(viejo) != 1:
            return None, [
                "ui/dashboard_frame.py: ancla no encontrada o repetida: "
                + viejo.strip().splitlines()[0][:70]
            ]
    texto = texto.replace(import_viejo, import_nuevo, 1)
    texto = texto.replace(arranque_viejo, arranque_nuevo, 1)
    texto = texto.replace(ancla_metodos, metodos + ancla_metodos, 1)
    return texto, ["dashboard: chequeo .onion cada 5 min + tarjeta CPX"]


def main():
    if not (RAIZ / "main.py").is_file():
        print("ERROR: corre esto desde la raíz de SCS (donde está main.py).")
        return 1
    faltan = [str(p.relative_to(RAIZ)) for p in ARCHIVOS.values()
              if not p.is_file()]
    if faltan:
        print("ERROR: faltan archivos, no toqué nada:", ", ".join(faltan))
        return 1
    if MODULO.is_file() and MODULO.read_text(encoding="utf-8") != CONTENIDO_MODULO:
        print("ERROR: core/sensor_onion_tarjeta.py ya existe con otro "
              "contenido; no toqué nada. Revísalo o muévelo y reintenta.")
        return 1

    nuevos, notas, errores = {}, [], []
    for clave, funcion in (("sensor", _sensor), ("dashboard", _dashboard)):
        texto = ARCHIVOS[clave].read_text(encoding="utf-8")
        nuevo, resultado = funcion(texto)
        if nuevo is None:
            errores += resultado
        else:
            nuevos[clave] = nuevo
            notas += resultado
    if errores:
        print("ERROR: no toqué nada.")
        for e in errores:
            print(" -", e)
        return 1

    cambios = [c for c in nuevos
               if nuevos[c] != ARCHIVOS[c].read_text(encoding="utf-8")]
    crear_modulo = not MODULO.is_file()
    if not cambios and not crear_modulo:
        print("Sin cambios: ya estaba aplicado.")
        return 0

    respaldo = Path("/tmp/scs_sensor_onion_tarjeta_respaldo")
    respaldo.mkdir(parents=True, exist_ok=True)
    for clave in cambios:
        destino = respaldo / str(ARCHIVOS[clave].relative_to(RAIZ)).replace("/", "__")
        shutil.copy2(ARCHIVOS[clave], destino)
    for clave in cambios:
        ARCHIVOS[clave].write_text(nuevos[clave], encoding="utf-8")
    if crear_modulo:
        MODULO.write_text(CONTENIDO_MODULO, encoding="utf-8")
        notas.append("creado core/sensor_onion_tarjeta.py")
    print("Aplicado. Respaldo en", respaldo)
    for n in notas:
        print(" -", n)
    print("FIN: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
