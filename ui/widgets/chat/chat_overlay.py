import math
import random
import tkinter as tk
import customtkinter as ctk

class _MiniVoiceWave(ctk.CTkFrame):
    """Modulador de voz discreto para el Deck flotante."""
    def __init__(self, master, width=90, height=20, color="#00ff66"):
        super().__init__(master, fg_color="transparent")
        self.w, self.h, self.color = width, height, color
        self._active = False
        self._phase = 0.0
        self.cv = tk.Canvas(self, width=width, height=height, bg="#0d1017", highlightthickness=0)
        self.cv.pack()
        self._tick()

    def set_state(self, color: str = None, active: bool = None):
        if color is not None:
            self.color = color
        if active is not None:
            self._active = active

    def _tick(self):
        if not self.winfo_exists():
            return
        self.cv.delete("all")
        bars = 9
        gap = self.w // (bars + 1)
        cy = self.h // 2
        for i in range(bars):
            x = (i + 1) * gap
            if self._active:
                amp = max(2, int(abs(math.sin(self._phase + i * 0.7)) * random.uniform(0.5, 1.0) * (cy - 2)))
                col = self.color
            else:
                amp = 1
                col = "#242936"
            self.cv.create_line(x, cy - amp, x, cy + amp, fill=col, width=2, capstyle="round")
        self._phase += 0.45
        self.after(60, self._tick)

