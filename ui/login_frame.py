"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.1.0 Alpha "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     login_frame.py
@Description: marco de inicio de sesión
    Login con laterales llenos, sin saturar:
    - Izquierda: logo BSL de assets/images/logo_bsl/main.png
      + mini terminal viva: las 3 IAs van escribiendo
      líneas en ciclo, cada una con su color, con after()
      (sin hilos, sin congelar la app).
    - Centro: tarjeta de acceso cyberpunk / Umbrella.
    - Derecha: las 3 IAs de assets/images/trinityox/*/*.png
      con su color y su rol.
    Si una imagen no está, se pone su punto de color y
    la app sigue funcionando, no se cae.
    Misma firma que el original:
    LoginFrame(master, on_success), verify() con AuthManager.
============================================================
"""
from pathlib import Path

import customtkinter as ctk
from core.auth_manager import AuthManager
try:
    from core.sonido_ia import sonar as _sonar_evento
except Exception:
    _sonar_evento = None


def _sonido_evento(clave):
    """Sonido de evento, sutil y opcional. Nunca bloquea ni falla."""
    if _sonar_evento is not None:
        try:
            _sonar_evento(clave)
        except Exception:
            pass

try:
    from PIL import Image
except Exception:  # pragma: no cover - sin Pillow no hay imágenes
    Image = None

# Glitch: solo el título BIGSHADOW LABS, cada 7 s, 180 ms.
# Si ui/widgets/glitch.py no está, se usa el label normal.
try:
    from ui.widgets.glitch import GlitchLabel
except Exception:
    GlitchLabel = None

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("green")

VERDE = "#00ff00"
ROJO = "#ff3b30"
MORADO = "#c86bff"
GRIS = "#aaaaaa"
FONDO = "#0a0a0a"
TARJETA = "#0d0d0d"


class LoginFrame(ctk.CTkFrame):
    def __init__(self, master, on_success):
        super().__init__(master, fg_color=FONDO)
        self.on_success = on_success
        self._imagenes = []  # guardar referencias o Tk las borra
        self._indice_terminal = 0
        self._lineas_terminal = [
            ("> SYSTEM: Initializing Security Protocol...", "gris"),
            ("> PrimeNodeX: No busques permiso, busca la vulnerabilidad.", "verde"),
            ("> XentinelX: Escaneando entorno...", "morado"),
            ("> CypherX: Reportando estado. Ninguna brecha detectada.", "rojo"),
            ("> PrimeNodeX: La lógica mantiene los muros en pie.", "verde"),
            ("> XentinelX: ¿Te gustaría que te revele mis vulnerabilidades?", "morado"),
            ("> CypherX: Preparando canal seguro...", "rojo"),
            ("> SYSTEM: Verificando integridad del sistema...", "gris"),
            ("> PrimeNodeX: Prime piensa.", "verde"),
            ("> XentinelX: Sin amenazas detectadas. Vigilancia activa.", "morado"),
            ("> CypherX: Claves cargadas. Canal listo.", "rojo"),
            ("> SYSTEM: CERBERUS ARMADO · RED ACTIVA", "gris"),
        ]

        # Acento rojo Umbrella, fino, arriba de toda la pantalla.
        ctk.CTkFrame(self, height=3, fg_color=ROJO, corner_radius=0).pack(fill="x")

        # 3 columnas: izquierda / tarjeta / derecha.
        cuerpo = ctk.CTkFrame(self, fg_color="transparent")
        cuerpo.pack(fill="both", expand=True)
        cuerpo.grid_columnconfigure(0, weight=1)
        cuerpo.grid_columnconfigure(1, weight=0)
        cuerpo.grid_columnconfigure(2, weight=1)
        cuerpo.grid_rowconfigure(0, weight=1)

        self._lateral_izquierdo(cuerpo)
        self._tarjeta_centro(cuerpo)
        self._lateral_derecho(cuerpo)

    # -- Imágenes ------------------------------------------------------
    def _imagen(self, ruta_relativa, size):
        """Carga una imagen de assets/, o None si no está / no hay Pillow."""
        if Image is None:
            return None
        bases = [
            Path(__file__).resolve().parents[1],  # SCS/
            Path.cwd(),
            Path(__file__).resolve().parent.parent,
        ]
        for base in bases:
            ruta = base / ruta_relativa
            if ruta.is_file():
                try:
                    img = Image.open(ruta).convert("RGBA")
                    foto = ctk.CTkImage(light_image=img, dark_image=img, size=size)
                    self._imagenes.append(foto)
                    return foto
                except Exception:
                    return None
        return None

    def _etiqueta_imagen(self, padre, ruta_relativa, size, texto_fallback, color):
        foto = self._imagen(ruta_relativa, size)
        if foto is not None:
            etiqueta = ctk.CTkLabel(padre, image=foto, text="")
        else:
            etiqueta = ctk.CTkLabel(
                padre, text=texto_fallback,
                font=ctk.CTkFont(size=48, weight="bold"), text_color=color,
            )
        return etiqueta

    # -- Lateral izquierdo: logo BSL + mini terminal viva ------------
    def _lateral_izquierdo(self, cuerpo):
        lado = ctk.CTkFrame(cuerpo, fg_color="transparent", width=260)
        lado.grid(row=0, column=0, sticky="nsew")
        lado.grid_propagate(False)

        centro = ctk.CTkFrame(lado, fg_color="transparent")
        centro.pack(expand=True)

        self._etiqueta_imagen(
            centro, "assets/images/logo_bsl/main.png", (130, 130), "⬢", VERDE,
        ).pack(pady=(0, 8))
        if GlitchLabel is not None:
            self.titulo_glitch = GlitchLabel(
                centro, texto="BIGSHADOW LABS", color="white",
                fuente=ctk.CTkFont(size=15, weight="bold"),
                intervalo_ms=7000, duracion_ms=180,
            )
            self.titulo_glitch.pack()
        else:
            ctk.CTkLabel(
                centro, text="BIGSHADOW LABS",
                font=ctk.CTkFont(size=15, weight="bold"), text_color="white",
            ).pack()
        ctk.CTkLabel(
            centro, text="TRINITYOX // EN VIVO",
            font=ctk.CTkFont(family="JetBrains Mono", size=10), text_color=VERDE,
        ).pack(pady=(0, 12))

        # Mini terminal: las IAs van escribiendo, en ciclo.
        self._terminal = ctk.CTkTextbox(
            centro, width=240, height=190, fg_color="#050505",
            border_width=1, border_color="#222222", corner_radius=8,
            font=ctk.CTkFont(family="JetBrains Mono", size=11), text_color=GRIS,
            wrap="word",
        )
        self._terminal.pack()
        self._terminal.tag_config("verde", foreground=VERDE)
        self._terminal.tag_config("morado", foreground=MORADO)
        self._terminal.tag_config("rojo", foreground=ROJO)
        self._terminal.tag_config("gris", foreground=GRIS)
        self._terminal.configure(state="disabled")
        self.after(800, self._escribir_siguiente_linea)

        ctk.CTkLabel(
            centro, text="GENESIS  //  2025",
            font=ctk.CTkFont(family="JetBrains Mono", size=10), text_color="#666666",
        ).pack(pady=(12, 0))

    def _escribir_siguiente_linea(self):
        """Agrega la siguiente línea de la terminal, en ciclo, con after()."""
        if not self.winfo_exists():
            return
        try:
            texto, tag = self._lineas_terminal[
                self._indice_terminal % len(self._lineas_terminal)
            ]
            self._indice_terminal += 1
            self._terminal.configure(state="normal")
            # Mantener solo las últimas ~12 líneas, para que no crezca sin fin.
            try:
                total = int(self._terminal.index("end-1c").split(".")[0])
                if total > 12:
                    # Borrar 2 líneas lógicas, para no dejar media
                    # línea cortada arriba cuando una frase ocupa 2 renglones.
                    self._terminal.delete("1.0", "3.0")
            except Exception:
                pass
            self._terminal.insert("end", texto + "\n", tag)
            self._terminal.see("end")
            self._terminal.configure(state="disabled")
        except Exception:
            pass
        self.after(1800, self._escribir_siguiente_linea)

    # -- Tarjeta central: acceso ---------------------------------------
    def _tarjeta_centro(self, cuerpo):
        centro = ctk.CTkFrame(cuerpo, fg_color="transparent")
        centro.grid(row=0, column=1, sticky="nsew")

        tarjeta = ctk.CTkFrame(
            centro, fg_color=TARJETA, corner_radius=12,
            border_width=1, border_color="#222222", width=400,
        )
        tarjeta.pack(expand=True)
        tarjeta.grid_propagate(False)

        ctk.CTkLabel(
            tarjeta, text="BSL  //  KERNEL_V2.0",
            font=ctk.CTkFont(family="JetBrains Mono", size=11), text_color=GRIS,
        ).pack(pady=(22, 2))
        ctk.CTkLabel(
            tarjeta, text="¡Bienvenido!",
            font=ctk.CTkFont(size=24, weight="bold"), text_color="white",
        ).pack()
        ctk.CTkLabel(
            tarjeta, text="CERBERUS  //  ACCESO RESTRINGIDO — NIVEL 3",
            font=ctk.CTkFont(family="JetBrains Mono", size=10), text_color=ROJO,
        ).pack(pady=(2, 16))

        ctk.CTkLabel(
            tarjeta, text="USUARIO", anchor="w",
            font=ctk.CTkFont(family="JetBrains Mono", size=10), text_color=GRIS,
        ).pack(anchor="w", padx=32)
        # Sin placeholder: antes ponía "wolf" y parecía que el
        # usuario ya estaba escrito, aunque no se hubiera tecleado nada.
        self.user_entry = ctk.CTkEntry(
            tarjeta, width=336, height=40,
            fg_color="#111111", border_color="#333333",
        )
        self.user_entry.pack(pady=(2, 10))

        ctk.CTkLabel(
            tarjeta, text="CONTRASEÑA", anchor="w",
            font=ctk.CTkFont(family="JetBrains Mono", size=10), text_color=GRIS,
        ).pack(anchor="w", padx=32)
        self.entry = ctk.CTkEntry(
            tarjeta, width=336, height=40, show="*",
            fg_color="#111111", border_color="#333333",
        )
        self.entry.pack(pady=(2, 10))

        # Detalle profesional: al abrir, el cursor ya está en Usuario,
        # Enter en Usuario pasa a Contraseña, Enter en Contraseña entra.
        self.user_entry.bind("<Return>", lambda _e: self.entry.focus_set())
        self.entry.bind("<Return>", lambda _e: self.verify())
        self.after(100, lambda: self.user_entry.focus_set())

        self.btn = ctk.CTkButton(
            tarjeta, text="Ingresar", width=336, height=40,
            fg_color=VERDE, hover_color="#00cc00", text_color="black",
            font=ctk.CTkFont(size=16, weight="bold"),
            command=self.verify,
        )
        self.btn.pack(pady=(12, 8))

        self.label = ctk.CTkLabel(
            tarjeta, text="Validar Credenciales",
            font=ctk.CTkFont(family="JetBrains Mono", size=12), text_color=GRIS,
        )
        self.label.pack(pady=(4, 6))
        ctk.CTkLabel(
            tarjeta, text="SISTEMA SEGURO  |  RED: ACTIVA",
            font=ctk.CTkFont(family="JetBrains Mono", size=10), text_color=VERDE,
        ).pack(pady=(0, 20))

        ctk.CTkLabel(
            centro, text="v0.1.0 Alpha Genesis  ·  BigShadow Labs © 2025",
            font=ctk.CTkFont(family="JetBrains Mono", size=10), text_color="#666666",
        ).pack(pady=(10, 0))

    # -- Lateral derecho: las 3 IAs ------------------------------------
    def _lateral_derecho(self, cuerpo):
        lado = ctk.CTkFrame(cuerpo, fg_color="transparent", width=260)
        lado.grid(row=0, column=2, sticky="nsew")
        lado.grid_propagate(False)

        centro = ctk.CTkFrame(lado, fg_color="transparent")
        centro.pack(expand=True)

        ctk.CTkLabel(
            centro, text="TRINITYOX",
            font=ctk.CTkFont(size=16, weight="bold"), text_color="white",
        ).pack()
        ctk.CTkLabel(
            centro, text="Una sola mente, tres formas.",
            font=ctk.CTkFont(family="JetBrains Mono", size=10), text_color=GRIS,
        ).pack(pady=(2, 10))

        for ruta, nombre, rol, color in [
            ("assets/images/trinityox/pnx/pnx.png", "PrimeNodeX", "Lógica / decisiones", VERDE),
            ("assets/images/trinityox/xnx/xnx.png", "Xentinel-PrimeX", "Visión / análisis", MORADO),
            ("assets/images/trinityox/cpx/cpx.png", "CypherX", "Defensa / seguridad", ROJO),
        ]:
            # 96 en vez de 104, para que CypherX no quede pegado al borde inferior.
            self._etiqueta_imagen(centro, ruta, (96, 96), "●", color).pack(pady=(4, 2))
            ctk.CTkLabel(
                centro, text=nombre,
                font=ctk.CTkFont(size=12, weight="bold"), text_color=color,
            ).pack()
            ctk.CTkLabel(
                centro, text=rol,
                font=ctk.CTkFont(family="JetBrains Mono", size=10), text_color=GRIS,
            ).pack(pady=(0, 6))

    def verify(self):
        username = self.user_entry.get()
        password = self.entry.get()

        success, message = AuthManager.verify_access(username, password)

        if success:
            try:
                from core import sesion as _sesion
                _sesion.iniciar(username)
            except Exception:
                pass
            _sonido_evento("login_ok")
            self.on_success()
        else:
            (lambda: [__import__("core.registro_eventos", fromlist=["acceso"]).acceso("login", usuario=username, resultado="fallo"), _sonido_evento("login_error")][-1])()
            self.label.configure(text=f"ACCESO DENEGADO: {message}", text_color="red")
