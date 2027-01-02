"""Mensajes de la IA en guardia y tips: pie de página y terminal de Génesis."""
import json
import time
from pathlib import Path

import customtkinter as ctk
from PIL import Image

RAIZ = Path(__file__).resolve().parents[3]
NOMBRES = {"pnx": "PrimeNodeX", "xnx": "XentinelX", "cpx": "CypherX"}
# tonos tenues: verde, morado, rojo y azul para los tips
TONOS = {"PNX": "#5fae7f", "XNX": "#9b82bf", "CPX": "#bd7478", "TIP": "#6d98c2"}
CADA_MS = 45_000
SILENCIO_TRAS_ALERTA = 60  # segundos: las alertas de Cerberox tienen prioridad


def _json(nombre):
    try:
        return json.loads((RAIZ / "data" / nombre).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


FRASES = _json("phrases.json")
TIPS = _json("network_tips.json").get("tips", [])


def icono_pnx(lado=28, archivo=None):
    try:
        img = Image.open(archivo or RAIZ / "assets/images/trinityox/pnx/main_pnx.png")
        return ctk.CTkImage(light_image=img, dark_image=img, size=(lado, lado))
    except OSError:
        return None


class AvisosGenesis:
    """Mixin del dashboard: escribe cada cierto tiempo en la terminal de Cerberox."""

    _ultima_alerta = 0.0
    _aviso_n = 0

    def _iniciar_avisos(self):
        terminal = getattr(getattr(self, "cerberus", None), "terminal", None)
        if terminal is None:
            return
        for etiqueta, color in TONOS.items():
            terminal.textbox.tag_config(etiqueta, foreground=color)
        original = terminal.recibir_evento_cerberus

        def con_prioridad(mode, mensaje, critico=False):
            if critico:
                self._ultima_alerta = time.monotonic()
            original(mode, mensaje, critico=critico)

        terminal.recibir_evento_cerberus = con_prioridad
        self.after(8000, self._publicar_aviso)

    def _publicar_aviso(self):
        if not self.winfo_exists():
            return
        libre = time.monotonic() - self._ultima_alerta > SILENCIO_TRAS_ALERTA
        if libre and getattr(self, "_pantalla_actual", "genesis") == "genesis":
            key = self.TURNOS[self._ia_turno]["key"]
            lista = FRASES.get(NOMBRES.get(key, ""), [])
            n = self._aviso_n
            if n % 2 == 0 and lista:
                self.cerberus.terminal.insertar_inmediato(key.upper(), lista[(n // 2) % len(lista)])
            elif TIPS:
                self.cerberus.terminal.insertar_inmediato("TIP", TIPS[(n // 2) % len(TIPS)])
            self._aviso_n += 1
        self.after(CADA_MS, self._publicar_aviso)
