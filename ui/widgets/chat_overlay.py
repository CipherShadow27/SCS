# ui/widgets/chat_overlay.py — Asistente Trinity, Fase 2 (panel de chat)
#
# Copiar a ui/widgets/chat_overlay.py en SCS. Panel dentro de la misma
# ventana (regla de ventana única): place() abajo a la derecha, sin
# popup. Se abre desde el botón "Preguntar" de la tarjeta del asistente
# con el contexto del aviso ya cargado, o a mano eligiendo la IA.
#
# Integración mínima en dashboard_frame.py, tras crear el asistente:
#
#   from ui.widgets.chat_overlay import ChatOverlay
#   self.chat = ChatOverlay(self.main_area)
#   self.asistente.al_preguntar = lambda ia, texto: self.chat.abrir(ia, texto)
#
# La red corre en un hilo para no congelar la UI del Core2Quad; la
# respuesta se pinta con after() en el hilo principal.

import threading

import customtkinter as ctk

try:
    from brain.chat_brain import ChatTrinity, NOMBRES
except Exception:  # si se prueba suelto fuera de SCS
    ChatTrinity, NOMBRES = None, {"pnx": "PrimeNodeX", "xnx": "XentinelX", "cpx": "CypherX"}

COLORES = {"pnx": "#00ff00", "xnx": "#c86bff", "cpx": "#ff3b30"}