class UnifiedFloatingDeck(ctk.CTkFrame):
    """Chat flotante táctico unificado (Génesis + 'Explicar en chat' de PrimeNodeX)."""

    THEMES = {
        "PrimeNodeX": {"color": "#00ff66", "btn": "[ EJECUTAR ]", "tag": "PNX_MENTOR // GUÍA ACTIVA"},
        "XentinelX": {"color": "#a855f7", "btn": "[ TRANSMITE ]", "tag": "XNX_CENTINELA // FRECUENCIA"},
        "CypherX": {"color": "#ff2a2a", "btn": "[ INYECTAR ]", "tag": "CPX_GUARDIÁN // CANAL SEGURO"},
    }

    def __init__(self, master, agente="PrimeNodeX", width=440, height=390,
                 pnx_avatar_img=None, dock_entry_parent=None, on_send=None, **kwargs):
        super().__init__(
            master,
            width=width,
            height=height,
            fg_color="#090b10",
            corner_radius=10,
            border_width=2,
            border_color="#00ff66",
            **kwargs,
        )
        self.pack_propagate(False)
        self.agente = agente
        self.on_send = on_send
        self.pnx_avatar_img = pnx_avatar_img
        if self.pnx_avatar_img is None:
            try:
                from PIL import Image
                from core.sistema.resource_manager import PrimeNodex
                self.pnx_avatar_img = ctk.CTkImage(
                    light_image=Image.open(PrimeNodex.IA_PNX),
                    dark_image=Image.open(PrimeNodex.IA_PNX),
                size=(24,24)
                )
            except Exception:
                self.pnx_avatar_img = None
    
        self.dock_entry_parent = dock_entry_parent  # Contenedor donde aparece el botón minimizado
        self._drag = {"x": 0, "y": 0}
        self._mini_btn = None
        self._loading = False
        self._load_ang = 0
        self._last_place_cfg = {"relx": 0.04, "rely": 0.52, "anchor": "w"}

        cfg = self.THEMES.get(agente, self.THEMES["PrimeNodeX"])
        col = cfg["color"]

        # 1. Cabecera arrastrable con controles tácticos (_, Cerrar)
        self.header = ctk.CTkFrame(self, fg_color="#0e1118", height=32, corner_radius=6)
        self.header.pack(fill="x", padx=6, pady=(6, 4))
        self.header.pack_propagate(False)

        self.title_lbl = ctk.CTkLabel(
            self.header,
            text=f"● {agente}-Deck  ·  ONLINE",
            font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
            text_color=col,
        )
        self.title_lbl.pack(side="left", padx=10)

        # Botón Cerrar
        ctk.CTkButton(
            self.header, text="✕ Cerrar", width=62, height=22, corner_radius=5,
            font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
            fg_color="#161b26", hover_color="#281519", text_color="#cbd5e1",
            command=self.cerrar,
        ).pack(side="right", padx=(4, 6))

        # Botón Minimizar (crea el acceso rápido con la imagen de PNX junto al input)
        ctk.CTkButton(
            self.header, text="—", width=26, height=22, corner_radius=5,
            font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
            fg_color="#161b26", hover_color="#1f2736", text_color=col,
            command=self.minimizar,
        ).pack(side="right", padx=2)

        self.wave = _MiniVoiceWave(self.header, width=76, height=18, color=col)
        self.wave.pack(side="right", padx=6)

        for w in (self.header, self.title_lbl):
            w.bind("<ButtonPress-1>", self._start_drag)
            w.bind("<B1-Motion>", self._on_drag)

        # 2. Sub-barra de contexto / rol activo
        self.sub_lbl = ctk.CTkLabel(
            self,
            text=cfg["tag"],
            font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
            text_color=col,
            anchor="w",
        )
        self.sub_lbl.pack(fill="x", padx=12, pady=(0, 4))

        # 3. Caja de mensajes con borde neón fino
        self.chat_box = ctk.CTkTextbox(
            self,
            fg_color="#06080c",
            text_color="#e2e8f0",
            font=ctk.CTkFont(family="JetBrains Mono", size=10),
            border_width=1,
            border_color=col,
            corner_radius=8,
            wrap="word",
        )
        self.chat_box.pack(fill="both", expand=True, padx=8, pady=(0, 6))
        self.chat_box.configure(state="disabled")

        # 4. Barra de entrada inferior
        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.pack(fill="x", padx=8, pady=(0, 8))

        self.entry = ctk.CTkEntry(
            bottom,
            height=30,
            placeholder_text="¿Qué vamos a analizar o explicar?",
            fg_color="#0d1017",
            border_color="#232936",
            text_color="#f8fafc",
            font=ctk.CTkFont(family="JetBrains Mono", size=10),
        )
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.entry.bind("<Return>", lambda e: self._enviar())

        self.send_btn = ctk.CTkButton(
            bottom,
            text=cfg["btn"],
            width=105,
            height=30,
            corner_radius=5,
            font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
            fg_color=col,
            text_color="#041008" if agente == "PrimeNodeX" else "#ffffff",
            command=self._enviar,
        )
        self.send_btn.pack(side="right")

        # 5. Overlay interno de Cerberus (cuando está cargando historial o explicación)
        self.loader_overlay = ctk.CTkFrame(self, fg_color="#07090e", corner_radius=8)
        self.loader_cv = tk.Canvas(self.loader_overlay, width=110, height=110, bg="#07090e", highlightthickness=0)
        self.loader_cv.pack(pady=(55, 8))
        self.loader_lbl = ctk.CTkLabel(
            self.loader_overlay,
            text="CERBERUS // DECODIFICANDO HISTORIAL...",
            font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
            text_color="#38bdf8",
        )
        self.loader_lbl.pack()

        self.set_agente(agente)

    def set_agente(self, agente: str):
        self.agente = agente
        cfg = self.THEMES.get(agente, self.THEMES["PrimeNodeX"])
        col = cfg["color"]
        self.configure(border_color=col)
        self.title_lbl.configure(text=f"● {agente}-Deck  ·  ONLINE", text_color=col)
        self.sub_lbl.configure(text=cfg["tag"], text_color=col)
        self.chat_box.configure(border_color=col)
        self.send_btn.configure(
            text=cfg["btn"],
            fg_color=col,
            text_color="#041008" if agente == "PrimeNodeX" else "#ffffff",
        )
        self.wave.set_state(color=col)

    def abrir(self, side="left", con_carga_historial=False):
        """Muestra el Deck flotante a la izquierda ('Explicar en chat') o derecha (Génesis)."""
        if self._mini_btn and self._mini_btn.winfo_exists():
            self._mini_btn.destroy()
            self._mini_btn = None

        if side == "left":
            self._last_place_cfg = {"x": 225, "rely": 0.56, "anchor": "w"}
        else:
            self._last_place_cfg = {"relx": 0.985, "rely": 0.55, "anchor": "e"}

        self.place(**self._last_place_cfg)
        self.lift()

        if con_carga_historial:
            self.mostrar_carga_interna(True, "CERBERUS // SINCRONIZANDO HISTORIAL...")

    def mostrar_carga_interna(self, activo: bool, texto="CERBERUS // PROCESANDO..."):
        self._loading = activo
        if activo:
            self.loader_lbl.configure(text=texto)
            self.loader_overlay.place(x=6, y=42, relwidth=0.97, relheight=0.87)
            self.loader_overlay.lift()
            self._animar_loader_interno()
        else:
            self.loader_overlay.place_forget()

    def _animar_loader_interno(self):
        if not self._loading or not self.winfo_exists():
            return
        c = self.loader_cv
        c.delete("all")
        c.create_arc(12, 12, 98, 98, start=self._load_ang, extent=110, style="arc", outline="#00ff66", width=2)
        c.create_arc(22, 22, 88, 88, start=-self._load_ang * 1.4, extent=130, style="arc", outline="#a855f7", width=2)
        c.create_arc(32, 32, 78, 78, start=self._load_ang * 1.8, extent=150, style="arc", outline="#ff2a2a", width=2)
        c.create_oval(48, 48, 62, 62, outline="#38bdf8", width=2)
        self._load_ang = (self._load_ang + 6) % 360
        self.after(45, self._animar_loader_interno)

    def minimizar(self):
        """Minimiza el chat flotante a un botón con el avatar de PrimeNodeX junto al input."""
        self.place_forget()
        if self.dock_entry_parent and self.dock_entry_parent.winfo_exists():
            if self._mini_btn and self._mini_btn.winfo_exists():
                self._mini_btn.destroy()
            self._mini_btn = ctk.CTkButton(
                self.dock_entry_parent,
                text="" if self.pnx_avatar_img else "PNX",
                image=self.pnx_avatar_img,
                width=34,
                height=30,
                corner_radius=6,
                fg_color="#0b1a11",
                hover_color="#143320",
                border_width=1,
                border_color="#00ff66",
                font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
                text_color="#00ff66",
                command=self.restaurar,
            )
            # Se coloca a la izquierda del campo de texto donde se ingresa el mensaje
            children = self.dock_entry_parent.winfo_children()
            if children:
                self._mini_btn.pack(side="left", before=children[0], padx=(0, 6))
            else:
                self._mini_btn.pack(side="left", padx=(0, 6))

    def restaurar(self):
        if self._mini_btn and self._mini_btn.winfo_exists():
            self._mini_btn.destroy()
            self._mini_btn = None
        self.place(**self._last_place_cfg)
        self.lift()

    def cerrar(self):
        self._loading = False
        if self._mini_btn and self._mini_btn.winfo_exists():
            self._mini_btn.destroy()
            self._mini_btn = None
        self.place_forget()

    def agregar_mensaje(self, autor: str, texto: str):
        self.chat_box.configure(state="normal")
        self.chat_box.insert("end", f"[{autor}]: {texto}\n\n")
        self.chat_box.see("end")
        self.chat_box.configure(state="disabled")

    def _enviar(self):
        txt = self.entry.get().strip()
        if not txt:
            return
        self.entry.delete(0, "end")
        self.agregar_mensaje("OPERADOR", txt)
        self.wave.set_state(active=True)
        self.after(1200, lambda: self.wave.set_state(active=False))
        if self.on_send:
            self.on_send(txt)

    def _start_drag(self, event):
        self._drag["x"] = event.x
        self._drag["y"] = event.y

    def _on_drag(self, event):
        nx = max(0, self.winfo_x() + (event.x - self._drag["x"]))
        ny = max(0, self.winfo_y() + (event.y - self._drag["y"]))
        self.place(x=nx, y=ny, anchor="nw")

