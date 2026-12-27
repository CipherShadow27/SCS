import customtkinter as ctk

class TacticalExitModal(ctk.CTkFrame):
    """Modal táctico de confirmación para cierre de sesión seguro."""

    def __init__(self, master, on_confirm=None, **kwargs):
        super().__init__(
            master,
            width=400,
            height=210,
            fg_color="#0a0c12",
            corner_radius=12,
            border_width=2,
            border_color="#ff2a2a",
            **kwargs,
        )
        self.pack_propagate(False)
        self.on_confirm = on_confirm

        # Cabecera de alerta
        head = ctk.CTkFrame(self, fg_color="#17080a", height=32, corner_radius=6)
        head.pack(fill="x", padx=8, pady=(8, 10))
        head.pack_propagate(False)

        ctk.CTkLabel(
            head,
            text="⚠  CYPHERX // PROTOCOLO DE DESCONEXIÓN",
            font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
            text_color="#ff2a2a",
        ).pack(side="left", padx=10)

        # Mensaje
        ctk.CTkLabel(
            self,
            text="¿Confirmas el cierre de la terminal TrinityOX?",
            font=ctk.CTkFont(family="JetBrains Mono", size=12, weight="bold"),
            text_color="#f8fafc",
        ).pack(pady=(6, 4))

        ctk.CTkLabel(
            self,
            text="Se purgarán los buffers temporales de sesión\ny se sellará el enlace con los 3 nodos.",
            font=ctk.CTkFont(family="JetBrains Mono", size=10),
            text_color="#94a3b8",
            justify="center",
        ).pack(pady=(0, 16))

        # Botones
        btns = ctk.CTkFrame(self, fg_color="transparent")
        btns.pack(fill="x", padx=24)
        btns.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkButton(
            btns,
            text="[ CANCELAR ]",
            height=32,
            corner_radius=6,
            font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
            fg_color="#161b26",
            hover_color="#222a3a",
            text_color="#cbd5e1",
            command=self.cerrar,
        ).grid(row=0, column=0, padx=(0, 6), sticky="ew")

        ctk.CTkButton(
            btns,
            text="[ SELLAR Y SALIR ]",
            height=32,
            corner_radius=6,
            font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
            fg_color="#dc2626",
            hover_color="#b91c1c",
            text_color="#ffffff",
            command=self._confirmar,
        ).grid(row=0, column=1, padx=(6, 0), sticky="ew")

    def mostrar(self):
        self.place(relx=0.5, rely=0.5, anchor="center")
        self.lift()

    def cerrar(self):
        self.place_forget()

    def _confirmar(self):
        self.place_forget()
        if self.on_confirm:
            self.on_confirm()
