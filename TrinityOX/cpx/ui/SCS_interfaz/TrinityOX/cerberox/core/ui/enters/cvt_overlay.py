import tkinter as tk
import customtkinter as ctk

class CerberusTransitionOverlay(ctk.CTkFrame):
    """Overlay rápido de Cerberus con validación de procesos en tiempo real."""

    PROCESOS = [
        "Verificando hashes de sesión...",
        "Sincronizando buffers de historial...",
        "Validando permisos en modo solo lectura...",
        "Calibrando directivas del agente...",
    ]

    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color="#06080c",
            corner_radius=12,
            border_width=1,
            border_color="#38bdf8",
            **kwargs,
        )
        self._running = False
        self._ang = 0
        self._step_idx = 0

        center = ctk.CTkFrame(self, fg_color="transparent")
        center.place(relx=0.5, rely=0.5, anchor="center")

        self.cv = tk.Canvas(center, width=130, height=130, bg="#06080c", highlightthickness=0)
        self.cv.pack(pady=(0, 10))

        self.title_lbl = ctk.CTkLabel(
            center,
            text="CERBERUS // CONMUTANDO NODO",
            font=ctk.CTkFont(family="JetBrains Mono", size=14, weight="bold"),
            text_color="#38bdf8",
        )
        self.title_lbl.pack()

        self.proc_lbl = ctk.CTkLabel(
            center,
            text="> Validando entorno...",
            font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
            text_color="#00ff66",
        )
        self.proc_lbl.pack(pady=(6, 0))

    def mostrar(self, destino="PrimeNodeX"):
        self.title_lbl.configure(text=f"CERBERUS // CARGANDO {destino.upper()}")
        self._step_idx = 0
        self.place(x=0, y=0, relwidth=1.0, relheight=1.0)
        self.lift()
        self.update_idletasks()
        self.lift()
        if not self._running:
            self._running = True
            self._animar()
            self._rotar_proceso()

    def ocultar(self, suave=True):
        if not suave or not self.winfo_exists():
            self._running=False; self.place_forget(); return
        pasos=[("#00cc52","#8644c7","#cc2222","#2c96c7","#1e3a4c"),
               ("#00993d","#643395","#991919","#217095","#172834"),
               ("#006629","#432263","#661111","#164b63","#101920"),
               ("#003314","#211131","#330808","#0b2531","#0a0e12")]
        def _fade(i=0):
            if not self.winfo_exists(): return
            if i < len(pasos):
                c1,c2,c3,core,borde=pasos[i]
                self.configure(border_color=borde)
                self.title_lbl.configure(text_color=core)
                self.proc_lbl.configure(text_color=c1)
                c=self.cv; c.delete("all")
                c.create_arc(12,12,118,118,start=self._ang,extent=110,style="arc",outline=c1,width=3)
                c.create_arc(24,24,106,106,start=-self._ang*1.3,extent=130,style="arc",outline=c2,width=3)
                c.create_arc(36,36,94,94,start=self._ang*1.6,extent=150,style="arc",outline=c3,width=3)
                c.create_oval(57,57,73,73,outline=core,width=2)
                self._ang=(self._ang+6)%360
                self.after(45, lambda: _fade(i+1))
            else:
                self._running=False
                self.configure(border_color="#38bdf8")
                self.title_lbl.configure(text_color="#38bdf8")
                self.proc_lbl.configure(text_color="#00ff66")
                self.place_forget()
        self._running=False; _fade(0)

    def _rotar_proceso(self):
        if not self._running or not self.winfo_exists():
            return
        msg = self.PROCESOS[self._step_idx % len(self.PROCESOS)]
        self.proc_lbl.configure(text=f"> {msg}")
        self._step_idx += 1
        self.after(230, self._rotar_proceso)

    def _animar(self):
        if not self._running or not self.winfo_exists():
            return
        c = self.cv
        c.delete("all")
        c.create_arc(12, 12, 118, 118, start=self._ang, extent=110, style="arc", outline="#00ff66", width=3)
        c.create_arc(24, 24, 106, 106, start=-self._ang * 1.3, extent=130, style="arc", outline="#a855f7", width=3)
        c.create_arc(36, 36, 94, 94, start=self._ang * 1.6, extent=150, style="arc", outline="#ff2a2a", width=3)
        c.create_oval(57, 57, 73, 73, outline="#38bdf8", width=2)
        self._ang = (self._ang + 6) % 360
        self.after(40, self._animar)
