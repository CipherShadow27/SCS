"""
============================================================
 BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
 Module:  CypherX Engine
 Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
 @Author:     CypherWolf
 @Module:     scs_glyphs.py
 @Description: Forja de glifos para la ventana validadora:
               iconos sociales, iconos de campo y glifos Cerberus.
               Unico forjador: glyphs_scs, iconos_inputs e
               iconos_sociales quedaron absorbidos aqui.
============================================================
"""

import tkinter as tk

import customtkinter as ctk
from PIL import Image, ImageDraw

class IconsLogin(tk.Canvas):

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

def forjar_glifo(tipo: str, color: str = "#e61938", size: int = 18) -> ctk.CTkImage:
    s = size * 2
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    w = 3

    if tipo == "operador":
        draw.ellipse([s*0.32, s*0.15, s*0.68, s*0.51], outline=color, width=w)
        draw.arc([s*0.18, s*0.55, s*0.82, s*1.1], start=180, end=360, fill=color, width=w)

    elif tipo == "candado":
        draw.rectangle([s*0.22, s*0.45, s*0.78, s*0.88], outline=color, width=w)
        draw.arc([s*0.30, s*0.15, s*0.70, s*0.65], start=180, end=360, fill=color, width=w)

    elif tipo == "totp_reloj":
        draw.ellipse([s*0.15, s*0.15, s*0.85, s*0.85], outline=color, width=w)
        draw.line([s*0.5, s*0.28, s*0.5, s*0.52, s*0.68, s*0.62], fill=color, width=w)

    elif tipo == "qr_matriz":
        draw.rectangle([s*0.15, s*0.15, s*0.45, s*0.45], outline=color, width=w)
        draw.rectangle([s*0.55, s*0.15, s*0.85, s*0.45], outline=color, width=w)
        draw.rectangle([s*0.15, s*0.55, s*0.45, s*0.85], outline=color, width=w)
        draw.rectangle([s*0.6, s*0.6, s*0.82, s*0.82], fill=color)

    elif tipo == "ojo_abierto":
        draw.arc([s*0.1, s*0.25, s*0.9, s*0.75], start=0, end=180, fill=color, width=w)
        draw.arc([s*0.1, s*0.25, s*0.9, s*0.75], start=180, end=360, fill=color, width=w)
        draw.ellipse([s*0.38, s*0.38, s*0.62, s*0.62], fill=color)

    elif tipo == "ojo_cerrado":
        draw.arc([s*0.1, s*0.25, s*0.9, s*0.75], start=0, end=180, fill=color, width=w)
        draw.line([s*0.2, s*0.8, s*0.8, s*0.2], fill=color, width=w)

    elif tipo == "cerberus_escudo":
        puntos = [(s*0.5, s*0.1), (s*0.85, s*0.25), (s*0.85, s*0.55), (s*0.5, s*0.9), (s*0.15, s*0.55), (s*0.15, s*0.25)]
        draw.polygon(puntos, outline=color, width=w)

    elif tipo == "xentinel_alerta":
        puntos = [(s*0.5, s*0.12), (s*0.9, s*0.85), (s*0.1, s*0.85)]
        draw.polygon(puntos, outline=color, width=w)
        draw.line([s*0.5, s*0.38, s*0.5, s*0.62], fill=color, width=w)
        draw.ellipse([s*0.47, s*0.70, s*0.53, s*0.76], fill=color)

    img = img.resize((size, size), Image.Resampling.LANCZOS)
    return ctk.CTkImage(light_image=img, dark_image=img, size=(size, size))

import customtkinter as ctk

class PowerButtonVector(ctk.CTkCanvas):
    def __init__(self, master, size=40, color="#FF003C", hover_color="#00F0FF", command=None):
        super().__init__(master, width=size, height=size, bg="#1a1a1a", highlightthickness=0)
        self.color = color
        self.hover_color = hover_color
        self.command = command
        
        pad = size * 0.22
        mid = size / 2
        
        # Arco abierto en la parte superior
        self.arc = self.create_arc(
            pad, pad, size - pad, size - pad,
            start=125, extent=290, style="arc", outline=color, width=3
        )
        # Línea vertical superior
        self.line = self.create_line(
            mid, pad - 2, mid, mid, fill=color, width=3, capstyle="round"
        )
        
        self.bind("<Enter>", lambda e: self._set_color(self.hover_color))
        self.bind("<Leave>", lambda e: self._set_color(self.color))
        self.bind("<Button-1>", lambda e: self.command() if self.command else None)

    def _set_color(self, c):
        self.itemconfig(self.arc, outline=c)
        self.itemconfig(self.line, fill=c)


if __name__ == "__main__":
    app = ctk.CTk()
    btn = PowerButtonVector(app, size=50, command=app.destroy)
    btn.pack(pady=20)
    app.mainloop()
