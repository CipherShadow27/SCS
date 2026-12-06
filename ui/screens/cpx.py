"""
BIGSHADOW LABS | Shadow Core Security
CypherX Engine 0.1.0 Alpha "Genesis"
Author: CypherWolf

@Module: cpx.py
@Description: Pantalla de CypherX (CYP) con terminal embebida.
    Copia este archivo a ui/screens/cpx.py, reemplazando el
    esqueleto vacío. El dashboard lo importa como CypherXFrame
    (y también como CPXFrame, por compatibilidad).

    La terminal corre dentro de la misma ventana, sin abrir
    otra ventana. Los scripts corren en un hilo aparte para
    que la interfaz no se congele.
"""

import math
import queue
import random
import threading
import time
import tkinter as tk
from datetime import datetime
from pathlib import Path

import customtkinter as ctk

try:
    from PIL import Image
except Exception:
    Image = None

COLOR = "#ff0000"


def _color_perfil(theme, default=COLOR):
    """Color principal de CypherX, desde el ThemeManager si existe."""
    try:
        if theme is not None and hasattr(theme, "get_ai_color"):
            c = theme.get_ai_color("cypherx", "primary")
            if c:
                return c
        if theme is not None and hasattr(theme, "get_ai_profile"):
            perfil = theme.get_ai_profile("cypherx") or {}
            if isinstance(perfil, dict) and perfil.get("primary"):
                return perfil["primary"]
    except Exception:
        pass
    return default