class ChatOverlay:
    def __init__(self, master):
        self.master = master
        self.cerebro = ChatTrinity() if ChatTrinity else None
        self.ia = "pnx"
        self.contexto = ""
        self._panel = None
        self._ocupado = False
        # Cada IA su propia conversación, sin mezclarse.
        self._historiales = {"pnx": "", "xnx": "", "cpx": ""}

    # ---------------------------------------------------------- público
    def abrir(self, ia="pnx", contexto=""):
        if self._panel is not None and self._panel.winfo_exists():
            self._guardar_historial()
        self.ia = ia if ia in COLORES else "pnx"
        self.contexto = contexto or ""
        if self._panel is None or not self._panel.winfo_exists():
            self._crear()
        self._panel.lift()
        self._pintar_selector()
        self._restaurar_historial()
        if self.contexto:
            self._escribir(NOMBRES[self.ia], self.contexto)
            self._escribir("Sistema", "Pregúntame sobre este aviso, o pégame "
                                       "un mensaje sospechoso y lo analizo.")
        self._entrada.focus_set()

    def cerrar(self):
        if self._panel is not None and self._panel.winfo_exists():
            self._panel.destroy()
        self._panel = None

    # ---------------------------------------------------------- interno
    def _crear(self):
        color = COLORES[self.ia]
        panel = ctk.CTkFrame(self.master, width=340, height=440,
                             fg_color="#0d0d0d", corner_radius=10,
                             border_width=1, border_color=color)
        # Elevado sobre el banner inferior y el LED PWR.
        panel.place(relx=1.0, rely=1.0, x=-12, y=-48, anchor="se")
        panel.pack_propagate(False)
        self._panel = panel

        cabecera = ctk.CTkFrame(panel, fg_color="transparent")
        cabecera.pack(fill="x", padx=10, pady=(8, 2))
        self._titulo = ctk.CTkLabel(cabecera, text=NOMBRES[self.ia],
                                    font=ctk.CTkFont(size=13, weight="bold"),
                                    text_color=color)
        self._titulo.pack(side="left")
        ctk.CTkButton(cabecera, text="✕", width=28, height=24,
                      fg_color="transparent", border_width=1,
                      border_color=color, text_color=color,
                      command=self.cerrar).pack(side="right")

        selector = ctk.CTkFrame(panel, fg_color="transparent")
        selector.pack(fill="x", padx=10, pady=2)
        self._botones = {}
        for clave in ("pnx", "xnx", "cpx"):
            boton = ctk.CTkButton(
                selector, text=NOMBRES[clave], width=100, height=24,
                font=ctk.CTkFont(size=11, weight="bold"),
                command=lambda c=clave: self._cambiar_ia(c))
            boton.pack(side="left", expand=True, fill="x", padx=2)
            self._botones[clave] = boton

        self._salida = ctk.CTkTextbox(panel, fg_color="#111111",
                                      text_color="white",
                                      font=ctk.CTkFont(size=12), wrap="word")
        self._salida.pack(fill="both", expand=True, padx=10, pady=6)
        self._salida.configure(state="disabled")

        fila = ctk.CTkFrame(panel, fg_color="transparent")
        fila.pack(fill="x", padx=10, pady=(0, 10))
        self._entrada = ctk.CTkEntry(fila, placeholder_text="Escribe aquí…")
        self._entrada.pack(side="left", expand=True, fill="x", padx=(0, 6))
        self._entrada.bind("<Return>", lambda _e: self._enviar())
        self._btn_enviar = ctk.CTkButton(fila, text="Enviar", width=70,
                                         fg_color=color, text_color="black",
                                         font=ctk.CTkFont(size=11, weight="bold"),
                                         command=self._enviar)
        self._btn_enviar.pack(side="right")

    def _pintar_selector(self):
        if self._panel is None:
            return
        color = COLORES[self.ia]
        self._panel.configure(border_color=color)
        self._titulo.configure(text=NOMBRES[self.ia], text_color=color)
        self._btn_enviar.configure(fg_color=color)
        for clave, boton in self._botones.items():
            if clave == self.ia:
                boton.configure(fg_color=COLORES[clave], text_color="black")
            else:
                boton.configure(fg_color="transparent",
                                text_color=COLORES[clave],
                                border_width=1, border_color=COLORES[clave])

    def _guardar_historial(self):
        try:
            self._historiales[self.ia] = self._salida.get("1.0", "end-1c")
        except Exception:
            pass

    def _restaurar_historial(self):
        self._salida.configure(state="normal")
        self._salida.delete("1.0", "end")
        texto = self._historiales.get(self.ia, "")
        if texto:
            self._salida.insert("end", texto)
            self._salida.see("end")
        self._salida.configure(state="disabled")

    def _cambiar_ia(self, clave):
        if clave == self.ia:
            return
        self._guardar_historial()
        self.ia = clave
        self.contexto = ""
        self._pintar_selector()
        self._restaurar_historial()

    def _escribir(self, quien, texto):
        # La nube responde en markdown; la caja es texto plano.
        texto = texto.replace("**", "").replace("## ", "").replace("# ", "")
        self._salida.configure(state="normal")
        self._salida.insert("end", f"{quien}: {texto}\n\n")
        self._salida.see("end")
        self._salida.configure(state="disabled")

    def _enviar(self):
        if self._ocupado:
            return
        mensaje = self._entrada.get().strip()
        if not mensaje:
            return
        # ROLES-BD-V1: chat.use para todos los roles; comandos según
        # chat.commands (VIGÍA solo /ayuda, respuesta local).
        try:
            from core import sesion as _sesion_roles
            if not _sesion_roles.tiene_permiso("chat.use"):
                self._entrada.delete(0, "end")
                self._escribir("Tú", mensaje)
                self._escribir("Sistema", "Requiere VIGÍA: tu rol no "
                                          "tiene chat.")
                return
            if mensaje.startswith("/"):
                comando = mensaje.split()[0].lower()
                if not _sesion_roles.puede_comando_chat(comando):
                    self._entrada.delete(0, "end")
                    self._escribir("Tú", mensaje)
                    self._escribir(
                        "Sistema",
                        "Comando no disponible para tu rol. "
                        "Prueba /ayuda.")
                    return
                if comando == "/ayuda":
                    self._entrada.delete(0, "end")
                    self._escribir("Tú", mensaje)
                    self._escribir(
                        NOMBRES[self.ia],
                        "Comandos delegantes: /engaño /salud /plan /estado /malware /ayuda. "
                        "Comandos según tu rol: /ayuda"
                        + (" y los de tu módulo." if _sesion_roles
                           .tiene_permiso("chat.commands", "total")
                           else " (solo lectura: preguntas, sin "
                                "ejecutar)."))
                    return
        except Exception:
            pass
        # IA-COLECTIVA-V2 comandos locales delegantes, sin nube ni root.
        if mensaje.startswith("/"):
            try:
                from core import pnx_bridge as _bus
                from core import sesion as _ses
                _r=_bus.responder_comando(self.ia,mensaje,
                    puede_ejecutar=_ses.tiene_permiso("modules.run"))
            except Exception:
                _r=None
            if _r:
                self._entrada.delete(0,"end"); self._escribir("Tú",mensaje)
                self._escribir(NOMBRES[self.ia],_r["respuesta"])
                if _r.get("delega") and _r["delega"]!=self.ia:
                    self._guardar_historial(); self.ia=_r["delega"]
                    self._pintar_selector(); self._restaurar_historial()
                    self._escribir(NOMBRES[self.ia],"Te recibo. Seguimos desde aqui, sin perder el hilo.")
                return
        self._entrada.delete(0, "end")
        self._escribir("Tú", mensaje)
        if self.cerebro is None:
            self._escribir("Sistema", "Falta brain/chat_brain.py.")
            return
        self._ocupado = True
        self._btn_enviar.configure(state="disabled", text="…")
        ia, contexto = self.ia, self.contexto

        def trabajar():
            respuesta = self.cerebro.responder(ia, mensaje, contexto)
            try:
                self.master.after(0, lambda: self._recibir(ia, respuesta))
            except Exception:
                pass

        threading.Thread(target=trabajar, daemon=True).start()

    def _recibir(self, ia, respuesta):
        self._ocupado = False
        # Cada IA su propia conversación, sin mezclarse.
        self._historiales = {"pnx": "", "xnx": "", "cpx": ""}
        if self._panel is None or not self._panel.winfo_exists():
            return
        self._btn_enviar.configure(state="normal", text="Enviar")
        self._escribir(NOMBRES[ia], respuesta)
