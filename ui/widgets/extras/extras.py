import webbrowser
import customtkinter as ctk

class KernelWorkspaceView(ctk.CTkFrame):
    """Vista modular de configuración, utilidades, telemetría y dossier de BigShadow Labs."""

    SECCIONES = [
        ("nucleo", "NÚCLEO", "#38bdf8"),
        ("red_neural", "RED_NEURAL", "#a855f7"),
        ("util_deck", "UTIL_DECK", "#00ff66"),
        ("hardware", "HARDWARE", "#f59e0b"),
        ("dossier", "DOSSIER", "#e2e8f0"),
    ]

    TEXTOS_LEGALES = {
        "privacidad": (
            "AVISO DE PRIVACIDAD // BIGSHADOW LABS (TRINITYOX)\n"
            "====================================================\n"
            "1. Arquitectura Local-First: Toda telemetría de hardware, red y logs\n"
            "   se procesa exclusivamente de forma local en el equipo del operador.\n"
            "2. Cero Exfiltración: Ninguna credencial, hash o captura de terminal\n"
            "   se transmite a servidores externos sin autorización explícita.\n"
            "3. Aislamiento OPSEC: Los módulos de auditoría operan en modo de solo\n"
            "   lectura por defecto para preservar la integridad del sistema."
        ),
        "licencia": (
            "LICENCIA DE SOFTWARE // BIGSHADOW LABS\n"
            "====================================================\n"
            "TrinityOX / SCS Citadel — v0.1.0 Beta Genesis\n"
            "Copyright (c) 2026 BigShadow Labs. Todos los derechos reservados.\n\n"
            "Este software se proporciona para fines de auditoría defensiva,\n"
            "monitoreo de infraestructura propia y educación en ciberseguridad.\n"
            "Queda prohibido su uso sobre sistemas sin autorización expresa."
        ),
    }

    def __init__(self, master, on_back=None, **kwargs):
        super().__init__(
            master,
            fg_color="#080a0e",
            corner_radius=12,
            border_width=1,
            border_color="#171b24",
            **kwargs,
        )
        self.on_back = on_back
        self.tab_btns = {}
        self.paneles = {}

        # 1. Cabecera
        head = ctk.CTkFrame(self, fg_color="transparent")
        head.pack(fill="x", padx=18, pady=(12, 6))

        ctk.CTkLabel(
            head,
            text="KERNEL // CENTRO DE CONTROL",
            font=ctk.CTkFont(family="JetBrains Mono", size=18, weight="bold"),
            text_color="#f8fafc",
            anchor="w",
        ).pack(side="left")

        if on_back:
            ctk.CTkButton(
                head,
                text="← Volver a Génesis",
                width=140,
                height=26,
                corner_radius=6,
                font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
                fg_color="#141822",
                hover_color="#1f2636",
                text_color="#cbd5e1",
                command=on_back,
            ).pack(side="right")

        # 2. Barra de Sub-pestañas tácticas
        nav = ctk.CTkFrame(self, fg_color="transparent")
        nav.pack(fill="x", padx=18, pady=(4, 10))

        for key, label, col in self.SECCIONES:
            btn = ctk.CTkButton(
                nav,
                text=label,
                width=125,
                height=30,
                corner_radius=7,
                font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
                fg_color="#0e1118",
                hover_color="#171c28",
                border_width=1,
                border_color="#1e2430",
                text_color="#94a3b8",
                command=lambda k=key: self.mostrar_seccion(k),
            )
            btn.pack(side="left", padx=(0, 8))
            self.tab_btns[key] = (btn, col)

        # 3. Contenedor dinámico de secciones
        self.content_area = ctk.CTkFrame(self, fg_color="transparent")
        self.content_area.pack(fill="both", expand=True, padx=18, pady=(0, 12))

        self.paneles["nucleo"] = self._build_nucleo()
        self.paneles["red_neural"] = self._build_red_neural()
        self.paneles["util_deck"] = self._build_util_deck()
        self.paneles["hardware"] = self._build_hardware()
        self.paneles["dossier"] = self._build_dossier()

        self.mostrar_seccion("nucleo")

    def mostrar_seccion(self, key: str):
        for k, (btn, col) in self.tab_btns.items():
            if k == key:
                btn.configure(border_color=col, text_color=col, fg_color="#131824")
            else:
                btn.configure(border_color="#1e2430", text_color="#94a3b8", fg_color="#0e1118")

        for k, panel in self.paneles.items():
            if k == key:
                panel.pack(fill="both", expand=True)
            else:
                panel.pack_forget()

    # ------------------------------------------------------------
    # 1. NÚCLEO (Audio, Alertas Sonoras y Feedback)
    # ------------------------------------------------------------
    def _build_nucleo(self):
        f = ctk.CTkFrame(self.content_area, fg_color="#0a0d12", corner_radius=10, border_width=1, border_color="#1a202c")
        ctk.CTkLabel(f, text="NÚCLEO // SÍNTESIS DE AUDIO Y ALERTAS",
                     font=ctk.CTkFont(family="JetBrains Mono", size=11, weight="bold"),
                     text_color="#38bdf8").pack(anchor="w", padx=16, pady=(14, 10))

        opciones = [
            ("Efectos de interfaz (Clicks, escáner y pulsos)", True),
            ("Alertas sonoras de contención (CypherX / Tor)", True),
            ("Confirmación acústica de arranque Cerberus", True),
            ("Modo silencioso nocturno (23:00 - 06:00)", False),
        ]
        for texto, activo in opciones:
            row = ctk.CTkFrame(f, fg_color="#0e1219", corner_radius=6, height=38)
            row.pack(fill="x", padx=16, pady=4)
            row.pack_propagate(False)
            ctk.CTkLabel(row, text=texto, font=ctk.CTkFont(family="JetBrains Mono", size=10),
                         text_color="#cbd5e1").pack(side="left", padx=12)
            sw = ctk.CTkSwitch(row, text="", progress_color="#38bdf8")
            if activo:
                sw.select()
            sw.pack(side="right", padx=12)
        return f

    # ------------------------------------------------------------
    # 2. RED NEURAL (Información de las 3 IAs)
    # ------------------------------------------------------------
    def _build_red_neural(self):
        f = ctk.CTkFrame(self.content_area, fg_color="transparent")
        f.grid_columnconfigure((0, 1, 2), weight=1, uniform="nn_cols")
        f.grid_rowconfigure(0, weight=1)

        ias = [
            ("PrimeNodeX [PNX]", "#00ff66", "TURNO: 06:00 - 11:59",
             "Arquitecto lógico y mentor táctico.\n\n• Especialidad: Diagnóstico de sistema, remediación guiada paso a paso y auditoría en solo lectura.\n• Directriz: Nunca ejecuta cambios destructivos sin explicar el comando."),
            ("XentinelX [XNX]", "#a855f7", "TURNO: 12:00 - 18:59",
             "Centinela de red e ingeniería social.\n\n• Especialidad: Detección de anomalías en procesos, análisis de enlaces sospechosos y vigilancia conductual.\n• Directriz: Lectura profunda de superficie y alertas preventivas."),
            ("CypherX [CPX]", "#ff2a2a", "TURNO: 19:00 - 05:59",
             "Guardián de perímetro y contención.\n\n• Especialidad: Bloqueo de tráfico .onion no autorizado, control de privilegios root y respuesta rápida.\n• Directriz: Cero tolerancia ante intrusiones o fugas OPSEC."),
        ]
        for col_idx, (titulo, col, turno, bio) in enumerate(ias):
            card = ctk.CTkFrame(f, fg_color="#0a0d12", corner_radius=10, border_width=1, border_color=col)
            card.grid(row=0, column=col_idx, padx=6, sticky="nsew")
            ctk.CTkLabel(card, text=titulo, font=ctk.CTkFont(family="JetBrains Mono", size=13, weight="bold"),
                         text_color=col).pack(pady=(14, 2))
            ctk.CTkLabel(card, text=turno, font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
                         text_color="#64748b").pack(pady=(0, 10))
            ctk.CTkLabel(card, text=bio, font=ctk.CTkFont(family="JetBrains Mono", size=10),
                         text_color="#cbd5e1", wraplength=240, justify="left").pack(padx=14, pady=4, anchor="w")
        return f

    # ------------------------------------------------------------
    # 3. UTIL_DECK (Terminal + Scripts de Auditoría y Laboratorio)
    # ------------------------------------------------------------
    def _build_util_deck(self):
        f = ctk.CTkFrame(self.content_area, fg_color="transparent")
        f.grid_columnconfigure(0, weight=55)
        f.grid_columnconfigure(1, weight=45)
        f.grid_rowconfigure(0, weight=1)

        # Izquierda: Terminal dedicada de utilidades
        term_box = ctk.CTkFrame(f, fg_color="#0a0d12", corner_radius=10, border_width=1, border_color="#1a202c")
        term_box.grid(row=0, column=0, padx=(0, 6), sticky="nsew")

        ctk.CTkLabel(term_box, text="TERMINAL DE UTIL_DECK // LABORATORIO",
                     font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
                     text_color="#00ff66").pack(anchor="w", padx=12, pady=(10, 4))

        self.util_term = ctk.CTkTextbox(term_box, fg_color="#06080c", text_color="#00ff66",
                                        font=ctk.CTkFont(family="JetBrains Mono", size=10))
        self.util_term.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.util_term.insert("end", "Terminal de utilidades lista. Selecciona un script de auditoría.\n")

        # Derecha: Scripts útiles de auditoría y laboratorio
        scripts_box = ctk.CTkScrollableFrame(f, fg_color="#0a0d12", corner_radius=10, border_width=1, border_color="#1a202c")
        scripts_box.grid(row=0, column=1, padx=(6, 0), sticky="nsew")

        scripts = [
            ("AUDIT ARCHIVES", "Revisa comprimidos viejos y marca los corruptos sin descomprimir.", "#00ff66"),
            ]
        scripts = [
            ("AUDIT ARCHIVES", "Revisa comprimidos viejos y marca los corruptos sin descomprimir.", "#00ff66"),
            ("FIND DUPLICATES", "Busca archivos repetidos y calcula cuánto espacio se liberaría.", "#38bdf8"),
            ("PORT & SOCKET MAP", "Lista puertos abiertos y procesos asociados en modo solo lectura.", "#a855f7"),
            ("HASH INTEGRITY LAB", "Genera firmas SHA-256 de directorios críticos para detectar cambios.", "#f59e0b"),
        ]
        for titulo, desc, col in scripts:
            card = ctk.CTkFrame(scripts_box, fg_color="#0e1219", corner_radius=8, border_width=1, border_color="#1c2330")
            card.pack(fill="x", padx=8, pady=5)
            ctk.CTkLabel(
                card, text=titulo,
                font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
                text_color=col, anchor="w"
            ).pack(fill="x", padx=10, pady=(8, 2))
            ctk.CTkLabel(
                card, text=desc,
                font=ctk.CTkFont(family="JetBrains Mono", size=9),
                text_color="#94a3b8", wraplength=280, justify="left", anchor="w"
            ).pack(fill="x", padx=10, pady=(0, 6))
            ctk.CTkButton(
                card, text="Ejecutar auditoría", height=26, corner_radius=5,
                font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
                fg_color="#141a24", hover_color="#1f2938", border_width=1, border_color=col, text_color=col,
                command=lambda t=titulo: self.util_term.insert("end", f"\n> [RUNNING] {t}...\n"),
            ).pack(fill="x", padx=10, pady=(0, 8))
        return f

    # ------------------------------------------------------------
    # 4. HARDWARE (Telemetría del equipo + Visor de Logs)
    # ------------------------------------------------------------
    def _build_hardware(self):
        f = ctk.CTkFrame(self.content_area, fg_color="#0a0d12", corner_radius=10, border_width=1, border_color="#1a202c")
        ctk.CTkLabel(
            f, text="HARDWARE // TELEMETRÍA Y REGISTROS DEL SISTEMA",
            font=ctk.CTkFont(family="JetBrains Mono", size=11, weight="bold"),
            text_color="#f59e0b"
        ).pack(anchor="w", padx=16, pady=(12, 6))

        logs_box = ctk.CTkTextbox(
            f, fg_color="#06080c", text_color="#cbd5e1",
            font=ctk.CTkFont(family="JetBrains Mono", size=10)
        )
        logs_box.pack(fill="both", expand=True, padx=16, pady=(4, 14))
        logs_box.insert("end", "[SYS_LOG] Host: Debian GNU/Linux · Entorno: XFCE · Polkit: Activo\n")
        logs_box.insert("end", "[NET_LOG] Interfaz primaria: wlan0 · Sensor .onion: Vigilando\n")
        logs_box.insert("end", "[SEC_LOG] Sin escaladas de privilegios no autorizadas en esta sesión.\n")
        logs_box.configure(state="disabled")
        return f

    # ------------------------------------------------------------
    # 5. DOSSIER (Info Desarrollador, Contacto y Visor Legal Solo Lectura)
    # ------------------------------------------------------------
    def _build_dossier(self):
        f = ctk.CTkFrame(self.content_area, fg_color="transparent")
        f.grid_columnconfigure(0, weight=42)
        f.grid_columnconfigure(1, weight=58)
        f.grid_rowconfigure(0, weight=1)

        # Izquierda: Ficha del Desarrollador y Enlaces
        dev_card = ctk.CTkFrame(f, fg_color="#0a0d12", corner_radius=10, border_width=1, border_color="#1a202c")
        dev_card.grid(row=0, column=0, padx=(0, 6), sticky="nsew")

        ctk.CTkLabel(
            dev_card, text="BIGSHADOW LABS // DOSSIER",
            font=ctk.CTkFont(family="JetBrains Mono", size=12, weight="bold"),
            text_color="#00ff66"
        ).pack(anchor="w", padx=14, pady=(14, 4))

        ctk.CTkLabel(
            dev_card,
            text="Desarrollado por BigShadow Labs.\nSuite defensiva y entorno interactivo de ciberseguridad impulsado por TrinityOX.",
            font=ctk.CTkFont(family="JetBrains Mono", size=10),
            text_color="#cbd5e1", wraplength=280, justify="left", anchor="w"
        ).pack(fill="x", padx=14, pady=(4, 12))

        enlaces = [
            ("Portal Web Oficial", "https://pages.dev"),
            ("Canal de Contacto / GitHub", "https://github.com"),
        ]
        for lbl, url in enlaces:
            ctk.CTkButton(
                dev_card, text=f"↗ {lbl}", height=28, corner_radius=6,
                font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
                fg_color="#121722", hover_color="#1c2436", text_color="#38bdf8",
                command=lambda u=url: webbrowser.open(u),
            ).pack(fill="x", padx=14, pady=4)

        ctk.CTkFrame(dev_card, height=1, fg_color="#1a202c").pack(fill="x", padx=14, pady=12)

        ctk.CTkButton(
            dev_card, text="📄 Leer Aviso de Privacidad", height=28, corner_radius=6,
            font=ctk.CTkFont(family="JetBrains Mono", size=10),
            fg_color="#10141d", hover_color="#1a2130", text_color="#e2e8f0",
            command=lambda: self._cargar_documento("privacidad"),
        ).pack(fill="x", padx=14, pady=4)

        ctk.CTkButton(
            dev_card, text="⚖ Leer Licencia de Software", height=28, corner_radius=6,
            font=ctk.CTkFont(family="JetBrains Mono", size=10),
            fg_color="#10141d", hover_color="#1a2130", text_color="#e2e8f0",
            command=lambda: self._cargar_documento("licencia"),
        ).pack(fill="x", padx=14, pady=4)

        # Derecha: Visor Interno de Solo Lectura
        doc_card = ctk.CTkFrame(f, fg_color="#0a0d12", corner_radius=10, border_width=1, border_color="#1a202c")
        doc_card.grid(row=0, column=1, padx=(6, 0), sticky="nsew")

        ctk.CTkLabel(
            doc_card, text="VISOR DE DOCUMENTACIÓN // SOLO LECTURA",
            font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
            text_color="#64748b"
        ).pack(anchor="w", padx=14, pady=(12, 4))

        self.doc_viewer = ctk.CTkTextbox(
            doc_card, fg_color="#06080c", text_color="#cbd5e1",
            font=ctk.CTkFont(family="JetBrains Mono", size=10), wrap="word"
        )
        self.doc_viewer.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        self._cargar_documento("privacidad")
        return f

    def _cargar_documento(self, clave: str):
        self.doc_viewer.configure(state="normal")
        self.doc_viewer.delete("1.0", "end")
        self.doc_viewer.insert("1.0", self.TEXTOS_LEGALES.get(clave, ""))
        self.doc_viewer.configure(state="disabled")



