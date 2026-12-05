"""
BIGSHADOW LABS | Shadow Core Security
CypherX Engine 0.1.0 Alpha "Genesis"
Author: CypherWolf

@Module: pnx.py
@Description: Pantalla de PrimeNodeX (PRI) con terminal embebida.
    Copia este archivo a ui/screens/pnx.py, reemplazando el
    esqueleto vacío. El dashboard lo importa como PrimeNodeXFrame
    (y también como PNXFrame, por compatibilidad).

    La terminal corre dentro de la misma ventana, sin abrir
    otra ventana. Los scripts corren en un hilo aparte para
    que la interfaz no se congele.
"""

import queue
import threading
import time

import customtkinter as ctk

COLOR = "#00ff00"
COLOR_DARK = "#008800"


def _color_perfil(theme, default=COLOR):
    """Color principal de PrimeNodeX, desde el ThemeManager si existe."""
    try:
        if theme is not None and hasattr(theme, "get_ai_color"):
            c = theme.get_ai_color("primenodex", "primary")
            if c:
                return c
        if theme is not None and hasattr(theme, "get_ai_profile"):
            perfil = theme.get_ai_profile("primenodex") or {}
            if isinstance(perfil, dict) and perfil.get("primary"):
                return perfil["primary"]
    except Exception:
        pass
    return default


class PrimeNodeXFrame(ctk.CTkFrame):
    """Pantalla de PrimeNodeX: lógica / decisiones. Prime piensa."""

    # Scripts de este módulo. Cambia la lista por tus scripts reales,
    # por ejemplo ["prime_init.sh"] y ponlos en TrinityOX/ o Scripts/.
    SCRIPTS = ["prime_init.py"]

    def __init__(self, master, theme=None, show_frame_callback=None, **kwargs):
        super().__init__(master, fg_color="#0a0a0a", **kwargs)
        self.theme = theme
        self.show_frame_callback = show_frame_callback
        self.color = _color_perfil(theme)
        self.cola = queue.Queue()
        self.ejecutando = False

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(
            self, text="PrimeNodeX  [PRI]",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=self.color, anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 0))

        ctk.CTkLabel(
            self, text="Lógica / decisiones  ·  Scripts: " + ", ".join(self.SCRIPTS),
            font=ctk.CTkFont(size=13), text_color="gray", anchor="w",
        ).grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 10))

        self.terminal = ctk.CTkTextbox(
            self, font=("JetBrains Mono", 13),
            fg_color="black", text_color=self.color,
            border_width=1, border_color=self.color,
        )
        self.terminal.grid(row=2, column=0, sticky="nsew", padx=16)
        self.terminal.insert("0.0", "PrimeNodeX listo. Pulsa Inicializar.\n")
        self.terminal.configure(state="disabled")

        fila = ctk.CTkFrame(self, fg_color="transparent")
        fila.grid(row=3, column=0, sticky="ew", padx=16, pady=(12, 16))

        self.boton = ctk.CTkButton(
            fila, text="▶  Inicializar PrimeNodeX",
            fg_color=self.color, text_color="black",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self.ejecutar,
        )
        self.boton.pack(side="left")

        ctk.CTkButton(
            fila, text="Limpiar terminal", fg_color="transparent",
            border_width=1, command=self.limpiar,
        ).pack(side="left", padx=10)

        self.estado = ctk.CTkLabel(fila, text="En espera", text_color="gray")
        self.estado.pack(side="right")

        self.after(100, self._revisar_cola)

    # -- Ejecución en hilo -------------------------------------------------
    def ejecutar(self):
        if self.ejecutando:
            return
        self.ejecutando = True
        self.boton.configure(state="disabled", text="Ejecutando...")
        self.estado.configure(text="Ejecutando...", text_color="orange")
        self._escribir("\n> Inicializando PrimeNodeX...\n")
        threading.Thread(target=self._hilo, daemon=True).start()

    def _hilo(self):
        """Aquí van tus scripts reales. Por ahora, un ejemplo que no falla."""
        try:
            self.cola.put(("log", "> SYSTEM: Initializing Security Protocol..."))
            time.sleep(0.4)
            self.cola.put(("log", "> LOADING PRIMENODEX MODULE..."))
            time.sleep(0.4)
            self.cola.put(("log", "> PrimeNodeX: la lógica mantiene los muros en pie."))
            # Para correr un script bash real, descomenta:
            # from core.script_executor import ScriptExecutor
            # ScriptExecutor.run_script("TrinityOX/prime_init.sh",
            #                           lambda t: self.cola.put(("log", t)))
            self.cola.put(("fin", "PrimeNodeX listo ✓"))
        except Exception as error:
            self.cola.put(("error", f"Error: {error}"))

    def _revisar_cola(self):
        try:
            while True:
                tipo, texto = self.cola.get_nowait()
                if tipo in ("fin", "error"):
                    self.ejecutando = False
                    self.boton.configure(state="normal", text="▶  Inicializar PrimeNodeX")
                    self.estado.configure(
                        text=texto, text_color="green" if tipo == "fin" else "red")
                self._escribir(f"{texto}\n")
        except queue.Empty:
            pass
        self.after(100, self._revisar_cola)

    def _escribir(self, texto):
        self.terminal.configure(state="normal")
        self.terminal.insert("end", texto)
        self.terminal.see("end")
        self.terminal.configure(state="disabled")

    def limpiar(self):
        self.terminal.configure(state="normal")
        self.terminal.delete("0.0", "end")
        self.terminal.configure(state="disabled")


# Alias por compatibilidad con el dashboard antiguo.
PNXFrame = PrimeNodeXFrame


def main():
    """Solo para probar esta pantalla sola, sin el dashboard."""
    ctk.set_appearance_mode("dark")
    app = ctk.CTk()
    app.geometry("900x560")
    app.title("PrimeNodeX - prueba")
    PrimeNodeXFrame(app).pack(fill="both", expand=True)
    app.mainloop()


if __name__ == "__main__":
    main()
