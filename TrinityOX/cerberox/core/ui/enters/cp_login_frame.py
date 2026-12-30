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


class CerberusPerimeterFrame(ctk.CTkFrame):
    def __init__(self, master, on_success):
        super().__init__(master, fg_color="#070709")
        self.on_success = on_success
        self._modo_login = "login"
        self._password_actual = ""

        # Marco táctico de fondo, color del turno.
        try:
            from core.sistema.scs_guardia import (
                TURNOS, obtener_turno_actual)
            from ui.widgets.efectos.marco_pantalla import (
                MarcoPantallaTactica, MarcoPantallaHUD)
            self._turno = obtener_turno_actual()
            self._color = TURNOS[self._turno]["color"]
            self._marco = MarcoPantallaTactica(self, turno=self._turno)
            self._marco.place(relx=0, rely=0, relwidth=1, relheight=1)
            self._hud = MarcoPantallaHUD(self._marco, color_turno=self._color, bg_color="#070709")
        except Exception:
            self._turno = "NOCTURNO"
            self._color = "#EF4444"
            self._marco = None

        # Lateral izquierdo: logo + terminal Trinity en vivo.
        try:
            from ui.widgets.chat.terminal_tnx import TerminalEnVivo
            lateral = ctk.CTkFrame(self, fg_color="#070709")
            lateral.place(relx=0.17, rely=0.5, anchor="center")
            try:
                from PIL import Image
                from core.sistema.resource_manager import Images
                self._logo_img = ctk.CTkImage(
                    Image.open(Images.LOGO_PURO), size=(150, 150))
                self._logo_etiqueta = ctk.CTkLabel(
                    lateral, image=self._logo_img, text="",
                    fg_color="#0D0303", corner_radius=90)
                self._logo_etiqueta.pack(pady=(0, 6))
            except Exception:
                pass
            self._logo_texto = ctk.CTkLabel(
                lateral, text="BIGSHADOW LABS",
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color="white")
            self._logo_texto.pack(pady=(0, 2))
            self.after(2500, self._glitch_logo)
            ctk.CTkLabel(lateral, text="TRINITYOX // EN VIVO",
                         font=ctk.CTkFont(size=10),
                         text_color=self._color).pack(pady=(0, 10))
            self._terminal = TerminalEnVivo(
                lateral, width=310, height=265,
                callback_salir=lambda: self.winfo_toplevel().destroy(),
                callback_forzar_mensaje=self._siguiente_frase)
            self._terminal.pack()
            self._frases = []
            try:
                from core.sistema.scs_guardia import MENSAJES_LOG
                self._frases = list(MENSAJES_LOG)
            except Exception:
                pass
            self._indice_frase = 0
            self.after(600, self._siguiente_frase)
        except Exception:
            self._terminal = None

        # Lateral derecho: las tres IA, identidad por color.
        try:
            derecho = ctk.CTkFrame(self, fg_color="#070709")
            derecho.place(relx=0.83, rely=0.5, anchor="center")
            ctk.CTkLabel(derecho, text="TRINITYOX",
                         font=ctk.CTkFont(size=16, weight="bold"),
                         text_color="white").pack(pady=(0, 2))
            ctk.CTkLabel(derecho, text="Una sola mente, tres formas.",
                         font=ctk.CTkFont(size=10),
                         text_color=GRIS).pack(pady=(0, 14))
            self._ia_imgs = []
            self._ia_etiquetas = []
            for nombre, rol, color, ruta in (
                ("PrimeNodeX", "Lógica, líder y arquitecto.\nContacto directo; siempre deja un plan", "#10B981",
                 "assets/images/trinityox/pnx/pnx.png"),
                ("XentinelX", "Visión y centinela.\nVigilancia e ingeniería social", "#8B5CF6",
                 "assets/images/trinityox/xnx/xnx.png"),
                ("CypherX", "Defensa y guardián.\nRespuesta inmediata ante riesgo alto", "#EF4444",
                 "assets/images/trinityox/cpx/cpx.png"),
            ):
                try:
                    from PIL import Image
                    guardia = {"MATUTINO": "PrimeNodeX", "VESPERTINO": "XentinelX",
                               "NOCTURNO": "CypherX"}.get(self._turno)
                    tam = 96
                    img = ctk.CTkImage(Image.open(ruta), size=(tam, tam))
                    self._ia_imgs.append(img)
                    fila_ia = ctk.CTkFrame(derecho, fg_color="#070709")
                    fila_ia.pack(pady=(0, 2))
                    etiqueta_ia = ctk.CTkLabel(
                        fila_ia, image=img, text="",
                        fg_color="#070709", corner_radius=70,
                        border_width=3 if nombre == guardia else 1,
                        border_color=color)
                    etiqueta_ia.pack(side="left")
                    self._ia_etiquetas.append((etiqueta_ia, ruta, color, nombre == guardia))
                    if nombre == guardia:
                        self._guardia_etiqueta = etiqueta_ia
                        self._guardia_ruta = ruta
                except Exception:
                    ctk.CTkLabel(derecho, text="●",
                                 font=ctk.CTkFont(size=28),
                                 text_color=color).pack()
                ctk.CTkLabel(derecho, text=nombre,
                             font=ctk.CTkFont(size=13, weight="bold"),
                             text_color=color).pack()
                pass  # rol fuera, solo nombre y pulso
                try:
                    from ui.widgets.efectos.scs_fx_phantom import (
                        NeuralVoicePulse, SynapticGridPulse, IrisOpticalScanner)
                    _clase = {"PrimeNodeX": NeuralVoicePulse,
                              "XentinelX": IrisOpticalScanner,
                              "CypherX": SynapticGridPulse}[nombre]
                    _clase(fila_ia, width=130, height=32, color=color,
                           activo=(nombre == guardia)).pack(side="left", padx=(8, 0))
                except Exception:
                    pass
        except Exception:
            pass

        # Links sociales minimalistas, color del turno.
        try:
            import webbrowser
            enlaces = ctk.CTkFrame(self, fg_color="#070709")
            enlaces.place(relx=0.5, rely=0.905, anchor="center")
            from ui.widgets.entradas.scs_glyphs import IconsLogin as BotonIconoSocial
            def abrir(tipo, url):
                webbrowser.open(url)
                if getattr(self, "_terminal", None):
                    try:
                        self._terminal.insertar_inmediato(
                            "CypherX", f"Enlace externo abierto: {tipo}")
                    except Exception:
                        pass
            for tipo, url in (
                ("GITHUB", "https://github.com/CipherShadow27/SCS"),
                ("WEB", "https://bigshadowlabs.pages.dev/"),
                ("PATREON", "https://www.patreon.com/"),
            ):
                BotonIconoSocial(
                    enlaces, tipo, url, abrir,
                    lambda: self._color).pack(side="left", padx=14)
        except Exception:
            pass

        # Cuadro sencillo al centro.
        tarjeta = ctk.CTkFrame(
            self, fg_color="#0B0B0E", border_width=1,
            border_color=self._color, corner_radius=12, width=380)
        self._tarjeta = tarjeta
        tarjeta.place(relx=0.5, rely=0.5, anchor="center")
        tarjeta.pack_propagate(False)
        tarjeta.configure(height=430)

        # Cerberus integrado: gate central sobre la tarjeta base.
        try:
            from TrinityOX.cerberox.core.ui.enters.cerberus_gate_scs import CerberusGateFrame
            def _evento_gate(agente, mensaje):
                if getattr(self, "_terminal", None):
                    self._terminal.insertar_inmediato(agente, mensaje)
                try:
                    from core.ia.sonido_ia import sonar
                    sonar("login_ok" if "confirmada" in mensaje else "login_error")
                except Exception:
                    pass
                estado = "exito" if "confirmada" in mensaje or "Fixer" in mensaje else "cuarentena" if "ALERTA" in mensaje else "error_clave"
                for w in (getattr(self, "_marco", None), getattr(self, "_hud", None)):
                    if w is not None and hasattr(w, "set_estado"):
                        w.set_estado(estado)
            self._gate = CerberusGateFrame(
                self, al_autenticar=self.on_success, callback_log_ui=_evento_gate, width=380)
            self._gate.place(relx=0.5, rely=0.5, anchor="center")
            self._gate.lift()
            tarjeta.place_forget()
        except Exception:
            self._gate = None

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
        self.user_entry = ctk.CTkEntry(tarjeta, width=316, height=42, fg_color='#0B0B0E', border_color=self._color, text_color='#22D3EE', justify='center', font=ctk.CTkFont(size=16))
        self.user_entry.pack(padx=32, pady=(2, 12))

        ctk.CTkLabel(tarjeta, text="CLAVE · CONTRASEÑA",
                     font=ctk.CTkFont(size=10),
                     text_color=self._color).pack(anchor="w", padx=32)
        self.entry = ctk.CTkEntry(tarjeta, width=316, height=42, show='*', fg_color='#0B0B0E', border_color=self._color, text_color='#22D3EE', justify='center', font=ctk.CTkFont(size=16))
        self.entry.pack(padx=32, pady=(2, 6))
        self.entry.bind("<Return>", lambda _e: self.verify())
        try:
            from ui.widgets.entradas.scs_glyphs import IconoCampo
            IconoCampo(self.user_entry, "USER", self._color).place(x=6, rely=0.5, anchor="w")
            IconoCampo(self.entry, "LOCK", self._color).place(x=6, rely=0.5, anchor="w")
        except Exception:
            pass
        self._mostrando = False
        self._ojo = ctk.CTkButton(
            tarjeta, text="Mostrar", width=64, height=24,
            fg_color="transparent", text_color=GRIS,
            hover_color="#1A1A22", command=self._alternar_clave)
        self._ojo.pack(anchor="e", padx=32)

        self.entry_codigo = ctk.CTkEntry(
            tarjeta, width=316, height=34,
            placeholder_text="Código de recuperación")
        self.entry_nueva = ctk.CTkEntry(
            tarjeta, width=316, height=34, show="*",
            placeholder_text="Contraseña nueva")

        self.label = ctk.CTkLabel(
            tarjeta, text="Validar Credenciales",
            font=ctk.CTkFont(size=11), text_color=GRIS, wraplength=316)
        self.label.pack(pady=(6, 8), fill='x')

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
        self.after(400, self._anillo_guardia)

    def _anillo_guardia(self):
        """Anillo HUD en las tres IA; el guardia gira, reposo quieto."""
        import tkinter as tk
        from PIL import Image, ImageTk
        from ui.widgets.efectos.scs_fx_phantom import AvatarGuardiaHUD
        self._anillos = []
        self._anillo_fotos = []
        for etiqueta, ruta, color, es_guardia in getattr(self, "_ia_etiquetas", []):
            if not etiqueta.winfo_exists():
                continue
            padre = etiqueta.master
            x, y = etiqueta.winfo_x(), etiqueta.winfo_y()
            w, h = etiqueta.winfo_width(), etiqueta.winfo_height()
            lado = 104
            cv = tk.Canvas(padre, width=lado, height=lado,
                           bg="#070709", highlightthickness=0)
            cv.place(x=x + w // 2 - lado // 2, y=y + h // 2 - lado // 2)
            img = Image.open(ruta).convert("RGBA").resize((80, 80))
            foto = ImageTk.PhotoImage(img)
            self._anillo_fotos.append(foto)
            cv.create_image(lado // 2, lado // 2, image=foto)
            tk.Misc.lift(cv)
            anillo = AvatarGuardiaHUD(cv, lado // 2, lado // 2,
                                      radio_ext=46, color=color)
            if not es_guardia:
                anillo.stop()
            self._anillos.append(anillo)

    def _siguiente_frase(self):
        if getattr(self, "_terminal", None) is None or not self._frases:
            return
        if not self.winfo_exists():
            return
        if not getattr(self._terminal, "pausado", False):
            agente, texto = self._frases[self._indice_frase % len(self._frases)]
            self._indice_frase += 1
            try:
                self._terminal.agregar_linea(agente, texto)
            except Exception:
                pass
        self.after(4500, self._siguiente_frase)

    def _sacudir(self, idx=0):
        desplazamientos = [-12, 12, -9, 9, -6, 6, -3, 3, 0]
        if idx < len(desplazamientos):
            offset = desplazamientos[idx]
            self.pack_configure(padx=(20 + offset, 20 - offset))
            self.after(30, lambda: self._sacudir(idx + 1))
        else:
            self.pack_configure(padx=0)

    def _glitch_logo(self, paso=0):
        if not self.winfo_exists():
            return
        etiqueta = getattr(self, "_logo_texto", None)
        if etiqueta is None:
            return
        variantes = ["BIGSHADOW LABS", "B1GSHAD0W LABS",
                      "BIGSHADOW L4BS", "BIGSHADOW LABS"]
        if paso < len(variantes):
            etiqueta.configure(
                text=variantes[paso],
                text_color=self._color if paso % 2 else "white")
            self.after(90, lambda: self._glitch_logo(paso + 1))
        else:
            etiqueta.configure(text="BIGSHADOW LABS", text_color="white")
            self.after(4000, self._glitch_logo)


    def _alternar_clave(self):
        self._mostrando = not self._mostrando
        self.entry.configure(show="" if self._mostrando else "*")
        self._ojo.configure(
            text="Ocultar" if self._mostrando else "Mostrar")


    def _pulso_logo(self, grande=True):
        if not self.winfo_exists():
            return
        try:
            from PIL import Image
            from core.sistema.resource_manager import Images
            tam = 158 if grande else 150
            self._logo_img = ctk.CTkImage(
                Image.open(Images.LOGO_PURO), size=(tam, tam))
            self._logo_etiqueta.configure(image=self._logo_img)
        except Exception:
            return
        self.after(1100, lambda: self._pulso_logo(not grande))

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
            try:
                from ui.widgets.efectos.scs_fx_phantom import (
                    animar_codificacion_campo)
                self.entry.configure(show="")
                animar_codificacion_campo(
                    self.entry, password, callback_fin=self.on_success)
            except Exception:
                self.on_success()
        else:
            self.label.configure(
                text="Acceso denegado. Verifica tus credenciales.",
                text_color="red")
            self._sacudir()

