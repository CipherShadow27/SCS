"""Login SCS: marco táctico de Adamska + cuadro sencillo.

La autenticación sigue en core.auth_manager (BD de roles).
Este frame solo presenta: marco de fondo, credencial, clave,
ingresar, recuperar FIXER. Sin lógica de negocio propia.
"""
from __future__ import annotations

import customtkinter as ctk

try:
    from core import auth_manager as _auth_roles
except Exception:
    _auth_roles = None

GRIS = "#9CA3AF"
VERDE = "#10B981"


class LoginFrame(ctk.CTkFrame):
    def __init__(self, master, on_success):
        super().__init__(master, fg_color="#070709")
        self.on_success = on_success
        self._modo_login = "login"
        self._password_actual = ""

        # Marco táctico de fondo, color del turno.
        try:
            from core.sistema.config_turnos import (
                TURNOS, obtener_turno_actual)
            from ui.widgets.efectos.marco_pantalla import (
                MarcoPantallaTactica)
            self._turno = obtener_turno_actual()
            self._color = TURNOS[self._turno]["color"]
            self._marco = MarcoPantallaTactica(self, turno=self._turno)
            self._marco.place(relx=0, rely=0, relwidth=1, relheight=1)
        except Exception:
            self._turno = "NOCTURNO"
            self._color = "#EF4444"
            self._marco = None

        # Lateral izquierdo: logo + terminal Trinity en vivo.
        try:
            from ui.widgets.chat.terminal_tnx import TerminalEnVivo
            lateral = ctk.CTkFrame(self, fg_color="transparent")
            lateral.place(relx=0.04, rely=0.5, anchor="w")
            ctk.CTkLabel(lateral, text="BIGSHADOW LABS",
                         font=ctk.CTkFont(size=16, weight="bold"),
                         text_color="white").pack(pady=(0, 2))
            ctk.CTkLabel(lateral, text="TRINITYOX // EN VIVO",
                         font=ctk.CTkFont(size=10),
                         text_color=self._color).pack(pady=(0, 10))
            self._terminal = TerminalEnVivo(
                lateral, width=310, height=265,
                callback_salir=lambda: self.winfo_toplevel().destroy())
            self._terminal.pack()
        except Exception:
            self._terminal = None

        # Lateral derecho: las tres IA, identidad por color.
        try:
            derecho = ctk.CTkFrame(self, fg_color="#070709")
            derecho.place(relx=0.96, rely=0.5, anchor="e")
            ctk.CTkLabel(derecho, text="TRINITYOX",
                         font=ctk.CTkFont(size=16, weight="bold"),
                         text_color="white").pack(pady=(0, 2))
            ctk.CTkLabel(derecho, text="Una sola mente, tres formas.",
                         font=ctk.CTkFont(size=10),
                         text_color=GRIS).pack(pady=(0, 14))
            for nombre, rol, color in (
                ("PrimeNodeX", "Lógica, líder y arquitecto", "#10B981"),
                ("XentinelX", "Visión y centinela", "#8B5CF6"),
                ("CypherX", "Defensa y guardián", "#EF4444"),
            ):
                ctk.CTkLabel(derecho, text="●",
                             font=ctk.CTkFont(size=28),
                             text_color=color).pack()
                ctk.CTkLabel(derecho, text=nombre,
                             font=ctk.CTkFont(size=13, weight="bold"),
                             text_color=color).pack()
                ctk.CTkLabel(derecho, text=rol,
                             font=ctk.CTkFont(size=10),
                             text_color=GRIS).pack(pady=(0, 14))
        except Exception:
            pass

        # Cuadro sencillo al centro.
        tarjeta = ctk.CTkFrame(
            self, fg_color="#0B0B0E", border_width=1,
            border_color=self._color, corner_radius=12, width=380)
        tarjeta.place(relx=0.5, rely=0.5, anchor="center")
        tarjeta.pack_propagate(False)
        tarjeta.configure(height=430)

        ctk.CTkLabel(tarjeta, text="BSL  //  KERNEL_V2.0",
                     font=ctk.CTkFont(size=11), text_color=GRIS).pack(pady=(24, 4))
        ctk.CTkLabel(tarjeta, text="Perímetro sellado.",
                     font=ctk.CTkFont(size=24, weight="bold"),
                     text_color="white").pack()
        ctk.CTkLabel(
            tarjeta,
            text=f"TURNO {self._turno}  ·  EN GUARDIA",
            font=ctk.CTkFont(size=11), text_color=self._color).pack(pady=(4, 16))

        ctk.CTkLabel(tarjeta, text="CREDENCIAL · USUARIO",
                     font=ctk.CTkFont(size=10),
                     text_color=self._color).pack(anchor="w", padx=32)
        self.user_entry = ctk.CTkEntry(tarjeta, width=316, height=38)
        self.user_entry.pack(padx=32, pady=(2, 12))

        ctk.CTkLabel(tarjeta, text="CLAVE · CONTRASEÑA",
                     font=ctk.CTkFont(size=10),
                     text_color=self._color).pack(anchor="w", padx=32)
        self.entry = ctk.CTkEntry(tarjeta, width=316, height=38, show="*")
        self.entry.pack(padx=32, pady=(2, 6))
        self.entry.bind("<Return>", lambda _e: self.verify())

        self.entry_codigo = ctk.CTkEntry(
            tarjeta, width=316, height=34,
            placeholder_text="Código de recuperación")
        self.entry_nueva = ctk.CTkEntry(
            tarjeta, width=316, height=34, show="*",
            placeholder_text="Contraseña nueva")

        self.label = ctk.CTkLabel(
            tarjeta, text="Validar Credenciales",
            font=ctk.CTkFont(size=11), text_color=GRIS, wraplength=316)
        self.label.pack(pady=(6, 8))

        self.btn = ctk.CTkButton(
            tarjeta, text="[ VERIFICAR ] · INGRESAR", width=316, height=42,
            fg_color=self._color, hover_color=self._color,
            text_color="black", font=ctk.CTkFont(size=14, weight="bold"),
            command=self.verify)
        self.btn.pack(padx=32)

        self.btn_recuperar = ctk.CTkButton(
            tarjeta, text="Recuperar acceso FIXER", width=316, height=34,
            fg_color="transparent", border_width=1, border_color="#444444",
            text_color=GRIS, command=self._alternar_recuperacion)
        self.btn_recuperar.pack(padx=32, pady=(10, 4))

        ctk.CTkLabel(tarjeta, text="ACCESO RESTRINGIDO · REGISTRO ACTIVO",
                     font=ctk.CTkFont(size=9), text_color=self._color).pack(pady=(6, 18))

        # Primer arranque: crear FIXER si la BD lo pide.
        try:
            estado = _auth_roles.inicializar() if _auth_roles else {}
            if estado.get("necesita_crear_fixer"):
                self._modo_login = "crear_fixer"
                self.btn.configure(text="[ CREAR FIXER ]")
                self.label.configure(
                    text="Primer arranque: crea el operador FIXER.",
                    text_color=GRIS)
        except Exception:
            pass

        self.user_entry.focus_set()

    def _alternar_recuperacion(self):
        if self._modo_login == "recuperar":
            self._modo_login = "login"
            self.entry_codigo.pack_forget()
            self.entry_nueva.pack_forget()
            self.btn.configure(text="[ VERIFICAR ] · INGRESAR")
            self.btn_recuperar.configure(text="Recuperar acceso FIXER")
            self.label.configure(text="Validar Credenciales", text_color=GRIS)
        else:
            self._modo_login = "recuperar"
            self.entry_codigo.pack(padx=32, pady=(0, 6), before=self.label)
            self.entry_nueva.pack(padx=32, pady=(0, 6), before=self.label)
            self.btn.configure(text="Restablecer con código")
            self.btn_recuperar.configure(text="Volver a ingresar")
            self.label.configure(
                text="Usuario FIXER + código + contraseña nueva.",
                text_color=GRIS)

    def verify(self):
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
                self.btn.configure(text="[ VERIFICAR ] · INGRESAR")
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
                self.btn.configure(text="[ CAMBIAR CLAVE ]")
                self.label.configure(
                    text="Debes cambiar tu contraseña para continuar.",
                    text_color=GRIS)
                return
            self.on_success()
        else:
            self.label.configure(
                text="Acceso denegado. Verifica tus credenciales.",
                text_color="red")
