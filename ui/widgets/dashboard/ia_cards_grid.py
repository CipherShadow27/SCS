from pathlib import Path
import customtkinter as ctk

class TrinityCardsGrid(ctk.CTkFrame):
    """Fila simétrica de las 3 tarjetas de IA para la vista principal Génesis."""

    CONFIG_IAS = [
        {
            "key": "pnx",
            "nombre": "PrimeNodeX",
            "color": "#00ff66",
            "bg_activo": "#07140d",
            "desc": "Lógica, líder y arquitecto\nContacto directo · siempre deja un plan",
            "estado_on": "● AL MANDO // MODO MENTOR",
            "sub_on": "PROTEGIENDO · SIN FILTROS",
            "estados_off": {
                "XentinelX": "FUERA DE LÍNEA // NOS VEMOS MAÑANA",
                "CypherX": "OFFLINE // STANDBY",
            },
            "btn_texto": "Analizar la tostadora",
            "dock_hint": "▶ ENTRAR DESDE EL DOCK · PNX",
        },
        {
            "key": "xnx",
            "nombre": "XentinelX",
            "color": "#a855f7",
            "bg_activo": "#11091c",
            "desc": "Visión y centinela\nVigilancia · ingeniería social",
            "estado_on": "● OBSERVÁNDOTE // LECTURA PROFUNDA",
            "sub_on": "BUSCANDO INFILTRADOS · ¿OCULTAS ALGO?",
            "estados_off": {
                "PrimeNodeX": "DESCANSANDO // TURNO VESPERTINO",
                "CypherX": "OFFLINE // STANDBY",
            },
            "btn_texto": "Veamos qué secretos ocultas",
            "dock_hint": "▶ ENTRAR DESDE EL DOCK · XNX",
        },
        {
            "key": "cpx",
            "nombre": "CypherX",
            "color": "#ff2a2a",
            "bg_activo": "#170709",
            "desc": "Defensa y guardián\nRespuesta inmediata ante riesgo alto",
            "estado_on": "● EN GUARDIA // PERÍMETRO SELLADO",
            "sub_on": "EJECUCIÓN AUTÓNOMA · CERO TOLERANCIA",
            "estados_off": {
                "PrimeNodeX": "EN CUARTEL // GUARDIA NOCTURNA",
                "XentinelX": "EN ACECHO // DEMASIADO SERIO AÚN",
            },
            "btn_texto": "Activar Protocolo BSL",
            "dock_hint": "▶ ENTRAR DESDE EL DOCK · CPX",
        },
    ]

    def __init__(self, master, turno="PrimeNodeX", imagenes: dict = None,
                 on_action=None, on_open_module=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.imagenes = imagenes or {}
        if not self.imagenes:
            try:
                from PIL import Image
                import customtkinter as _ctk
                _r = Path(__file__).resolve().parents[3] / "assets/images/trinityox"
                for _k, _f in (("pnx","pnx/main_pnx.png"),("xnx","xnx/main_xnx.png"),("cpx","cpx/main_cpx.png"),("pnx_bnr","pnx/bnr_pnx.png"),("xnx_bnr","xnx/bnr_xnx.png"),("cpx_bnr","cpx/bnr_cpx.png")):
                    self.imagenes[_k] = _ctk.CTkImage(Image.open(_r/_f), size=(78,78))
            except Exception:
                pass
        self.on_action = on_action
        self.on_open_module = on_open_module
        self.cards = {}

        # 3 columnas estrictamente iguales
        self.grid_columnconfigure((0, 1, 2), weight=1, uniform="ia_cards")
        self.grid_rowconfigure(0, weight=1)

        for col_idx, cfg in enumerate(self.CONFIG_IAS):
            k = cfg["key"]
            card = ctk.CTkFrame(
                self,
                fg_color="#0a0c10",
                corner_radius=12,
                border_width=1,
                border_color="#1c222d",
            )
            card.grid(row=0, column=col_idx, padx=8, pady=4, sticky="nsew")

            # Avatar / Icono superior
            avatar_lbl = ctk.CTkLabel(
                card,
                text="",
                image=self.imagenes.get(k),
                width=78,
                height=78,
            )
            avatar_lbl.pack(pady=(14, 6))
            _pulsos = {}
            try:
                from ui.widgets.efectos.scs_fx_phantom import NeuralVoicePulse, IrisOpticalScanner, SynapticGridPulse
                _clase = {"pnx": NeuralVoicePulse, "xnx": IrisOpticalScanner, "cpx": SynapticGridPulse}[k]
                _pulso = _clase(card, width=150, height=34, color=cfg["color"], activo=False)
                _pulsos[k] = _pulso
            except Exception:
                _pulso = None

            # Nombre de la IA
            ctk.CTkLabel(
                card,
                text=cfg["nombre"],
                font=ctk.CTkFont(family="JetBrains Mono", size=15, weight="bold"),
                text_color=cfg["color"],
            ).pack()

            # Descripción de rol
            ctk.CTkLabel(
                card,
                text=cfg["desc"],
                font=ctk.CTkFont(family="JetBrains Mono", size=9),
                text_color="#94a3b8",
                justify="center",
            ).pack(pady=(4, 8))

            # Estado principal de guardia / espera
            estado_lbl = ctk.CTkLabel(
                card,
                text="",
                font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
                text_color="#64748b",
            )
            estado_lbl.pack(pady=(0, 2))

            # Sub-estado (visible cuando está activa)
            sub_lbl = ctk.CTkLabel(
                card,
                text="",
                font=ctk.CTkFont(family="JetBrains Mono", size=8),
                text_color="#64748b",
            )
            sub_lbl.pack(pady=(0, 8))

            # Botón de acción directa (para las dos que no tienen abierto el Deck o según tu lógica)
            action_btn = ctk.CTkButton(
                card,
                text=cfg["btn_texto"],
                height=32,
                corner_radius=6,
                font=ctk.CTkFont(family="JetBrains Mono", size=11, weight="bold"),
                fg_color=cfg["color"],
                text_color="#041008" if k == "pnx" else "#ffffff",
                command=lambda key=k: self.on_action(key) if self.on_action else None,
            )
            action_btn.pack(fill="x", padx=22, pady=(2, 8))

            # Pie de acceso rápido al módulo
            dock_lbl = ctk.CTkLabel(
                card,
                text=cfg["dock_hint"],
                font=ctk.CTkFont(family="JetBrains Mono", size=8, weight="bold"),
                text_color="#475569",
                cursor="hand2",
            )
            # sin texto dock
            dock_lbl.bind("<Button-1>", lambda e, key=k: self.on_open_module(key) if self.on_open_module else None)

            self.cards[k] = {
                "frame": card,
                "cfg": cfg,
                "estado": estado_lbl,
                "sub": sub_lbl,
                "btn": action_btn,
                "dock": dock_lbl, "avatar": avatar_lbl, "pulso": _pulso,
            }

        self.set_turno(turno)

    def set_turno(self, ia_turno: str):
        for k, item in self.cards.items():
            cfg = item["cfg"]
            activo = (cfg["nombre"] == ia_turno)
            if activo:
                item["frame"].configure(border_color=cfg["color"], border_width=2, fg_color=cfg["bg_activo"])
                item["estado"].configure(text=cfg["estado_on"], text_color=cfg["color"])
                item["sub"].configure(text=cfg["sub_on"], text_color="#cbd5e1")
                item["dock"].configure(text_color=cfg["color"])
                item["avatar"].pack_forget()
                if item.get("pulso") is not None:
                    item["pulso"].pack(pady=(14, 6))
                    item["pulso"].set_state(cfg["color"], True)
                item["btn"].pack_forget()
            else:
                off_txt = cfg["estados_off"].get(ia_turno, "EN ESPERA")
                item["frame"].configure(border_color="#1c222d", border_width=1, fg_color="#0a0c10")
                item["estado"].configure(text=off_txt, text_color="#64748b")
                item["sub"].configure(text="", text_color="#475569")
                item["dock"].configure(text_color="#475569")
                if item.get("pulso") is not None:
                    item["pulso"].set_state(cfg["color"], False)
                    item["pulso"].pack_forget()
                item["avatar"].configure(image=self.imagenes.get(k))
                item["avatar"].pack(pady=(14, 6), before=item["estado"])
                item["btn"].pack(fill="x", padx=22, pady=(2, 8))