import customtkinter as ctk
from core.sistema.resource_manager import PrimeNodex
from ui.widgets.dashboard.avisos import icono_pnx
from ui.widgets.chat.chat_overlay import UnifiedFloatingDeck

class AgentWorkspaceView(ctk.CTkFrame):
    """Vista modular de 4 zonas para PNX / XNX / CPX con Plan Guiado PNX y Deck flotante."""

    AGENTES = {
        "pnx": {"nombre": "PrimeNodeX", "sigla": "PNX", "color": "#00ff66", "btn": "[ EJECUTAR ]",
                "desc": "Arquitectura y mentoría · Contacto directo · siempre deja un plan"},
        "xnx": {"nombre": "XentinelX", "sigla": "XNX", "color": "#a855f7", "btn": "[ TRANSMITE ]",
                "desc": "Visión y centinela · Vigilancia · ingeniería social"},
        "cpx": {"nombre": "CypherX", "sigla": "CPX", "color": "#ff2a2a", "btn": "[ INYECTAR ]",
                "desc": "Defensa / seguridad · Protegiendo la manada con garras digitales"},
    }

    def __init__(self, master, agente_key="cpx", pnx_avatar_img=None, **kwargs):
        super().__init__(master, fg_color="#080a0e", corner_radius=12, border_width=1, border_color="#171b24", **kwargs)
        self.agente_key = agente_key
        cfg = self.AGENTES.get(agente_key, self.AGENTES["cpx"])
        col = cfg["color"]

        # 1. Cabecera del módulo
        head = ctk.CTkFrame(self, fg_color="transparent")
        head.pack(fill="x", padx=16, pady=(10, 6))

        self.title_lbl = ctk.CTkLabel(
            head,
            text=f"{cfg['nombre']} [{cfg['sigla']}]",
            font=ctk.CTkFont(family="JetBrains Mono", size=20, weight="bold"),
            text_color=col,
        )
        self.title_lbl.pack()

        self.sub_lbl = ctk.CTkLabel(
            head,
            text=cfg["desc"],
            font=ctk.CTkFont(family="JetBrains Mono", size=10),
            text_color="#94a3b8",
        )
        self.sub_lbl.pack()

        # 2. Cuadrícula principal (2 filas x 2 columnas: 65% izquierda / 35% derecha)
        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="both", expand=True, padx=12, pady=(4, 10))
        grid.grid_columnconfigure(0, weight=65)
        grid.grid_columnconfigure(1, weight=35)
        grid.grid_rowconfigure(0, weight=55)
        grid.grid_rowconfigure(1, weight=45)

        # --- ZONA A (Arriba Izquierda): TERMINAL DE EJECUCIÓN ---
        term_card = ctk.CTkFrame(grid, fg_color="#0a0d12", corner_radius=10, border_width=1, border_color="#1d232f")
        term_card.grid(row=0, column=0, padx=(0, 6), pady=(0, 6), sticky="nsew")

        t_head = ctk.CTkFrame(term_card, fg_color="transparent")
        t_head.pack(fill="x", padx=10, pady=(6, 2))
        self.term_title = ctk.CTkLabel(
            t_head, text=f"● {cfg['sigla']}_CORE // TERMINAL",
            font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"), text_color=col
        )
        self.term_title.pack(side="left")

        self.term_box = ctk.CTkTextbox(
            term_card, fg_color="#06080c", text_color=col,
            font=ctk.CTkFont(family="JetBrains Mono", size=10),
            border_width=1, border_color="#181d27",
        )
        self.term_box.pack(fill="both", expand=True, padx=8, pady=(2, 8))

        # --- ZONA B (Arriba Derecha): PLAN GUIADO PRIMENODEX (Exclusivo Arquitecto) ---
        plan_card = ctk.CTkFrame(grid, fg_color="#0a0d12", corner_radius=10, border_width=1, border_color="#00ff66")
        plan_card.grid(row=0, column=1, padx=(6, 0), pady=(0, 6), sticky="nsew")

        p_badge = ctk.CTkLabel(
            plan_card, text="  Plan Guiado PrimeNodeX  ",
            font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
            fg_color="#0e2918", text_color="#00ff66", corner_radius=6
        )
        p_badge.pack(anchor="w", padx=10, pady=(8, 4))

        self.plan_box = ctk.CTkTextbox(
            plan_card, height=60, fg_color="#06080c", text_color="#cbd5e1",
            font=ctk.CTkFont(family="JetBrains Mono", size=10),
            border_width=1, border_color="#162b1e", wrap="word"
        )
        self.plan_box.pack(fill="both", expand=True, padx=8, pady=(2, 6))
        self.plan_box.insert("end", "▶ PASO 1\nEn orden: sin hallazgos críticos que requieran remediación. PrimeNodeX contigo.\n")
        self.plan_box.configure(state="disabled")

        p_btns = ctk.CTkFrame(plan_card, fg_color="transparent")
        p_btns.pack(side="bottom", fill="x", padx=8, pady=(0, 8), before=self.plan_box)
        p_btns.grid_columnconfigure((0, 1, 2), weight=1)

        # Botón Automatizar deshabilitado con contraste limpio (verde oscuro apagado)
        self.auto_btn = ctk.CTkButton(
            p_btns, text="Automatizar", height=26, corner_radius=5,
            font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
            fg_color="#123820", text_color_disabled="#4e7a5c", state="disabled"
        )
        self.auto_btn.grid(row=0, column=0, padx=2, sticky="ew")

        ctk.CTkButton(
            p_btns, text="Explicar en chat", height=26, corner_radius=5,
            font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
            fg_color="#161b26", hover_color="#1f2838", text_color="#00ff66",
            border_width=1, border_color="#00ff66",
            command=self._abrir_explicacion_pnx,
        ).grid(row=0, column=1, padx=2, sticky="ew")

        ctk.CTkButton(
            p_btns, text="Confirmar hecho ✓", height=26, corner_radius=5,
            font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
            fg_color="#161b26", hover_color="#1f2838", text_color="#cbd5e1",
        ).grid(row=0, column=2, padx=2, sticky="ew")

        # --- ZONA C (Abajo Izquierda): DECK DE CHAT DE LA IA ACTIVA ---
        chat_card = ctk.CTkFrame(grid, fg_color="#0a0d12", corner_radius=10, border_width=1, border_color="#1d232f")
        chat_card.grid(row=1, column=0, padx=(0, 6), pady=(6, 0), sticky="nsew")

        # Chat real de la IA (mismo Deck de las pantallas anteriores)
        from ui.widgets.ia.ia_4_secciones import IADeckChat
        self.chat_deck = IADeckChat(
            chat_card, ia=agente_key, nombre=cfg["nombre"],
            deck=f"{cfg['nombre']}-Deck", color=col)
        self.chat_deck.pack(fill="both", expand=True, padx=6, pady=6)
        self._enlazar_ampliar(chat_card)

        # --- ZONA D (Abajo Derecha): PANEL // CONTROL ---
        ctrl_card = ctk.CTkFrame(grid, fg_color="#0a0d12", corner_radius=10, border_width=1, border_color="#1d232f")
        ctrl_card.grid(row=1, column=1, padx=(6, 0), pady=(6, 0), sticky="nsew")

        ctk.CTkLabel(
            ctrl_card, text="● PANEL // CONTROL ●",
            font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
            text_color=col
        ).pack(pady=(8, 6))

        tabs = ctk.CTkTabview(
            ctrl_card, height=130, fg_color="#07090d",
            segmented_button_fg_color="#10141d",
            segmented_button_selected_color=col,
            segmented_button_selected_hover_color=col,
        )
        tabs.pack(fill="both", expand=True, padx=8, pady=(0, 6))
        for tab_name in ("Acciones", "Revisiones", "Root"):
            tabs.add(tab_name)

        ctk.CTkButton(tabs.tab("Acciones"), text="● Auditoría Rápida", height=26, fg_color="#121620").pack(fill="x", padx=12, pady=4)
        ctk.CTkButton(tabs.tab("Acciones"), text="● Escaneo Malware", height=26, fg_color="#121620").pack(fill="x", padx=12, pady=4)

        foot_btns = ctk.CTkFrame(ctrl_card, fg_color="transparent")
        foot_btns.pack(fill="x", padx=8, pady=(0, 8))
        foot_btns.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkButton(foot_btns, text="Historial", height=26, fg_color="#141822").grid(row=0, column=0, padx=2, sticky="ew")
        ctk.CTkButton(foot_btns, text="Limpiar terminal", height=26, fg_color="#141822").grid(row=0, column=1, padx=2, sticky="ew")

        # 3. Flotante de PNX: solo en XNX y CPX; se minimiza junto a la entrada
        self.floating_deck = None
        if agente_key != "pnx":
            self.floating_deck = UnifiedFloatingDeck(
                self, agente="PrimeNodeX", pnx_avatar_img=pnx_avatar_img or icono_pnx(archivo=PrimeNodex.IA_PNX))
            self.floating_deck.minimizar = self._minimizar_pnx
            # el botón "—" guarda la función original: se vuelve a enlazar
            _enlazar_minimizar(self.floating_deck, self._minimizar_pnx)

    def _enlazar_ampliar(self, tarjeta):
        """/ampliar: el chat ocupa también la terminal; /reducir o Esc lo regresa."""
        deck = self.chat_deck

        def ampliar(*_):
            tarjeta.grid_configure(row=0, rowspan=2, pady=0)
            tarjeta.lift()
            deck._ampliado = True
            return True

        def reducir(*_):
            if not deck._ampliado:
                return False
            tarjeta.grid_configure(row=1, rowspan=1, pady=(6, 0))
            deck._ampliado = False
            return True

        deck._ampliar_chat, deck._reducir_chat = ampliar, reducir

    def _minimizar_pnx(self):
        self.floating_deck.place_forget()
        self.chat_deck.mostrar_logo_pnx(
            self.floating_deck.pnx_avatar_img, self._restaurar_pnx)

    def _restaurar_pnx(self):
        self.chat_deck.ocultar_logo_pnx()
        self.floating_deck.restaurar()

    def _abrir_explicacion_pnx(self):
        """PNX explica en su propio chat; XNX y CPX abren el flotante."""
        aviso = ("Todavía no leo la salida de la terminal en esta vista. "
                 "Pega aquí lo que quieras revisar.")
        if self.floating_deck is None:
            self.chat_deck._burbuja(aviso, "ia")
            return
        self.chat_deck.ocultar_logo_pnx()
        self.floating_deck.abrir(side="left")
        self.floating_deck.agregar_mensaje("PrimeNodeX", aviso)


def _enlazar_minimizar(widget, funcion):
    for hijo in widget.winfo_children():
        if isinstance(hijo, ctk.CTkButton) and hijo.cget("text") in ("—", "–", "-", "_", "▁"):
            hijo.configure(command=funcion)
        _enlazar_minimizar(hijo, funcion)
