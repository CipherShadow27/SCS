"""
============================================================
 BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
 Module:  CypherX Engine
 Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
 @Author:     CypherWolf
 @Module:     marco_pantalla.py
 @Description: Marco táctico y HUD de pantalla; pinta el
               perímetro con el color de la IA en guardia.
============================================================
"""
import math
import random
import tkinter as tk
import customtkinter as ctk
from datetime import datetime
from pathlib import Path
from core.sistema.config_turnos import TURNOS

class MarcoPantallaHUD:
    """Dibuja y anima los 4 esquineros HUD (SYS, SEC, NET, PWR) sobre cualquier contenedor."""

    def __init__(self, contenedor, color_turno: str = "#ff3b30", bg_color: str = "#0a0a0a"):
        self.contenedor = contenedor
        self.color_turno = color_turno
        self.bg_color = bg_color
        self._leds = []
        self._led_idx = 0
        self._activo = True
        self._leds = []
        self._led_indice = 0
        
        self._construir_esquinas()
        self._parpadear_leds()

    def _construir_esquinas(self):
        configs = [
            ("SYS", {"relx": 0.0, "rely": 0.0, "x": 30, "y": 28, "anchor": "nw"}, "nw"),
            ("SEC", {"relx": 1.0, "rely": 0.0, "x": -30, "y": 28, "anchor": "ne"}, "ne"),
            ("NET", {"relx": 0.0, "rely": 1.0, "x": 30, "y": -32, "anchor": "sw"}, "sw"),
            ("PWR", {"relx": 1.0, "rely": 1.0, "x": -30, "y": -32, "anchor": "se"}, "se"),
        ]

        for texto, pos, dir_esquina in configs:
            canvas = tk.Canvas(
                self.contenedor, width=76, height=34, bg=self.bg_color, highlightthickness=0
            )
            canvas.place(**pos)
            if dir_esquina == "nw":
                canvas.create_line(2, 24, 2, 2, 28, 2, fill=self.color_turno, width=2)
                led = canvas.create_oval(12, 10, 18, 16, fill="#1a1a1a", outline="")
                canvas.create_text(25, 13, text=texto, fill="#505050", font=("JetBrains Mono", 8, "bold"), anchor="w")
            elif dir_esquina == "ne":
                canvas.create_line(48, 2, 74, 2, 74, 24, fill=self.color_turno, width=2)
                led = canvas.create_oval(58, 10, 64, 16, fill="#1a1a1a", outline="")
                canvas.create_text(51, 13, text=texto, fill="#505050", font=("JetBrains Mono", 8, "bold"), anchor="e")
            elif dir_esquina == "sw":
                canvas.create_line(2, 10, 2, 32, 28, 32, fill=self.color_turno, width=2)
                led = canvas.create_oval(12, 18, 18, 24, fill="#1a1a1a", outline="")
                canvas.create_text(25, 21, text=texto, fill="#505050", font=("JetBrains Mono", 8, "bold"), anchor="w")
            else:
                canvas.create_line(48, 32, 74, 32, 74, 10, fill=self.color_turno, width=2)
                led = canvas.create_oval(58, 18, 64, 24, fill="#1a1a1a", outline="")
                canvas.create_text(51, 21, text=texto, fill="#505050", font=("JetBrains Mono", 8, "bold"), anchor="e")

            self._leds.append((canvas, led))

    def _parpadear_leds(self):
        if not self._activo or not self.contenedor.winfo_exists():
            return

        for idx, (canvas, item) in enumerate(self._leds):
            if canvas.winfo_exists():
                color = self.color_turno if idx == self._led_idx else "#1d1d1d"
                canvas.itemconfig(item, fill=color)

        self._led_idx = (self._led_idx + 1) % len(self._leds)
        self.contenedor.after(450, self._parpadear_leds)

    def actualizar_color(self, nuevo_color: str):
        """Permite cambiar el color del HUD en vivo (ej. al cambiar de turno o estado)."""
        self.color_turno = nuevo_color

    def detener(self):
        self._activo = False

class MarcoPantallaTactica(tk.Canvas):

  def __init__(self, master, turno="NOCTURNO", **kwargs):
    super().__init__(
        master, bg="#070709", highlightthickness=0, bd=0, **kwargs
    )
    self.turno = turno
    self.paleta = TURNOS[turno]
    self.scan_y = 20

    self.bind("<Configure>", self.redibujar_marco)
    self.animar_barrido_pantalla()

  def cambiar_turno(self, nuevo_turno):
    self.turno = nuevo_turno
    self.paleta = TURNOS[nuevo_turno]
    self.redibujar_marco()

  def redibujar_marco(self, event=None):
    self.delete("marco")
    w, h = self.winfo_width(), self.winfo_height()
    if w < 100 or h < 100:
      return

    c = self.paleta["color"]
    m, largo, corte = 16, 48, 14

    self.create_rectangle(
        m, m, w - m, h - m, outline="#1A1A24", width=1, tags="marco"
    )

    # Pie de pantalla centrado en el borde inferior del marco
    self.create_text(
        w // 2,
        h - m - 12,
        text="v0.1.0 Beta Genesis - BigShadow Labs © 2026-2027",
        fill="#6B7280",
        font=("Consolas", 9, "bold"),
        anchor="center",
        tags="marco",
    )


    # 4 Esquinas tácticas
    self.create_line(
        m,
        m + largo,
        m,
        m + corte,
        m + corte,
        m,
        m + largo,
        m,
        fill=c,
        width=2,
        tags="marco",
    )
    self.create_line(
        w - m - largo,
        m,
        w - m - corte,
        m,
        w - m,
        m + corte,
        w - m,
        m + largo,
        fill=c,
        width=2,
        tags="marco",
    )
    self.create_line(
        m,
        h - m - largo,
        m,
        h - m - corte,
        m + corte,
        h - m,
        m + largo,
        h - m,
        fill=c,
        width=2,
        tags="marco",
    )
    self.create_line(
        w - m - largo,
        h - m,
        w - m - corte,
        h - m,
        w - m,
        h - m - corte,
        w - m,
        h - m - largo,
        fill=c,
        width=2,
        tags="marco",
    )

    # Muescas centrales
    cy = h // 2
    for offset in (-24, 0, 24):
      self.create_line(
          m, cy + offset, m + 8, cy + offset, fill=c, width=1, tags="marco"
      )
      self.create_line(
          w - m - 8,
          cy + offset,
          w - m,
          cy + offset,
          fill=c,
          width=1,
          tags="marco",
      )

    titulo_superior = (
        f"BSL_MONITOR // {self.turno.capitalize()} - {self.paleta['agente']}"
    )

    self.create_text(
        m + largo + 12,
        m,
        text=titulo_superior,
        fill=c,
        font=("Consolas", 10, "bold"),
        anchor="w",
        tags="marco",
    )

  def animar_barrido_pantalla(self):
    self.delete("scan")
    w, h = self.winfo_width(), self.winfo_height()
    if h > 100:
      self.create_line(
          18,
          self.scan_y,
          w - 18,
          self.scan_y,
          fill=self.paleta["scan"],
          width=2,
          tags="scan",
      )
      self.tag_lower("scan")
      self.scan_y += 3
      if self.scan_y > h - 18:
        self.scan_y = 18
    self.after(35, self.animar_barrido_pantalla)
