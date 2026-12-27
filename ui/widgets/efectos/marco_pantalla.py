"""
============================================================
 BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
 Module:  TrinityOX Engine
 Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
 @Author:     CypherWolf
 @Module:     marco_pantalla.py
 @Description: Marco tactico unico: doble contorno, titulo
               BSL_MONITOR con pantalla y guardia, reloj,
               LEDs SYS/SEC/NET/PWR con estados.
============================================================
"""

import tkinter as tk
from datetime import datetime

from core.sistema.scs_guardia import TURNOS, guardia_actual

# Estados LED: reposo, carga, tarjeta, chat, script, alerta
_RITMO = {"reposo": 900, "carga": 220, "tarjeta": 450,
          "chat": 350, "script": 180, "alerta": 140,
          "error_clave": 120, "bloqueo": 600, "cuarentena": 1000,
          "silencio_xnx": 700, "exito": 300, "vpn": 500, "tor": 500}
_COLOR_ESTADO = {"alerta": "#E61938", "error_clave": "#E61938",
                 "bloqueo": "#E61938", "cuarentena": "#FFB020",
                 "silencio_xnx": "#C86BFF", "exito": "#4DFF88",
                 "vpn": "#FFB020", "tor": "#E61938"}


class MarcoPantallaTactica(tk.Canvas):
    """Marco de pantalla con guardia, reloj y LEDs de estado."""

    def __init__(self, master, turno=None, pantalla="CERBERUS", **kwargs):
        super().__init__(master, bg="#070709", highlightthickness=0, bd=0, **kwargs)
        self.turno = turno or guardia_actual()["turno"]
        self.paleta = TURNOS[self.turno]
        self.pantalla = pantalla
        self.estado_led = "reposo"
        self._led_idx = 0
        self._activo = True
        self.bind("<Configure>", self.redibujar_marco)
        self._tick()

    def cambiar_turno(self, nuevo_turno):
        self.turno = nuevo_turno
        self.paleta = TURNOS[nuevo_turno]
        self.redibujar_marco()

    def cambiar_pantalla(self, nombre):
        self.pantalla = nombre
        self.redibujar_marco()

    def set_estado(self, estado):
        """reposo|carga|tarjeta|chat|script|alerta|error_clave|bloqueo|cuarentena|silencio_xnx|exito|vpn|tor"""
        if estado in _RITMO:
            self.estado_led = estado

    def detener(self):
        self._activo = False

    def _tick(self):
        if not self._activo or not self.winfo_exists():
            return
        self.redibujar_marco()
        self._led_idx = (self._led_idx + 1) % 4
        self.after(_RITMO[self.estado_led], self._tick)

    def redibujar_marco(self, event=None):
        self.delete("marco")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 100 or h < 100:
            return
        c = self.paleta["color"]
        m, largo, corte = 16, 48, 14

        # Doble contorno
        self.create_rectangle(m, m, w - m, h - m, outline="#1A1A24", width=1, tags="marco")
        self.create_rectangle(m + 6, m + 6, w - m - 6, h - m - 6,
                              outline=self.paleta["scan"], width=1, tags="marco")

        # Esquinas tacticas
        for x0, y0, sx, sy in ((m, m, 1, 1), (w - m, m, -1, 1),
                               (m, h - m, 1, -1), (w - m, h - m, -1, -1)):
            self.create_line(x0, y0 + sy * largo, x0, y0 + sy * corte,
                             x0 + sx * corte, y0, x0 + sx * largo, y0,
                             fill=c, width=2, tags="marco")

        # Muescas centrales
        cy = h // 2
        for offset in (-24, 0, 24):
            self.create_line(m, cy + offset, m + 8, cy + offset, fill=c, width=1, tags="marco")
            self.create_line(w - m - 8, cy + offset, w - m, cy + offset,
                             fill=c, width=1, tags="marco")

        # Titulo superior: pantalla + turno + guardia; reloj a la derecha
        titulo = (f"BSL_MONITOR // {self.pantalla} · "
                  f"{self.turno.capitalize()} - {self.paleta['agente']}")
        self.create_text(m + largo + 12, m, text=titulo, fill=c,
                         font=("Consolas", 10, "bold"), anchor="w", tags="marco")
        self.create_text(w - m - largo - 12, m,
                         text=datetime.now().strftime("%H:%M:%S"), fill="#94A3B8",
                         font=("Consolas", 10, "bold"), anchor="e", tags="marco")

        # Pie
        self.create_text(w // 2, h - m - 12,
                         text="v0.1.0 Beta Genesis - BigShadow Labs © 2026-2027",
                         fill="#6B7280", font=("Consolas", 9, "bold"),
                         anchor="center", tags="marco")

        # Scanline suave recorriendo la pantalla
        paso = (self._led_idx * 137) % max(h - 40, 1)
        self.create_line(m + 4, m + 20 + paso, w - m - 4, m + 20 + paso,
                         fill=self.paleta["scan"], width=2, tags="marco")

        # LEDs SYS/SEC/NET/PWR: uno encendido recorriendo esquinas
        esquinas = [(m + 14, m + 14, "SYS", "w"), (w - m - 14, m + 14, "SEC", "e"),
                    (m + 14, h - m - 14, "NET", "w"), (w - m - 14, h - m - 14, "PWR", "e")]
        for i, (x, y, texto, anchor) in enumerate(esquinas):
            encendido = i == self._led_idx
            color_led = _COLOR_ESTADO.get(self.estado_led, c) if encendido else "#1D1D1D"
            dx = 8 if anchor == "w" else -8
            self.create_oval(x - 3, y - 3, x + 3, y + 3, fill=color_led,
                             outline="", tags="marco")
            self.create_text(x + dx, y, text=texto, fill="#505050",
                             font=("JetBrains Mono", 8, "bold"), anchor=anchor, tags="marco")


