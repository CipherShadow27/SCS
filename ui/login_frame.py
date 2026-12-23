"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.1.0-beta "Genesis"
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
try:
    from core import auth_manager as _auth_roles  # ROLES-BD-V1
except Exception:
    _auth_roles = None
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
                    img.thumbnail((size[0] * 2, size[1] * 2))  # OPT-P2-V1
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

        # LOGIN-DESCRIPCIONES-V1 sin GENESIS // BETA:
        # la version se declara solo al pie del login.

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
        # ROLES-BD-V1: recuperación con código + cambio forzado.
        self._modo_login = "login"
        self._password_actual = ""
        self.entry_codigo = ctk.CTkEntry(
            tarjeta, width=336, height=36,
            placeholder_text="Código de recuperación (solo FIXER)",
            fg_color="#111111", border_color="#333333")
        self.entry_nueva = ctk.CTkEntry(
            tarjeta, width=336, height=36, show="*",
            placeholder_text="Contraseña nueva",
            fg_color="#111111", border_color="#333333")
        self.btn_recuperar = ctk.CTkButton(
            tarjeta, text="Recuperar acceso FIXER", width=336, height=30,
            fg_color="transparent", border_width=1, border_color=GRIS,
            text_color=GRIS, command=self._alternar_recuperacion)
        self.btn_recuperar.pack(pady=(0, 6))
        try:
            _estado_roles = _auth_roles.inicializar() if _auth_roles else {}
        except Exception:
            _estado_roles = {}
        if _estado_roles.get("necesita_crear_fixer"):
            self._modo_login = "crear_fixer"
            self.btn.configure(text="Crear cuenta FIXER")
            self.label.configure(
                text="Primer arranque: crea la cuenta FIXER "
                     "(máximos permisos).", text_color=VERDE)
        ctk.CTkLabel(
            tarjeta, text="SISTEMA SEGURO  |  RED: ACTIVA",
            font=ctk.CTkFont(family="JetBrains Mono", size=10), text_color=VERDE,
        ).pack(pady=(0, 20))

        ctk.CTkLabel(
            centro, text="v0.1.0 Beta Genesis  ·  BigShadow Labs © 2025-2026",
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
            # LOGIN-DESCRIPCIONES-V1 roles README/web, dos lineas.
            ("assets/images/trinityox/pnx/pnx.png", "PrimeNodeX",
             "Lógica, líder y arquitecto\nContacto directo · siempre deja un plan", VERDE),
            ("assets/images/trinityox/xnx/xnx.png", "XentinelX",
             "Visión y centinela\nVigilancia · ingeniería social", MORADO),
            ("assets/images/trinityox/cpx/cpx.png", "CypherX",
             "Defensa y guardián\nRespuesta inmediata ante riesgo alto", ROJO),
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

    def _alternar_recuperacion(self):
        if self._modo_login == "recuperar":
            self._modo_login = "login"
            self.entry_codigo.pack_forget()
            self.entry_nueva.pack_forget()
            self.btn.configure(text="Ingresar")
            self.btn_recuperar.configure(text="Recuperar acceso FIXER")
            self.label.configure(text="Validar Credenciales", text_color=GRIS)
        else:
            self._modo_login = "recuperar"
            self.entry_codigo.pack(pady=(0, 6))
            self.entry_nueva.pack(pady=(0, 6))
            self.btn.configure(text="Restablecer con código")
            self.btn_recuperar.configure(text="Volver a ingresar")
            self.label.configure(
                text="Usuario FIXER + código + contraseña nueva.",
                text_color=GRIS)

    def verify(self):
        # ROLES-BD-V1: BD de roles; mensaje de fallo siempre genérico.
        username = self.user_entry.get().strip()
        password = self.entry.get()
        if _auth_roles is None:
            self.label.configure(
                text="NO VALIDADO: autenticación no disponible.",
                text_color="red")
            return
        try:
            if self._modo_login == "crear_fixer":
                creado = _auth_roles.crear_primer_fixer(username, password)
                self._modo_login = "login"
                self.entry.delete(0, "end")
                self.btn.configure(text="Ingresar")
                self.label.configure(
                    text="FIXER creado. Código de recuperación (guárdalo, "
                         "se muestra una sola vez): "
                         + str(creado.get("codigo_recuperacion", "")),
                    text_color=VERDE)
                return
            if self._modo_login == "recuperar":
                _auth_roles.usar_codigo_recuperacion(
                    username, self.entry_codigo.get().strip(),
                    self.entry_nueva.get())
                self._alternar_recuperacion()
                self.label.configure(
                    text="Contraseña restablecida. Ingresa y cámbiala.",
                    text_color=VERDE)
                return
            if self._modo_login == "cambiar":
                _auth_roles.cambiar_password(
                    username, self._password_actual, password)
                self._password_actual = ""
                _sonido_evento("login_ok")
                self.on_success()
                return
            resultado = _auth_roles.autenticar(username, password)
        except Exception as error:
            self.label.configure(text=f"NO VALIDADO: {error}",
                                 text_color="red")
            return
        if resultado.get("ok"):
            if resultado.get("must_change_password"):
                self._modo_login = "cambiar"
                self._password_actual = password
                self.entry.delete(0, "end")
                self.btn.configure(text="Cambiar contraseña y entrar")
                self.label.configure(
                    text="Contraseña temporal: escribe una nueva.",
                    text_color=VERDE)
                return
            _sonido_evento("login_ok")
            self.on_success()
        else:
            _sonido_evento("login_error")
            self.label.configure(
                text="ACCESO DENEGADO: "
                     + str(resultado.get("mensaje")
                           or "Usuario o contraseña incorrectos."),
                text_color="red")
