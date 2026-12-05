"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.1.0 Alpha "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     dashboard.py
@Description: configuracion gral
============================================================
"""
import customtkinter as ctk
from core.theme_manager import ThemeManager
from core.tip_manager import TipManager

class DashboardFrame(ctk.CTkFrame):
    def __init__(self, master, show_frame_callback=None,on_logout=None,on_exit=None):
        self.on_logout=on_logout
        self.on_exit=on_exit
        # Fondo principal (el negro profundo del JSON)
        super().__init__(master, 
                         fg_color=ThemeManager.get_color("bg_primary"), 
                         border_width=0,    # CERO borde
                         corner_radius=0)   # CERO redondeo
        
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # 1. SIDEBAR
        self.sidebar = ctk.CTkFrame(self, 
                                    width=ThemeManager.get_layout("sidebar_width"), 
                                    corner_radius=0, 
                                    fg_color="transparent", # Transparente para que fluya
                                    border_width=0)         # CERO borde
        self.sidebar.grid(row=0, column=0, rowspan=3, sticky="nsew")

        # Botones (Solo los botones llevan el borde fino)
        for ia_key in ["primenodex", "xentinelx", "cypherx"]:
            profile = ThemeManager.get_ai_profile(ia_key)
            btn = ctk.CTkButton(self.sidebar, text=ia_key[:3].upper(), 
                                width=50, height=50, 
                                fg_color="transparent",
                                border_width=1,             # Único lugar donde permitimos borde
                                border_color=profile["primary"],
                                text_color=profile["primary"],
                                corner_radius=0,
                                command=lambda k=ia_key: self.select_ia(k))
            btn.pack(pady=20)

        # 2. STATUS BAR
        self.status_bar = ctk.CTkFrame(self, height=40, 
                                       fg_color="transparent", 
                                       border_width=0)      # CERO borde
        self.status_bar.grid(row=0, column=1, sticky="ew", padx=10, pady=5)
        self.status_lbl = ctk.CTkLabel(self.status_bar, text="ESTADO: SISTEMA SEGURO | RED: ACTIVA", 
                                       text_color=ThemeManager.get_status_color("alert"))
        self.status_lbl.pack(side="left", padx=20)

        # 3 BOTONES DE SESION 
        self.btn_logout = ctk.CTkButton(
        self.status_bar,
        text="← LOGOUT",
        width=90, height=28,
        fg_color="transparent",
        border_width=1,
        border_color=ThemeManager.get_color("text_main"),
        text_color=ThemeManager.get_color("text_main"),
        command=lambda: self.on_logout() if self.on_logout else None
    )
        self.btn_logout.pack(side="right", padx=5)
        self.btn_salir = ctk.CTkButton(
        self.status_bar,
        text="✕ EXIT",
        width=80, height=28,
        fg_color="transparent",
        border_width=1,
        border_color="#ff0033",  # mismo rojo de tu CypherX
        text_color="#ff0033",
        command=lambda: self.on_exit() if self.on_exit else None
    )
        self.btn_salir.pack(side="right", padx=5)

        # 4. CORE PANEL
        self.main_panel = ctk.CTkFrame(self, fg_color="transparent")
        self.main_panel.grid(row=1, column=1, sticky="nsew", padx=10, pady=10)
        self.main_label = ctk.CTkLabel(self.main_panel, text="SELECCIONAR MÓDULO PARA INICIALIZAR", 
                                       font=ThemeManager.get_font("font_terminal"))
        self.main_label.pack(expand=True)

        # 5. TIPS BAR
        self.tips_bar = ctk.CTkFrame(self, height=ThemeManager.get_layout("footer_height"), 
                                     fg_color=ThemeManager.get_color("bg_secondary"),
                                     border_width=0)        # CERO borde
        self.tips_bar.grid(row=2, column=1, sticky="ew", padx=10, pady=5)
        
        initial_tip = TipManager.get_random_tip()
        self.tips_lbl = ctk.CTkLabel(self.tips_bar, text=f"TIP: {initial_tip}", 
                                     font=ThemeManager.get_font("font_terminal"))
        self.tips_lbl.pack(side="left", padx=10)

    def apply_hud_style(self, button):
        """Helper para estilo HUD (puedes moverlo a ThemeManager)"""
        button.configure(
            fg_color="transparent",
            border_width=1,
            border_color=ThemeManager.get_color("text_main"),
            text_color=ThemeManager.get_color("text_main")
        )

    def select_ia(self, ia_key):
        profile = ThemeManager.get_ai_profile(ia_key)
        self.main_label.configure(text=f"INTERFACE: {profile['name'].upper()} ACTIVATED", 
                                  text_color=profile["primary"])
        
        new_tip = TipManager.get_random_tip()
        self.tips_lbl.configure(text=f"TIP: {new_tip}")