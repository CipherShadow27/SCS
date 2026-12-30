"""
============================================================
 BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
 Module:  CypherX Engine
 Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
 @Author:     CypherWolf
 @Module:     terminal_tnx.py
 @Description: Terinal para visualizar eventos de sistema
 ============================================================
"""

import sys
from pathlib import Path

# Añade la carpeta raíz 'cerberox' al sys.path automáticamente
ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from ui_cerberox.enters_cerberox.scs_turns import COLORES_AGENTES

import customtkinter as ctk
import time
import tkinter as tk

class TerminalEnVivo(ctk.CTkFrame):

  def __init__(
      self,
      master,
      width=310,
      height=265,
      callback_forzar_mensaje=None,
      callback_salir=None,
      **kwargs,
  ):
    self.callback_salir = callback_salir
    self.cerberus_panel = None

    super().__init__(
        master,
        width=width,
        height=height,
        fg_color="#0B0B10",
        border_color="#2E3244",
        border_width=1,
        corner_radius=10,
        **kwargs,
    )
    self.pack_propagate(False)
    self.pulso_activo = True
    self.pausado = False
    self.escribiendo = False
    self.callback_forzar = callback_forzar_mensaje

    # Barra superior estilo macOS
    barra_top = ctk.CTkFrame(
        self, height=28, fg_color="#12121A", corner_radius=0
    )
    barra_top.pack(fill="x", padx=1, pady=(1, 0))
    barra_top.pack_propagate(False)

    # Botones Mac interactivos
    canvas_mac = tk.Canvas(
        barra_top,
        width=54,
        height=28,
        bg="#12121A",
        highlightthickness=0,
        cursor="hand2",
    )
    canvas_mac.pack(side="left", padx=(8, 4))

    b_rojo = canvas_mac.create_oval(8, 9, 18, 19, fill="#FF5F56", outline="")
    b_amarillo = canvas_mac.create_oval(
        24, 9, 34, 19, fill="#FFBD2E", outline=""
    )
    b_verde = canvas_mac.create_oval(40, 9, 50, 19, fill="#27C93F", outline="")

    canvas_mac.tag_bind(b_rojo, "<Button-1>", lambda e: self.limpiar_consola())
    canvas_mac.tag_bind(b_amarillo, "<Button-1>", lambda e: self.alternar_pausa())
    canvas_mac.tag_bind(b_verde, "<Button-1>", lambda e: self.forzar_siguiente())

    ctk.CTkLabel(
        barra_top,
        text="trinityox@bsl:~",
        font=("Consolas", 10),
        text_color="#6B7280",
    ).pack(side="left", padx=6)

    # Indicador LIVE / PAUSED
    self.canvas_live = tk.Canvas(
        barra_top, width=66, height=28, bg="#12121A", highlightthickness=0
    )
    self.canvas_live.pack(side="right", padx=(0, 6))

    self.halo_estado = self.canvas_live.create_oval(
        6, 8, 18, 20, fill="#3B0D11", outline=""
    )
    self.punto_estado = self.canvas_live.create_oval(
        9, 11, 15, 17, fill="#EF4444", outline=""
    )
    self.texto_estado = self.canvas_live.create_text(
        23,
        14,
        text="LIVE",
        fill="#EF4444",
        font=("Consolas", 9, "bold"),
        anchor="w",
    )

    # Área de texto con ajuste por palabra
    self.textbox = ctk.CTkTextbox(
        self,
        fg_color="#0B0B10",
        border_width=0,
        font=("Consolas", 11),
        corner_radius=0,
        wrap="word",
    )
    self.textbox.pack(fill="both", expand=True, padx=4, pady=(2, 4))
    self.textbox.configure(state="disabled")

    # Línea divisoria delgada de 1px
    ctk.CTkFrame(self, height=1, fg_color="#1F2230").pack(fill="x", padx=2)

    # Caja de entrada rápida abajo
    self.entry_cli = ctk.CTkEntry(
        self,
        height=26,
        fg_color="#08090D",
        text_color="#E5E7EB",
        placeholder_text=" > ...",
        border_width=0,
        font=("Consolas", 10),
        corner_radius=0,
    )
    self.entry_cli.pack(fill="x", padx=2, pady=(0, 2))
    self.entry_cli.bind("<Return>", self.ejecutar_comando_rapido)

    for agente, col in COLORES_AGENTES.items():
      self.textbox.tag_config(agente, foreground=col)
    self.textbox.tag_config("sys", foreground="#9CA3AF")
    self.textbox.tag_config("hora", foreground="#4B5563")
    self.textbox.tag_config("cursor", foreground="#E5E7EB")
    self.textbox.tag_config("CerberOX", foreground="#00F0FF")
    self.textbox.tag_config("ALERTA", foreground="#FF1744")
    self.textbox.tag_config("WARN", foreground="#FFB020")

    self.animar_pulso_live()

  def enlazar_cerberus(self, panel):
    """Enlaza TerminalEnVivo con CerberusPanel para recibir solo alertas críticas."""
    self.cerberus_panel = panel
    panel.on_forward_event = self.recibir_evento_cerberus

  def recibir_evento_cerberus(self, mode: str, mensaje: str, critico: bool = False):
    """Filtra y muestra únicamente alertas importantes del sistema."""
    if not critico:
      return
    tag = "ALERTA" if mode in ("ALERTA", "CUARENTENA", "GLITCH") else "WARN"
    self.insertar_inmediato(tag, f"[CERBEROX] {mensaje}")

  def animar_pulso_live(self):
    if self.pausado:
      self.canvas_live.itemconfig(self.halo_estado, fill="#2E2208")
      self.canvas_live.itemconfig(self.punto_estado, fill="#F59E0B")
      self.canvas_live.itemconfig(
          self.texto_estado, text="PAUSE", fill="#F59E0B"
      )
    elif self.pulso_activo:
      self.canvas_live.itemconfig(self.halo_estado, fill="#5C1319")
      self.canvas_live.itemconfig(self.punto_estado, fill="#FF2A3C")
      self.canvas_live.itemconfig(
          self.texto_estado, text="LIVE", fill="#EF4444"
      )
      self.canvas_live.coords(self.punto_estado, 8, 10, 16, 18)
    else:
      self.canvas_live.itemconfig(self.halo_estado, fill="#1C0A0D")
      self.canvas_live.itemconfig(self.punto_estado, fill="#991B1B")
      self.canvas_live.coords(self.punto_estado, 9, 11, 15, 17)

    self.pulso_activo = not self.pulso_activo
    self.after(650, self.animar_pulso_live)

  def agregar_linea(self, agente, texto):
    """Inicia la escritura tipo máquina de escribir si no está pausado."""
    if self.pausado or self.escribiendo:
      return

    self.escribiendo = True
    self._agente_actual = agente
    hora = time.strftime("%H:%M")

    self.textbox.configure(state="normal")
    self.textbox.insert("end", f"[{hora}] ", "hora")
    self.textbox.insert("end", f"> {agente}: ", agente)
    self.textbox.insert("end", "█", "cursor")
    self.textbox.see("end")
    self.textbox.configure(state="disabled")

    self._escribir_caracter(texto, 0)

  def _escribir_caracter(self, texto, indice):
    if not self.escribiendo:
      return

    self.textbox.configure(state="normal")
    self.textbox.delete("end-2c", "end-1c")

    if indice < len(texto):
      self.textbox.insert(
          "end", texto[indice], getattr(self, "_agente_actual", "sys")
      )
      self.textbox.insert("end", "█", "cursor")
      self.textbox.see("end")
      self.textbox.configure(state="disabled")
      self.after(24, self._escribir_caracter, texto, indice + 1)
    else:
      self.textbox.insert("end", "\n", "sys")
      self.textbox.see("end")
      self.textbox.configure(state="disabled")
      self.escribiendo = False

  def insertar_inmediato(self, agente, texto):
    """Inserta un aviso al instante sin mezclarse con la máquina de escribir."""
    hora = time.strftime("%H:%M")

    self.textbox.configure(state="normal")
    if self.escribiendo:
      self.textbox.delete("end-2c", "end-1c")
      self.textbox.insert("end", "\n", "sys")
      self.escribiendo = False

    self.textbox.insert("end", f"[{hora}] ", "hora")
    self.textbox.insert("end", f"> {agente}: ", agente)
    self.textbox.insert("end", f"{texto}\n", agente)
    self.textbox.see("end")
    self.textbox.configure(state="disabled")

  def limpiar_consola(self):
    if self.escribiendo:
      return
    self.textbox.configure(state="normal")
    self.textbox.delete("1.0", "end")
    self.textbox.insert("end", "> Buffer purgado.\n", "hora")
    self.textbox.configure(state="disabled")

  def alternar_pausa(self):
    self.pausado = not self.pausado

  def forzar_siguiente(self):
    if self.callback_forzar and not self.escribiendo:
      self.pausado = False
      self.callback_forzar()

  def ejecutar_comando_rapido(self, event=None):
    cmd = self.entry_cli.get().strip().lower()
    self.entry_cli.delete(0, "end")
    if not cmd:
      return

    if cmd in ("clear", "/clear"):
      self.limpiar_consola()
      return

    if self.cerberus_panel is not None:
      if cmd in ("/scan", "scan"):
        self.cerberus_panel.set_system_state("ESCANEO", "#00ff88", source="CLI")
        self.insertar_inmediato("CerberOX", "Escaneo táctico iniciado.")
        return
      if cmd in ("/reset", "reset", "/rearmar"):
        self.cerberus_panel.return_to_reposo()
        self.insertar_inmediato("CerberOX", "Núcleo rearmado a REPOSO.")
        return
      if cmd in ("/alert", "alert"):
        self.cerberus_panel.set_system_state("ALERTA", "#ff1744", source="CLI")
        return

    if cmd in ("exit", "/exit", "quit"):
      self.textbox.configure(state="normal")
      self.textbox.insert("end", "> Cerrando perímetro...\n", "hora")
      self.textbox.see("end")
      self.textbox.configure(state="disabled")
      if self.callback_salir:
        self.after(300, self.callback_salir)
      else:
        self.winfo_toplevel().destroy()
      return

    self.textbox.configure(state="normal")
    self.textbox.insert("end", f"> Comando '{cmd}' no disponible.\n", "hora")
    self.textbox.see("end")
    self.textbox.configure(state="disabled")
