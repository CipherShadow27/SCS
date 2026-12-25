"""
============================================================
 BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
 Module:  CypherX Engine
 Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
 @Author:     CypherWolf
 @Module:    cerberus_keygen_scs .py
 @Description:   Pantalla independiente para validar 
CerberusGate + MarcoPantallaTactica
 ============================================================
"""

import datetime
import customtkinter as ctk
 from ui.widgets.efectos.marco_pantalla import MarcoPantallaTactica, MarcoPantallaHUD
from ui.widgets.entradas.cerberus_gate_scs import CerberusGateFrame
from core.sistema.config_turnos import TURNOS
from core.sistema.wolf_assets import WolfAssetManager
from core.ia.cpx_kernel_scs import CypherKernel
from ui.widgets.entradas.glyphs_scs import forjar_glifo


def detectar_turno_actual() -> str:
    hora = datetime.datetime.now().hour
    if 6 <= hora < 14:
        return "MATUTINO"
    elif 14 <= hora < 22:
        return "VESPERTINO"
    return "NOCTURNO"


class ValidacionCerberusApp(ctk.CTk):
    """Pantalla independiente para validar CerberusGate + MarcoPantallaTactica."""

    def __init__(self, assets_dir: str = "assets"):
        super().__init__()
        self.title("BigShadow Labs // TrinityOX — Validación CerberusGate")
        self.geometry("1280x740")
        self.minsize(1120, 680)
        self.configure(fg_color="#070709")

        self.turno_actual = detectar_turno_actual()
        self.paleta_turno = TURNOS[self.turno_actual]
        self.color_activo = self.paleta_turno["color"]

        self.tiempo_inactividad = 300
        self.timer_inactividad = None
        self.perimetro_abierto = False
        self.kernel_auditoria = CypherKernel()

        # Gestor de lobos y emblemas
        self.wolf_manager = WolfAssetManager(assets_dir=assets_dir, bg_color="#070709")
        self.ico_pie_1 = self.wolf_manager.obtener_lobo("PrimeNodeX", size=(20, 20))
        self.ico_pie_2 = self.wolf_manager.obtener_lobo("XentinelX", size=(20, 20))
        self.ico_pie_3 = self.wolf_manager.obtener_lobo("CypherX", size=(20, 20))

        self.bind_all("<Key>", self._reiniciar_vigilancia)
        self.bind_all("<Motion>", self._reiniciar_vigilancia)
        self.bind_all("<Button>", self._reiniciar_vigilancia)

        self.construir_vista_login()

    def _limpiar(self):
        if hasattr(self, "hud_leds") and self.hud_leds:
            self.hud_leds.detener()
        for widget in self.winfo_children():
            widget.destroy()

    def construir_vista_login(self, alerta_motivo: str = None):
        self.perimetro_abierto = False
        if self.timer_inactividad:
            self.after_cancel(self.timer_inactividad)
            self.timer_inactividad = None

        self._limpiar()

        # 1. Lienzo base con tu MarcoPantallaTactica (cortes diagonales + scanline + BSL_MONITOR)
        self.marco_tactico = MarcoPantallaTactica(self, turno=self.turno_actual)
        self.marco_tactico.pack(fill="both", expand=True)

        # 2. Superponer los 4 esquineros con LED rotativo (SYS, SEC, NET, PWR)
        self.hud_leds = MarcoPantallaHUD(
            self.marco_tactico, color_turno=self.color_activo, bg_color="#070709"
        )

        # Reloj digital en la esquina superior derecha dentro del marco
        self.lbl_reloj = ctk.CTkLabel(
            self.marco_tactico, text="", font=("Consolas", 11, "bold"),
            fg_color="#070709", text_color="#6B7280"
        )
        self.lbl_reloj.place(relx=1.0, rely=0.0, x=-115, y=28, anchor="ne")
        self._tick_reloj()

        # 3. Contenedor central de 3 columnas dentro del marco táctico
        grid_wrap = ctk.CTkFrame(self.marco_tactico, fg_color="#070709")
        grid_wrap.place(relx=0.5, rely=0.5, relwidth=0.90, relheight=0.82, anchor="center")

        grid_wrap.grid_columnconfigure(0, weight=1, uniform="col")
        grid_wrap.grid_columnconfigure(1, weight=1, uniform="col")
        grid_wrap.grid_columnconfigure(2, weight=1, uniform="col")
        grid_wrap.grid_rowconfigure(0, weight=1)

        self._columna_izquierda(grid_wrap)
        self._columna_central(grid_wrap, alerta_motivo)
        self._columna_derecha(grid_wrap)

        # Mensajes iniciales en terminal
        self.log_terminal("CypherX", "Perímetro sellado. Tres fauces en guardia.")
        self.log_terminal("PrimeNodeX", f"Turno {self.turno_actual} activo. Arquitectura lista.")
        self.log_terminal("XentinelX", "Vigilando vectores de acceso e ingeniería social.")
        if alerta_motivo:
            self.log_terminal("CypherX", f"ALERTA: {alerta_motivo}")

    def _columna_izquierda(self, parent):
        col = ctk.CTkFrame(parent, fg_color="#070709")
        col.grid(row=0, column=0, sticky="nsew", padx=(10, 16))

        logo_bsl = self.wolf_manager.obtener_emblema_bsl("logo_bsl.png", size=(76, 76))
        if logo_bsl:
            ctk.CTkLabel(col, text="", image=logo_bsl).pack(pady=(20, 8))

        ctk.CTkLabel(
            col, text="BIGSHADOW LABS", font=("Arial", 16, "bold"), text_color="#ffffff"
        ).pack()
        ctk.CTkLabel(
            col, text="TRINITYOX // EN VIVO", font=("Consolas", 9, "bold"), text_color=self.color_activo
        ).pack(pady=(2, 14))

        # Terminal estilo UNIX
        term_box = ctk.CTkFrame(
            col, fg_color="#0B0C10", border_width=1, border_color="#1F2937", corner_radius=10
        )
        term_box.pack(fill="both", expand=True, pady=(0, 20))

        term_bar = ctk.CTkFrame(term_box, height=28, fg_color="#0E1016", corner_radius=8)
        term_bar.pack(fill="x", padx=2, pady=2)

        ctk.CTkLabel(term_bar, text="● ● ●", font=("Arial", 11), text_color=self.color_activo).pack(side="left", padx=(10, 8))
        ctk.CTkLabel(term_bar, text="trinityox@bsl:~", font=("Consolas", 10), text_color="#64748B").pack(side="left")
        ctk.CTkLabel(term_bar, text="● LIVE", font=("Consolas", 9, "bold"), text_color=self.color_activo).pack(side="right", padx=10)

        self.terminal_txt = ctk.CTkTextbox(
            term_box, fg_color="#0B0C10", text_color="#CBD5E1",
            font=("Consolas", 11), border_width=0, wrap="word", state="disabled"
        )
        self.terminal_txt.pack(fill="both", expand=True, padx=10, pady=(6, 4))

        self.terminal_txt.tag_config("hora", foreground="#64748B")
        self.terminal_txt.tag_config("PrimeNodeX", foreground="#00ff00")
        self.terminal_txt.tag_config("XentinelX", foreground="#c86bff")
        self.terminal_txt.tag_config("CypherX", foreground="#ff3b30")

        ctk.CTkLabel(
            term_box, text="> ...", font=("Consolas", 10), text_color="#475569", anchor="w"
        ).pack(fill="x", padx=12, pady=(0, 8))

    def _columna_central(self, parent, alerta_motivo: str):
        col = ctk.CTkFrame(parent, fg_color="#070709")
        col.grid(row=0, column=1, sticky="nsew", padx=8)

        wrap = ctk.CTkFrame(col, fg_color="#070709")
        wrap.pack(expand=True, fill="x")

        self.cerberus_gate = CerberusGateFrame(
            master=wrap,
            al_autenticar=self.mostrar_pantalla_validacion_exitosa,
            callback_log_ui=self.log_terminal
        )
        self.cerberus_gate.pack(fill="x", pady=(6, 10))

        # Sincronizar subtítulo con el turno real de config_turnos.py
        agente_guardia = self.paleta_turno["agente"].upper()
        self.cerberus_gate.lbl_subtitulo.configure(
            text=alerta_motivo if alerta_motivo else f"TURNO {self.turno_actual} · {agente_guardia} EN GUARDIA",
            text_color=self.color_activo
        )

        # Iconos inferiores de las 3 cabezas
        icon_bar = ctk.CTkFrame(wrap, fg_color="#070709")
        icon_bar.pack(pady=(2, 4))
        ctk.CTkLabel(icon_bar, text="[", font=("Consolas", 14), text_color="#475569").pack(side="left", padx=6)
        for ico in (self.ico_pie_1, self.ico_pie_2, self.ico_pie_3):
            if ico:
                ctk.CTkLabel(icon_bar, text="", image=ico).pack(side="left", padx=8)
        ctk.CTkLabel(icon_bar, text="]", font=("Consolas", 14), text_color="#475569").pack(side="left", padx=6)

    def _columna_derecha(self, parent):
        col = ctk.CTkFrame(parent, fg_color="#070709")
        col.grid(row=0, column=2, sticky="nsew", padx=(16, 10))

        wrap = ctk.CTkFrame(col, fg_color="#070709")
        wrap.pack(expand=True)

        ctk.CTkLabel(wrap, text="TRINITYOX", font=("Arial", 16, "bold"), text_color="#ffffff").pack(pady=(0, 2))
        ctk.CTkLabel(wrap, text="Una sola mente, tres formas.", font=("Consolas", 10), text_color="#64748B").pack(pady=(0, 18))

        self.tarjetas_agentes = {}
        agentes = [
            ("PrimeNodeX", "#00ff00", "Lógica, líder y arquitecto.\nContacto directo; siempre deja un plan."),
            ("XentinelX", "#c86bff", "Visión y centinela.\nVigilancia e ingeniería social."),
            ("CypherX", "#ff3b30", "Defensa y guardián.\nRespuesta inmediata ante riesgo alto.")
        ]

        for nombre, color, desc in agentes:
            card = ctk.CTkFrame(wrap, fg_color="#070709", corner_radius=8)
            card.pack(pady=10, padx=10)

            img_lobo = self.wolf_manager.obtener_lobo(nombre, size=(48, 48))
            if img_lobo:
                ctk.CTkLabel(card, text="", image=img_lobo).pack(pady=(4, 2))

            ctk.CTkLabel(card, text=nombre, font=("Arial", 12, "bold"), text_color=color).pack()
            ctk.CTkLabel(card, text=desc, font=("Consolas", 10), text_color="#94a3b8", justify="center").pack(pady=(2, 4))
            self.tarjetas_agentes[nombre] = card

        if hasattr(self, "lbl_reloj") and self.lbl_reloj.winfo_exists():
            self.lbl_reloj.configure(text=datetime.datetime.now().strftime("%H:%M:%S"))
            self.after(1000, self._tick_reloj)

    def mostrar_pantalla_validacion_exitosa(self):
        """Vista temporal de prueba para confirmar que el login abrió el perímetro."""
        self.perimetro_abierto = True
        self._limpiar()

        marco = MarcoPantallaTactica(self, turno=self.turno_actual)
        marco.pack(fill="both", expand=True)
        self.hud_leds = MarcoPantallaHUD(marco, color_turno="#10b981", bg_color="#070709")

        panel = ctk.CTkFrame(marco, fg_color="#0C0D12", border_width=2, border_color="#10b981", corner_radius=10)
        panel.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            panel, text="✓ PERÍMETRO CERBERUS ABIERTO", font=("Consolas", 18, "bold"), text_color="#10b981"
        ).pack(padx=40, pady=(30, 10))
        ctk.CTkLabel(
            panel, text="Listo para enrutar a CerberusLoader / PNX / XNX / CPX.",
            font=("Consolas", 11), text_color="#94a3b8"
        ).pack(padx=40, pady=(0, 20))

        ctk.CTkButton(
            panel, text="[ PROBAR BLOQUEO MANUAL ]", fg_color="#2A0A10", hover_color="#e61938",
            border_width=1, border_color="#e61938", text_color="#ffffff", font=("Consolas", 11, "bold"),
            command=lambda: self.construir_vista_login(alerta_motivo="PERÍMETRO SELLADO MANUALMENTE")
        ).pack(pady=(0, 30))

        self._reiniciar_vigilancia()

    def _reiniciar_vigilancia(self, event=None):
        if not self.perimetro_abierto:
            return
        if self.timer_inactividad:
            self.after_cancel(self.timer_inactividad)
        self.timer_inactividad = self.after(
            self.tiempo_inactividad * 1000,
            lambda: self.construir_vista_login(alerta_motivo="SESIÓN EXPIRADA · INACTIVIDAD")
        )


