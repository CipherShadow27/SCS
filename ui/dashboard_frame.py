"""
BIGSHADOW LABS | Shadow Core Security
CypherX Engine 0.1.0 Alpha "Genesis"
Author: CypherWolf

@Module: dashboard_frame.py
@Description: Dashboard principal, una sola pantalla.
    Reemplaza ui/dashboard_frame.py en el repo SCS.

    Cambios respecto al archivo original:
    - Sin ventanas emergentes: Configuración ya no abre un
      CTkToplevel, se muestra como un panel dentro del área
      principal, como en la web.
    - TRINITY ya no reutiliza el frame de CPX: tiene su propio
      panel de resumen con los 3 módulos.
    - Los frames de cada IA se reutilizan (no se destruyen y
      recrean cada vez), como en la web.
    - La barra lateral usa el ancho de themes.json cuando
      existe, si no 180.
    - Imports opcionales con try/except, para que un módulo
      que falte no tumbe toda la app.

    CORREGIDO (v2, 2026-12-04): core/app.py llama al dashboard
    con on_logout=... y on_exit=... . La v1 no los aceptaba y
    se los pasaba a CTkFrame, que los rechazaba con ValueError
    y dejaba la ventana en blanco sin botones. Ahora se aceptan
    como parámetros propios y Salir/EXIT los usan.
"""

import customtkinter as ctk

try:
    from ui.screens.pnx import PrimeNodeXFrame
except Exception:
    PrimeNodeXFrame = None
try:
    from ui.screens.xnx import XentinelXFrame
except Exception:
    XentinelXFrame = None
try:
    from ui.screens.cpx import CypherXFrame
except Exception:
    CypherXFrame = None

try:
    from core.theme_manager import ThemeManager
except Exception:
    ThemeManager = None

try:
    from core.phrases_manager import PhraseManager
except Exception:
    PhraseManager = None

try:
    from core.tip_manager import get_random_tip
except Exception:
    def get_random_tip():
        return "El acceso root es un privilegio de emergencia, no una rutina de trabajo."

try:
    from config.settings import init_directories
    init_directories()
except Exception:
    pass


class _TrinityFrame(ctk.CTkFrame):
    """Resumen de la Trinity: los 3 módulos en una sola pantalla."""

    def __init__(self, master, theme=None, ir_a=None, **kwargs):
        super().__init__(master, fg_color="#0a0a0a", **kwargs)
        self.ir_a = ir_a
        ctk.CTkLabel(
            self, text="TrinityOX  [TRINITY]",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="white", anchor="w",
        ).pack(anchor="w", padx=16, pady=(16, 4))
        ctk.CTkLabel(
            self, text="Una sola mente con tres formas de ver el mundo.",
            font=ctk.CTkFont(size=13), text_color="gray", anchor="w",
        ).pack(anchor="w", padx=16, pady=(0, 16))

        for nombre, color, clave, desc in [
            ("PrimeNodeX  [PRI]", "#00ff00", "pnx", "Lógica / decisiones. Prime piensa."),
            ("Xentinel-PrimeX  [XEN]", "#c86bff", "xnx", "Visión / análisis de datos. Xentinel ve."),
            ("CypherX  [CYP]", "#ff3b30", "cpx", "Defensa / seguridad. Cypher protege."),
        ]:
            fila = ctk.CTkFrame(self, fg_color="transparent")
            fila.pack(fill="x", padx=16, pady=8)
            ctk.CTkLabel(fila, text=nombre, text_color=color,
                         font=ctk.CTkFont(size=15, weight="bold")).pack(side="left")
            ctk.CTkLabel(fila, text="  " + desc, text_color="gray").pack(side="left")
            if ir_a is not None:
                # CORREGIDO: antes el botón quedaba claro con texto blanco
                # y "Abrir" casi no se leía. Ahora usa el color del módulo
                # con texto negro, igual que el botón Ingresar del login.
                ctk.CTkButton(
                    fila, text="Abrir", width=80,
                    fg_color=color, text_color="black",
                    font=ctk.CTkFont(size=13, weight="bold"),
                    command=lambda k=clave: ir_a(k),
                ).pack(side="right")


class _SettingsFrame(ctk.CTkFrame):
    """Configuración dentro de la misma pantalla, sin Toplevel."""

    def __init__(self, master, theme=None, volver=None, **kwargs):
        super().__init__(master, fg_color="#0a0a0a", **kwargs)
        self.volver = volver
        ctk.CTkLabel(
            self, text="Configuración",
            font=ctk.CTkFont(size=22, weight="bold"), anchor="w",
        ).pack(anchor="w", padx=16, pady=(16, 4))
        ctk.CTkLabel(
            self, text="Tema de la aplicación",
            text_color="gray", anchor="w",
        ).pack(anchor="w", padx=16, pady=(8, 4))

        self.tema_var = ctk.StringVar(value="Oscuro")
        ctk.CTkOptionMenu(
            self, variable=self.tema_var, values=["Oscuro", "Claro"],
            command=self._on_theme_change,
        ).pack(anchor="w", padx=16, pady=4)

        if volver is not None:
            ctk.CTkButton(
                self, text="← Volver al módulo", fg_color="transparent",
                border_width=1, command=volver,
            ).pack(anchor="w", padx=16, pady=16)

    def _on_theme_change(self, valor):
        ctk.set_appearance_mode("light" if valor == "Claro" else "dark")