class MarcoPantallaHUD:
    """4 esquineros con LED rotativo sobre el marco tactico."""

    def __init__(self, contenedor, color_turno="#E61938", bg_color="#070709"):
        self.contenedor = contenedor
        self.color_turno = color_turno
        self.bg_color = bg_color
        self.estado_led = "reposo"
        self._leds = []
        self._led_idx = 0
        self._activo = True
        configs = [("SYS", {"relx": 0, "rely": 0, "x": 30, "y": 28, "anchor": "nw"}, "nw"),
                   ("SEC", {"relx": 1, "rely": 0, "x": -30, "y": 28, "anchor": "ne"}, "ne"),
                   ("NET", {"relx": 0, "rely": 1, "x": 30, "y": -32, "anchor": "sw"}, "sw"),
                   ("PWR", {"relx": 1, "rely": 1, "x": -30, "y": -32, "anchor": "se"}, "se")]
        for texto, pos, esquina in configs:
            canvas = tk.Canvas(contenedor, width=76, height=34,
                               bg=bg_color, highlightthickness=0)
            canvas.place(**pos)
            if esquina == "nw":
                canvas.create_line(2, 24, 2, 2, 28, 2, fill=color_turno, width=2)
                led = canvas.create_oval(12, 10, 18, 16, fill="#1A1A1A", outline="")
                canvas.create_text(25, 13, text=texto, fill="#505050",
                                   font=("JetBrains Mono", 8, "bold"), anchor="w")
            elif esquina == "ne":
                canvas.create_line(48, 2, 74, 2, 74, 24, fill=color_turno, width=2)
                led = canvas.create_oval(58, 10, 64, 16, fill="#1A1A1A", outline="")
                canvas.create_text(51, 13, text=texto, fill="#505050",
                                   font=("JetBrains Mono", 8, "bold"), anchor="e")
            elif esquina == "sw":
                canvas.create_line(2, 10, 2, 32, 28, 32, fill=color_turno, width=2)
                led = canvas.create_oval(12, 18, 18, 24, fill="#1A1A1A", outline="")
                canvas.create_text(25, 21, text=texto, fill="#505050",
                                   font=("JetBrains Mono", 8, "bold"), anchor="w")
            else:
                canvas.create_line(48, 32, 74, 32, 74, 10, fill=color_turno, width=2)
                led = canvas.create_oval(58, 18, 64, 24, fill="#1A1A1A", outline="")
                canvas.create_text(51, 21, text=texto, fill="#505050",
                                   font=("JetBrains Mono", 8, "bold"), anchor="e")
            self._leds.append((canvas, led))
        self._parpadear()

    def set_estado(self, estado):
        if estado in _RITMO:
            self.estado_led = estado

    def actualizar_color(self, nuevo_color):
        self.color_turno = nuevo_color

    def detener(self):
        self._activo = False

    def _parpadear(self):
        if not self._activo or not self.contenedor.winfo_exists():
            return
        for i, (canvas, item) in enumerate(self._leds):
            if canvas.winfo_exists():
                color = _COLOR_ESTADO.get(self.estado_led, self.color_turno) \
                    if i == self._led_idx else "#1D1D1D"
                canvas.itemconfig(item, fill=color)
        self._led_idx = (self._led_idx + 1) % len(self._leds)
        self.contenedor.after(_RITMO[self.estado_led], self._parpadear)
