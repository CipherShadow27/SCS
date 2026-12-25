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

class IconoCampo(tk.Canvas):

  def __init__(self, master, tipo, color_inicial, size=24, **kwargs):
    super().__init__(
        master,
        width=size,
        height=size,
        bg="#07070A",
        highlightthickness=0,
        **kwargs,
    )
    self.tipo = tipo.upper()
    self.color = color_inicial
    self.dibujar()

  def cambiar_color(self, nuevo_color):
    self.color = nuevo_color
    self.dibujar()

  def dibujar(self):
    self.delete("all")
    c = self.color

    if self.tipo == "USER":
      # Cabeza y hombros minimalistas
      self.create_oval(9, 5, 15, 11, outline=c, width=1.5)
      self.create_arc(
          5, 13, 19, 23, start=0, extent=180, style="arc", outline=c, width=1.5
      )

    elif self.tipo == "LOCK":
      # Arco superior y cuerpo del candado
      self.create_arc(
          8, 4, 16, 12, start=0, extent=180, style="arc", outline=c, width=1.5
      )
      self.create_rectangle(6, 10, 18, 19, outline=c, width=1.5)
      self.create_oval(11, 13, 13, 16, fill=c, outline="")