class DashboardFrame(ctk.CTkFrame):
    """Dashboard principal. Misma firma que el original."""

    def __init__(self, master, show_frame_callback=None, on_logout=None, on_exit=None, **kwargs):
        super().__init__(master, fg_color="#0a0a0a", **kwargs)
        self.show_frame_callback = show_frame_callback
        self.on_logout = on_logout
        self.on_exit = on_exit
        try:
            self.theme = ThemeManager() if ThemeManager else None
        except Exception:
            self.theme = None
        self.current_frame = None
        self.ai_frames = {}
        self._ultimo_ai = "trinity"

        ancho_sidebar = 180
        try:
            if self.theme is not None:
                ancho_sidebar = int(self.theme.get_layout("sidebar_width") or 180)
        except Exception:
            pass
        if ancho_sidebar < 120:
            ancho_sidebar = 180

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Barra lateral
        self.sidebar = ctk.CTkFrame(self, width=ancho_sidebar, fg_color="#050505", corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="ns")
        self.sidebar.grid_propagate(False)

        ctk.CTkLabel(
            self.sidebar, text="BSL", font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#00ff00",
        ).pack(pady=(16, 4))
        ctk.CTkLabel(
            self.sidebar, text="🟢 CYPHERX ONLINE",
            font=ctk.CTkFont(size=11), text_color="gray",
        ).pack(pady=(0, 16))

        for texto, clave in [
            ("TRINITY", "trinity"),
            ("PNX", "pnx"),
            ("XNX", "xnx"),
            ("CPX", "cpx"),
            ("Configuración", "settings"),
        ]:
            ctk.CTkButton(
                self.sidebar, text=texto, width=ancho_sidebar - 20, height=40,
                fg_color="transparent", hover_color="#1a1a1a",
                font=ctk.CTkFont(family="JetBrains Mono", size=12),
                command=lambda k=clave: self.show_ai_frame(k),
            ).pack(padx=10, pady=5)

        ctk.CTkButton(
            self.sidebar, text="Salir", width=ancho_sidebar - 20, height=40,
            fg_color="transparent", hover_color="#3a0d0d",
            command=self._salir,
        ).pack(side="bottom", padx=10, pady=16)

        # Área principal + pie
        self.main_area = ctk.CTkFrame(self, fg_color="transparent")
        self.main_area.grid(row=0, column=1, sticky="nsew")
        self.main_area.grid_columnconfigure(0, weight=1)
        self.main_area.grid_rowconfigure(0, weight=1)

        self.footer = ctk.CTkFrame(self.main_area, height=30, fg_color="#050505", corner_radius=0)
        self.footer.grid(row=1, column=0, sticky="ew")
        self.footer_label = ctk.CTkLabel(
            self.footer, text="System Ready | BigShadow Labs",
            font=ctk.CTkFont(family="JetBrains Mono", size=10), text_color="#aaaaaa",
        )
        self.footer_label.pack(side="left", padx=10)

        self.show_ai_frame("trinity")

    # -- Cambio de pantalla dentro de la misma ventana ----------------------
    def show_ai_frame(self, ai_name):
        if ai_name == "settings":
            self._mostrar(self._settings_frame(), ai_name)
            return
        if ai_name not in self.ai_frames:
            if ai_name == "trinity":
                frame = _TrinityFrame(self.main_area, theme=self.theme, ir_a=self.show_ai_frame)
            elif ai_name == "pnx" and PrimeNodeXFrame is not None:
                frame = PrimeNodeXFrame(self.main_area, theme=self.theme, show_frame_callback=self.show_frame_callback)
            elif ai_name == "xnx" and XentinelXFrame is not None:
                frame = XentinelXFrame(self.main_area, theme=self.theme, show_frame_callback=self.show_frame_callback)
            elif ai_name == "cpx" and CypherXFrame is not None:
                frame = CypherXFrame(self.main_area, theme=self.theme, show_frame_callback=self.show_frame_callback)
            else:
                return
            self.ai_frames[ai_name] = frame
        self._mostrar(self.ai_frames[ai_name], ai_name)

    def _settings_frame(self):
        if "settings" not in self.ai_frames:
            self.ai_frames["settings"] = _SettingsFrame(
                self.main_area, theme=self.theme,
                volver=lambda: self.show_ai_frame(self._ultimo_ai),
            )
        return self.ai_frames["settings"]

    def _mostrar(self, frame, ai_name):
        if self.current_frame is not None:
            self.current_frame.grid_forget()
        self.current_frame = frame
        if ai_name != "settings":
            self._ultimo_ai = ai_name
        frame.grid(row=0, column=0, sticky="nsew")
        self.update_footer(ai_name)

    def update_footer(self, ai_name):
        textos = {
            "pnx": "PrimeNodeX | System Online",
            "xnx": "XentinelX | System Online",
            "cpx": "CypherX | System Online",
            "trinity": "TrinityOX | System Online",
            "settings": "Configuración | BigShadow Labs",
        }
        texto = textos.get(ai_name, "System Ready | BigShadow Labs")
        try:
            if PhraseManager is not None:
                frase = PhraseManager.get_random_phrase(ai_name)
                if frase:
                    texto += "  ·  " + str(frase)
        except Exception:
            pass
        try:
            tip = get_random_tip()
            if tip:
                texto += "  ·  TIP: " + str(tip)
        except Exception:
            pass
        self.footer_label.configure(text=texto)

    def _salir(self):
        # Vuelve al login si la app lo permite, si no cierra la ventana.
        if callable(self.on_logout):
            try:
                self.on_logout()
                return
            except Exception:
                pass
        if callable(self.on_exit):
            try:
                self.on_exit()
                return
            except Exception:
                pass
        app = self.winfo_toplevel()
        for nombre in ("on_logout", "show_login"):
            metodo = getattr(app, nombre, None)
            if callable(metodo):
                try:
                    metodo()
                    return
                except Exception:
                    pass
        if callable(self.show_frame_callback):
            try:
                self.show_frame_callback("login")
                return
            except Exception:
                pass
        try:
            app.destroy()
        except Exception:
            pass