class CypherXFrame(ctk.CTkFrame):
    """Pantalla de CypherX: defensa / seguridad. Cypher protege."""

    SCRIPTS = ["cypher_keys.py"]

    def __init__(self, master, theme=None, show_frame_callback=None, asistente=None, **kwargs):
        super().__init__(master, fg_color="#0a0a0a", **kwargs)
        self.theme = theme
        self.show_frame_callback = show_frame_callback
        self.asistente = asistente  # AsistenteTrinity del dashboard, o None si no está
        if self.asistente is None:
            self.asistente = self._buscar_asistente()
        self.color = _color_perfil(theme)
        self.cola = queue.Queue()
        self.ejecutando = False

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        # Encabezado centrado, como en Génesis: imagen, nombre,
        # rol, y chips de script / canal / estado.
        encabezado = ctk.CTkFrame(self, fg_color="transparent")
        encabezado.grid(row=0, column=0, sticky="ew", padx=16, pady=(10, 2))
        self._foto_main = None
        lbl_img = ctk.CTkLabel(encabezado, text="●", font=ctk.CTkFont(size=32, weight="bold"), text_color="#ff6b60")
        lbl_img.pack()
        if Image is not None:
            for base in [Path(__file__).resolve().parents[2], Path.cwd()]:
                ruta_img = base / "assets/images/trinityox/cpx/main_cpx.png"
                if ruta_img.is_file():
                    try:
                        img_main = Image.open(ruta_img).convert("RGBA")
                        self._foto_main = ctk.CTkImage(light_image=img_main, dark_image=img_main, size=(64, 64))
                        lbl_img.configure(image=self._foto_main, text="")
                        break
                    except Exception:
                        pass
        ctk.CTkLabel(
            encabezado, text="CypherX  [CYP]",
            font=ctk.CTkFont(size=22, weight="bold"), text_color="#ff6b60",
        ).pack()
        ctk.CTkLabel(
            encabezado, text="Defensa / seguridad  ·  Protegiendo la manada con garras digitales",
            font=ctk.CTkFont(size=13), text_color="gray",
        ).pack()
        fila_chips = ctk.CTkFrame(encabezado, fg_color="transparent")
        fila_chips.pack(pady=(6, 2))
        ctk.CTkLabel(
            fila_chips, text="SCRIPT: cypher_keys.py",
            font=ctk.CTkFont(family="JetBrains Mono", size=10), text_color="#ff6b60",
        ).pack(side="left", padx=8)
        ctk.CTkLabel(
            fila_chips, text="CANAL: Seguro",
            font=ctk.CTkFont(family="JetBrains Mono", size=10), text_color="gray",
        ).pack(side="left", padx=8)
        self.lbl_chip_estado = ctk.CTkLabel(
            fila_chips, text="● EN ESPERA",
            font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"), text_color="gray",
        )
        self.lbl_chip_estado.pack(side="left", padx=8)

        # Barra de la terminal, como en Cerberus, con reloj en vivo.
        barra_term = ctk.CTkFrame(self, fg_color="transparent")
        barra_term.grid(row=1, column=0, sticky="ew", padx=16, pady=(4, 4))
        ctk.CTkLabel(
            barra_term, text="● ● ●  CYPHERX_CORE // TERMINAL",
            font=ctk.CTkFont(family="JetBrains Mono", size=11), text_color="gray",
        ).pack(side="left")
        self.lbl_reloj = ctk.CTkLabel(
            barra_term, text="", font=ctk.CTkFont(family="JetBrains Mono", size=11),
            text_color="#ff6b60",
        )
        self.lbl_reloj.pack(side="right")
        self.after(200, self._actualizar_reloj)

        self.terminal = ctk.CTkTextbox(
            self, font=("JetBrains Mono", 13),
            fg_color="black", text_color="#ff6b60",
            border_width=1, border_color="#ff0000",
        )
        self.terminal.grid(row=3, column=0, sticky="nsew", padx=16)
        # Banner inicial centrado, no a la izquierda.
        self.terminal.tag_config("centro", justify="center")
        self.terminal.insert("0.0", "════════  CypherX // TERMINAL  ════════\nCypherX listo. Pulsa Inicializar.\nroot@shadowcore:~$ _\n")
        self.terminal.tag_add("centro", "1.0", "4.0")
        self.terminal.configure(state="disabled")

        # Pulso en vivo bajo la terminal, como en Génesis.
        self._pulso_t = 0.0
        self._pulso_puntos = [14] * 127
        self._pulso_color = "#ff6b60"
        self.canvas_pulso = tk.Canvas(
            self, width=760, height=28, bg="black",
            highlightthickness=1, highlightbackground="#ff6b60",
        )
        self.canvas_pulso.grid(row=4, column=0, sticky="ew", padx=16, pady=(6, 0))
        self.after(200, self._animar_pulso)

        fila = ctk.CTkFrame(self, fg_color="transparent")
        fila.grid(row=5, column=0, sticky="ew", padx=16, pady=(12, 16))

        self.boton = ctk.CTkButton(
            fila, text="▶  Inicializar CypherX",
            fg_color=self.color, text_color="black",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self.ejecutar,
        )
        self.boton.pack(side="left")

        ctk.CTkButton(
            fila, text="Limpiar terminal", fg_color="transparent",
            border_width=1, border_color=self.color, command=self.limpiar,
        ).pack(side="left", padx=10)


        self.estado = ctk.CTkLabel(fila, text="En espera", text_color="gray")
        self.estado.pack(side="right")

        self.after(100, self._revisar_cola)

    def _actualizar_reloj(self):
        if not self.winfo_exists():
            return
        try:
            self.lbl_reloj.configure(text=datetime.now().strftime("%H:%M:%S"))
        except Exception:
            pass
        self.after(1000, self._actualizar_reloj)

    def _animar_pulso(self):
        if not self.winfo_exists():
            return
        try:
            self._pulso_t += 0.35
            y = 14 + int(math.sin(self._pulso_t) * 6) + random.randint(-2, 2)
            if random.random() < 0.05:
                y += random.choice([-10, 10])
            y = max(2, min(26, y))
            self._pulso_puntos.append(y)
            self._pulso_puntos.pop(0)
            coords = []
            for i, valor in enumerate(self._pulso_puntos):
                coords.extend([i * 6, valor])
            self.canvas_pulso.delete("all")
            self.canvas_pulso.create_line(coords, fill=self._pulso_color, width=1)
        except Exception:
            pass
        self.after(70, self._animar_pulso)

    def ejecutar(self):
        if self.ejecutando:
            return
        self.ejecutando = True
        self.boton.configure(state="disabled", text="Ejecutando...")
        self.estado.configure(text="Ejecutando...", text_color="orange")
        self.lbl_chip_estado.configure(text="● EJECUTANDO…", text_color="orange")
        self._escribir("\n> Inicializando CypherX...\n")
        threading.Thread(target=self._hilo, daemon=True).start()

    def _hilo(self):
        try:
            self.cola.put(("log", "> CypherX: preparando canal seguro..."))
            time.sleep(0.4)
            self.cola.put(("log", "> Claves cargadas. Canal listo."))
            # Para correr un script bash real, descomenta:
            # from core.script_executor import ScriptExecutor
            # ScriptExecutor.run_script("TrinityOX/cypher_keys.sh",
            #                           lambda t: self.cola.put(("log", t)))
            self.cola.put(("fin", "CypherX listo ✓"))
        except Exception as error:
            self.cola.put(("error", f"Error: {error}"))

    def _revisar_cola(self):
        try:
            while True:
                tipo, texto = self.cola.get_nowait()
                if tipo in ("fin", "error"):
                    self.ejecutando = False
                    self.boton.configure(state="normal", text="▶  Inicializar CypherX")
                    self.estado.configure(
                        text=texto, text_color="green" if tipo == "fin" else "red")
                    self.lbl_chip_estado.configure(
                        text="● LISTO ✓" if tipo == "fin" else "● ERROR",
                        text_color="green" if tipo == "fin" else "red")
                    if tipo == "error":
                        self._avisar_error(
                            f"Eso falló, pero no es el fin del mundo. Te armo el plan.")
                self._escribir(f"{texto}\n")
        except queue.Empty:
            pass
        self.after(100, self._revisar_cola)

    def _buscar_asistente(self):
        """Busca el asistente subiendo por los padres (main_area -> dashboard).
        Si el dashboard es viejo y no lo pasa, devuelve None y al primer
        error se crea uno propio, para que el aviso sí salga."""
        try:
            padre = self.master
            for _ in range(5):
                if padre is None:
                    break
                a = getattr(padre, "asistente", None)
                if a is not None:
                    return a
                padre = getattr(padre, "master", None)
        except Exception:
            pass
        return None

    def _avisar_error(self, texto):
        try:
            if getattr(self, "asistente", None) is None:
                # No venía del dashboard: crear uno propio en main_area.
                from ui.widgets.notificacion_ia import AsistenteTrinity
                self.asistente = AsistenteTrinity(self.master)
            if self.asistente is not None:
                self.asistente.avisar("script_error", texto)
        except Exception:
            pass

    def probar_riesgo(self):
        """Prueba manual de CPX Fase 1a: aviso de seguridad, sin acción.
        No toca firewall ni TOR, solo muestra la tarjeta roja de CypherX."""
        try:
            if getattr(self, "asistente", None) is None:
                self.asistente = self._buscar_asistente()
            if getattr(self, "asistente", None) is None:
                from ui.widgets.notificacion_ia import AsistenteTrinity
                self.asistente = AsistenteTrinity(self.master)
            self.asistente.avisar(
                "seguridad",
                "RIESGO DETECTADO. Prueba CPX, solo aviso, sin acción.")
        except Exception:
            pass

    def probar_error(self):
        """Prueba manual: simula que el script falló, para ver el aviso de PNX.
        No toca ningún script real. Llámalo desde la consola o con un botón de prueba."""
        self.cola.put(("error", "Error simulado: cypher_init.py no encontrado"))

    def _escribir(self, texto):
        self.terminal.configure(state="normal")
        self.terminal.insert("end", texto)
        self.terminal.see("end")
        self.terminal.configure(state="disabled")

    def limpiar(self):
        self.terminal.configure(state="normal")
        self.terminal.delete("0.0", "end")
        self.terminal.configure(state="disabled")
        self.estado.configure(text="En espera", text_color="gray")
        self.lbl_chip_estado.configure(text="● EN ESPERA", text_color="gray")


# Alias por compatibilidad con el dashboard antiguo.
CPXFrame = CypherXFrame


def main():
    ctk.set_appearance_mode("dark")
    app = ctk.CTk()
    app.geometry("900x560")
    app.title("CypherX - prueba")
    CypherXFrame(app).pack(fill="both", expand=True)
    app.mainloop()


if __name__ == "__main__":
    main()
