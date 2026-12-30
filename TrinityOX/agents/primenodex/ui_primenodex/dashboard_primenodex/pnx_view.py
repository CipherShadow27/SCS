"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     pnx_view.py
@Description:Vista Modular para funciones de PrimeNodeX.
============================================================
"""

import customtkinter as ctk

import sys
from pathlib import Path
AGENT_ROOT = Path(__file__).resolve().parent.parent
AGENT_NAME = AGENT_ROOT.name

TRINITY_ROOT = AGENT_ROOT.parent.parent if AGENT_ROOT.parent.name == "agents" else AGENT_ROOT.parent
SHARED_DIR = TRINITY_ROOT / "shared"

from ui.widgets.chat.chat_overlay import UnifiedFloatingDeck


class PrimeNodeXView(ctk.CTkFrame):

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
            text=f"{cfg['PrimeNodeX']} [{cfg['pnx']}]",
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
            t_head, text=f"● {cfg['pnx']}_CORE // TERMINAL",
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
            plan_card, fg_color="#06080c", text_color="#cbd5e1",
            font=ctk.CTkFont(family="JetBrains Mono", size=10),
            border_width=1, border_color="#162b1e", wrap="word"
        )
        self.plan_box.pack(fill="both", expand=True, padx=8, pady=(2, 6))
        self.plan_box.insert("end", "▶ PASO 1\nEn orden: sin hallazgos críticos que requieran remediación. PrimeNodeX contigo.\n")
        self.plan_box.configure(state="disabled")

        p_btns = ctk.CTkFrame(plan_card, fg_color="transparent")
        p_btns.pack(fill="x", padx=8, pady=(0, 8))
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

        ctk.CTkLabel(
            chat_card, text=f"{cfg['PrimeNodeX']}-Deck  ·  ENLACE CIFRADO",
            font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
            text_color=col, anchor="w"
        ).pack(fill="x", padx=10, pady=(6, 2))

        self.agent_chat = ctk.CTkTextbox(
            chat_card, fg_color="#06080c", text_color="#e2e8f0",
            font=ctk.CTkFont(family="JetBrains Mono", size=10),
            border_width=1, border_color=col, wrap="word"
        )
        self.agent_chat.pack(fill="both", expand=True, padx=8, pady=(2, 6))

        # Fila de input (aquí aparecerá el botón minimizado con imagen de PNX a la izquierda)
        self.input_row = ctk.CTkFrame(chat_card, fg_color="transparent")
        self.input_row.pack(fill="x", padx=8, pady=(0, 8))

        self.main_entry = ctk.CTkEntry(
            self.input_row, height=30, placeholder_text="Enlace cifrado...",
            fg_color="#0d1017", border_color="#232936",
            font=ctk.CTkFont(family="JetBrains Mono", size=10)
        )
        self.main_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))

        ctk.CTkButton(
            self.input_row, text=cfg["btn"], width=105, height=30, corner_radius=5,
            font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
            fg_color=col, text_color="#041008" if agente_key == "pnx" else "#ffffff",
        ).pack(side="right")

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

        # 3. Instancia del Chat Flotante Unificado (vinculado a self.input_row para minimizarse ahí)
        self.floating_deck = UnifiedFloatingDeck(
            self,
            agente="PrimeNodeX",
            pnx_avatar_img=pnx_avatar_img,
            dock_entry_parent=self.input_row,
        )

    def _abrir_explicacion_pnx(self):
        """Abre el flotante de PNX a la izquierda con carga Cerberus si lee historial."""
        self.floating_deck.set_agente("PrimeNodeX")
        self.floating_deck.abrir(side="left", con_carga_historial=True)
        # Simula fin de lectura de historial tras 1.2s
        self.after(1200, lambda: (
            self.floating_deck.mostrar_carga_interna(False),
            self.floating_deck.agregar_mensaje(
                "PrimeNodeX",
                "Analicé la salida de la terminal: todo está en orden y sin procesos anómalos. Si quieres que desglose algún comando, dime cuál."
            )
        ))
