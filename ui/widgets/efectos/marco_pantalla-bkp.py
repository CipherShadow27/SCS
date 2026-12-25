"""
============================================================
 BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
 Module:  CypherX Engine
 Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
 @Author:     CypherWolf
 @Module:     .py
 @Description: 
 ============================================================
"""

import tkinter as tk
from core.sistema.config_turnos import TURNOS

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
