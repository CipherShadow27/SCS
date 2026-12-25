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
import customtkinter as ctk

class BotonIconoSocial(tk.Canvas):

  def __init__(
      self,
      master,
      tipo,
      url,
      callback_click,
      get_color_turno,
      size=26,
      **kwargs,
  ):
    super().__init__(
        master,
        width=size,
        height=size,
        bg="#070709",
        highlightthickness=0,
        cursor="hand2",
        **kwargs,
    )
    self.tipo = tipo.upper()
    self.url = url
    self.callback_click = callback_click
    self.get_color_turno = get_color_turno
    self.color_base = "#6B7280"
    self.color_actual = self.color_base

    self.dibujar()

    self.bind("<Enter>", self.on_enter)
    self.bind("<Leave>", self.on_leave)
    self.bind(
        "<Button-1>", lambda e: self.callback_click(self.tipo, self.url)
    )

  def on_enter(self, event=None):
    self.color_actual = "#FFFFFF"
    self.dibujar()
    self.after(60, self._glitch_icono)

  def _glitch_icono(self):
    self.color_actual = self.get_color_turno()
    self.dibujar()

  def on_leave(self, event=None):
    self.color_actual = self.color_base
    self.dibujar()

  def dibujar(self):
    self.delete("all")
    c = self.color_actual

    if self.tipo == "GITHUB":
      # Silueta minimalista estilo Octocat / Repositorio
      self.create_oval(4, 4, 22, 22, outline=c, width=1.6)
      # Orejas y cabeza
      self.create_polygon(
          8, 10, 8, 6, 11, 8, 15, 8, 18, 6, 18, 10, fill=c, outline=""
      )
      self.create_oval(8, 8, 18, 16, fill=c, outline="")
      # Cuerpo inferior
      self.create_arc(
          9, 14, 17, 23, start=0, extent=180, fill=c, outline=""
      )

    elif self.tipo == "WEB":
      # Globo terráqueo con meridianos
      self.create_oval(4, 4, 22, 22, outline=c, width=1.6)
      self.create_oval(9, 4, 17, 22, outline=c, width=1.2)
      self.create_line(4, 13, 22, 13, fill=c, width=1.2)
      self.create_line(6, 8, 20, 8, fill=c, width=1)
      self.create_line(6, 18, 20, 18, fill=c, width=1)

    elif self.tipo == "PATREON":
      # Emblema clásico de Patreon (barra vertical + círculo)
      self.create_rectangle(6, 5, 9, 21, fill=c, outline="")
      self.create_oval(11, 5, 21, 15, fill=c, outline="")
