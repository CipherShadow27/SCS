"""CPX: pantalla."""
from .base import *
from .ejecucion import CPXEjecucion
from .plan import CPXPlan
from .controles import CPXControles


class CypherXFrame(CPXEjecucion, CPXPlan, CPXControles, ctk.CTkFrame):
    """Pantalla de CypherX: defensa / seguridad. Cypher protege."""

    # Scripts reales de Fase 1 (ver core/scripts_fase1.py).
    # CypherX es un solo script homologado.
    # Lectura: bash directo, sin root.
    # Acción: confirmación en esta pantalla + pkexec (ventana
    # gráfica de contraseña) + script + modo + --confirmar.
    SCRIPTS = ["scs_cpx_guard.sh"]
    MODOS_LECTURA = ("status", "analyze")
    MODOS_ACCION = {
        "lockdown": ("Contención", "Cierra todo el tráfico salvo loopback, Tor y DNS. Te quedas sin navegación normal."),
        "patch": ("Actualización", "Solo permite DNS, HTTP y HTTPS para actualizar el sistema."),
        "blackout": ("Antiscan", "Activa reglas contra escaneo de puertos y ping repetido."),
        "maltego": ("Maltego", "Permite DNS, HTTP, HTTPS y Tor para operar Maltego."),
        "ghost": ("Ghost", "Permite DNS, Tor, Privoxy, HTTP y HTTPS para navegación Ghost."),
        "hunt": ("Intrusos", "Busca IPs de tu blacklist conectadas y las banea en INPUT."),
        "mask": ("Cambiar MAC", "Baja tu interfaz, cambia la MAC al azar y la vuelve a subir. La red se corta un momento."),
        "stand_down": ("Desactivar", "Borra todas las reglas y deja el firewall abierto. Sin protección."),
    }

    def __init__(self, master, theme=None, show_frame_callback=None, asistente=None, **kwargs):
        super().__init__(master, fg_color="#0a0a0a", **kwargs)
        self.theme = theme
        self.show_frame_callback = show_frame_callback
        self.asistente = asistente  # AsistenteTrinity del dashboard, o None si no está
        if self.asistente is None:
            self.asistente = self._buscar_asistente()
        self.color = _color_perfil(theme)
        self.cola = queue.Queue()
        self.ejecutando = False

        # XNX-CPX-4-SECCIONES-V1 rejilla fija, ninguna zona desaparece.
        for _c, _w in enumerate((29, 15, 21, 35)):
            self.grid_columnconfigure(_c, weight=_w, uniform='ia4')
        self.grid_rowconfigure(2, weight=46, uniform='ia4r')
        self.grid_rowconfigure(4, weight=38, uniform='ia4r')

        # Encabezado centrado, como en Génesis: imagen, nombre,
        # rol, y chips de script / canal / estado.
        encabezado = ctk.CTkFrame(self, fg_color="transparent")
        encabezado.grid(row=0, column=0, columnspan=4, sticky="ew", padx=16, pady=(6, 0))
        self._foto_main = None
        lbl_img = ctk.CTkLabel(encabezado, text="●", font=ctk.CTkFont(size=32, weight="bold"), text_color="#ff6b60")
        lbl_img.pack()
        if Image is not None:
            for base in [Path(__file__).resolve().parents[3], Path.cwd()]:
                ruta_img = base / "assets/images/trinityox/cpx/main_cpx.png"
                if ruta_img.is_file():
                    try:
                        img_main = Image.open(ruta_img).convert("RGBA")
                        img_main.thumbnail((128, 128))  # OPT-P2-V1
                        self._foto_main = ctk.CTkImage(light_image=img_main, dark_image=img_main, size=(64, 64))
                        lbl_img.configure(image=self._foto_main, text="")
                        break
                    except Exception:
                        pass
        ctk.CTkLabel(
            encabezado, text="CypherX  [CPX]",
            font=ctk.CTkFont(size=22, weight="bold"), text_color="#ff6b60",
        ).pack()
        ctk.CTkLabel(
            encabezado, text="Defensa / seguridad  ·  Protegiendo la manada con garras digitales",
            font=ctk.CTkFont(size=13), text_color="gray",
        ).pack()
        fila_chips = ctk.CTkFrame(encabezado, fg_color="transparent")
        fila_chips.pack(pady=(6, 2))
        ctk.CTkLabel(
            fila_chips, text="MODO: Lectura + root",
            font=ctk.CTkFont(family="JetBrains Mono", size=10), text_color="#ff6b60",
        ).pack(side="left", padx=8)
        ctk.CTkLabel(
            fila_chips, text="CANAL: Seguro",
            font=ctk.CTkFont(family="JetBrains Mono", size=10), text_color="gray",
        ).pack(side="left", padx=8)
        self.lbl_chip_estado = ctk.CTkLabel(
            fila_chips, text="● EN ESPERA",
            font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"), text_color="gray",
        )
        self.lbl_chip_estado.pack(side="left", padx=8)

        # Barra de la terminal, como en Cerberus, con reloj en vivo.
        barra_term = ctk.CTkFrame(self, fg_color="transparent")
        barra_term.grid(row=1, column=0, columnspan=2, sticky="ew", padx=(16, 6), pady=(2, 4))
        for _color_punto in ("#00ff00", "#c86bff", "#ff3b30"):
            ctk.CTkLabel(
                barra_term, text="●",
                font=ctk.CTkFont(family="JetBrains Mono", size=11),
                text_color=_color_punto,
            ).pack(side="left", padx=(0, 4))
        ctk.CTkLabel(
            barra_term, text="  CYPHERX_CORE // TERMINAL",
            font=ctk.CTkFont(family="JetBrains Mono", size=11), text_color="gray",
        ).pack(side="left")
        self.lbl_reloj = ctk.CTkLabel(
            barra_term, text="", font=ctk.CTkFont(family="JetBrains Mono", size=11),
            text_color="#ff6b60",
        )
        self.lbl_reloj.place(relx=0.5, rely=0.5, anchor="center")
        self.after(200, self._actualizar_reloj)

        self.terminal = ctk.CTkTextbox(
            self, font=("JetBrains Mono", 13),
            fg_color="black", text_color="#ff6b60",
            border_width=1, border_color="#ff0000",
        )
        self.terminal.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=(16, 6))
        # Banner inicial centrado, no a la izquierda.
        self.terminal.tag_config("centro", justify="center")
        self.terminal.insert("0.0", "════════  CypherX // TERMINAL  ════════\nCypherX listo. Pulsa Inicializar.\nroot@shadowcore:~$ _\n")
        self.terminal.tag_add("centro", "1.0", "4.0")
        self.terminal.configure(state="disabled")

        # Pulso en vivo bajo la terminal, como en Génesis.
        self._pulso_t = 0.0
        self._pulso_puntos = [14] * 127
        self._pulso_color = "#ff6b60"
        self.canvas_pulso = tk.Canvas(
            self, width=760, height=28, bg="black",
            highlightthickness=1, highlightbackground="#ff6b60",
        )
        self.canvas_pulso.grid(row=3, column=0, columnspan=2, sticky="ew", padx=(16, 6), pady=(4, 0))
        self.after(200, self._animar_pulso)

        # XNX-CPX-4-SECCIONES-V1 zona 4 acciones, pestana Root separada.
        self.zona_acciones = ctk.CTkFrame(self, fg_color="transparent")
        self.zona_acciones.grid(row=4, column=3, sticky="nsew", padx=(6, 16), pady=(8, 10))
        ctk.CTkLabel(self.zona_acciones, text="⬢ PANEL // CONTROL ⬢",
            font=ctk.CTkFont(size=13, weight="bold"), text_color="#ff6b60").pack(anchor="w", pady=(0, 4))
        self._tabs_acciones = ctk.CTkTabview(self.zona_acciones, fg_color="transparent")
        self._tabs_acciones.pack(fill="both", expand=True)
        self._tab_acciones = self._tabs_acciones.add("Acciones")
        self._tab_revisiones = self._tabs_acciones.add("Revisiones")
        self._tab_root = self._tabs_acciones.add("Root")
        self._tab_root_scroll = ctk.CTkScrollableFrame(self._tab_root, fg_color="transparent")
        self._tab_root_scroll.pack(fill="both", expand=True)
        # CPX-ACCIONES-SCROLL-V1 Acciones con desplazamiento: ningun boton cortado.
        self._tab_acciones_scroll = ctk.CTkScrollableFrame(
            self._tab_acciones, fg_color="transparent")
        self._tab_acciones_scroll.pack(fill="both", expand=True)
        fila = ctk.CTkFrame(self._tab_acciones_scroll, fg_color="transparent")
        fila.pack(fill="x", expand=True)

        self.boton = ctk.CTkButton(
            fila,
            text="▶  Inicializar ECM" if _permiso("modules.run")
            else "Requiere RUNNER",
            fg_color=self.color, text_color="black",
            font=ctk.CTkFont(size=13, weight="bold"),
            state="normal" if _permiso("modules.run") else "disabled",
            command=self.ejecutar,
        )
        self.boton.pack(fill="x", pady=3)

        ctk.CTkButton(
            fila, text="Limpiar terminal", fg_color="transparent",
            border_width=1, border_color=self.color, command=self.limpiar,
        ).pack(fill="x", pady=3)

        # Modos de lectura del único script de CypherX.
        # Inicializar corre estado, como "Activar Protocolo BSL".
        self.botones_modo = []
        for etiqueta, modo in [("Análisis", "analyze")]:
            b = ctk.CTkButton(
                fila, text=etiqueta, fg_color="transparent",
                border_width=1, border_color=self.color,
                state="normal" if _permiso("modules.run") else "disabled",
                command=lambda m=modo: self.ejecutar(modo=m),
            )
            b.pack(fill="x", pady=3)
            self.botones_modo.append(b)

        self.botones_trinity = []
        for _etiqueta, _bundle in [("Auditoría CPX", "cpx_audit"), ("Malware", "cpx_malware")]:
            _b = ctk.CTkButton(
                fila, text=_etiqueta if _permiso("modules.run") else _etiqueta + " · Requiere RUNNER",
                fg_color="transparent", border_width=1, border_color=self.color,
                state="normal" if _permiso("modules.run") else "disabled",
                command=lambda b=_bundle: self.ejecutar_auditoria_trinity(b))
            _b.pack(fill="x", pady=3); self.botones_trinity.append(_b)
        self.estado = ctk.CTkLabel(fila, text="En espera", text_color="gray")
        self.estado.pack(fill="x", pady=(6, 2))

        # Acciones con root: primero confirmación en esta misma
        # pantalla, luego pkexec pide la contraseña en su ventana.
        fila_acc = ctk.CTkFrame(self._tab_root_scroll, fg_color="transparent")
        fila_acc.pack(fill="x")
        ctk.CTkLabel(
            fila_acc, text="Root · solo FIXER · confirmacion + pkexec",
            font=ctk.CTkFont(family="JetBrains Mono", size=11),
            text_color="#ff6b60",
        ).pack(anchor="w", pady=(0, 6))
        self.botones_accion = []
        for modo, (etiqueta, _desc) in self.MODOS_ACCION.items():
            b = ctk.CTkButton(
                fila_acc, text=etiqueta, width=240, fg_color="transparent",
                border_width=1, border_color=self.color,
                state="normal" if _permiso("scripts.root") else "disabled",
                command=lambda m=modo: self.pedir_confirmacion(m),
            )
            b.pack(fill="x", pady=3)
            self.botones_accion.append(b)

        # Panel de confirmación dentro de la misma ventana.
        self._modo_pendiente = None
        self.panel_confirm = ctk.CTkFrame(
            self._tab_root_scroll, fg_color="#1a0505", border_width=1, border_color="#ff0000")
        self.panel_confirm.pack(fill="x", pady=(8, 0))
        self.lbl_confirm = ctk.CTkLabel(
            self.panel_confirm, text="", justify="left", wraplength=260,
            text_color="#ffb3ab")
        self.lbl_confirm.pack(anchor="w", padx=12, pady=10)
        ctk.CTkButton(
            self.panel_confirm, text="Cancelar", fg_color="transparent",
            border_width=1, border_color="gray", command=self.cancelar_accion,
        ).pack(fill="x", padx=8, pady=4)
        ctk.CTkButton(
            self.panel_confirm, text="Confirmar y pedir root",
            fg_color=self.color, text_color="black",
            font=ctk.CTkFont(weight="bold"), command=self.confirmar_accion,
        ).pack(fill="x", padx=8, pady=4)
        self.panel_confirm.pack_forget()
        if not _permiso("scripts.root"):
            ctk.CTkLabel(
                self._tab_root_scroll, text="Acciones root: Requiere FIXER",
                font=ctk.CTkFont(family="JetBrains Mono", size=11),
                text_color="gray", wraplength=260, justify="left").pack(anchor="w", pady=(6, 0))


        # XNX-CPX-4-SECCIONES-V1 plan zona 2, chat Deck zona 3, catalogo sin duplicados.
        self.botones_catalogo=[]; self._ultimo_evento_colectivo=None
        from ui.widgets.ia.ia_4_secciones import IAPlanPanel, IADeckChat
        self.panel_plan=IAPlanPanel(self,nombre="CypherX",color="#ff6b60",
            on_plan=self.pedir_plan_pnx,
            on_explicar=lambda paso=None: self._explicar_plan_pnx(paso),
            on_accion=lambda accion: self._accion_plan_pnx_flotante(accion))
        self.panel_plan.grid(row=2,column=2,columnspan=2,rowspan=2,sticky="nsew",padx=(6,16))
        self.boton_plan_pnx=self.panel_plan.boton_plan
        self.chat_deck=IADeckChat(self,ia="cpx",nombre="CypherX",
            deck="CypherX-Deck",color="#ff6b60")
        self.chat_deck.grid(row=4,column=0,columnspan=3,sticky="nsew",padx=(16,6),pady=(8,10))
        ctk.CTkButton(fila,text="Historial",fg_color="transparent",
            border_width=1,border_color=self.color,
            command=self.abrir_chat_deck).pack(fill="x",pady=3)
        _rev=ctk.CTkScrollableFrame(self._tab_revisiones,fg_color="transparent")
        _rev.pack(fill="both",expand=True)
        ctk.CTkLabel(self._tab_root_scroll,text="Root solo FIXER: confirmacion en pantalla y pkexec pide la contrasena. SCS nunca la ve.",
            font=ctk.CTkFont(size=11),text_color="gray",wraplength=260,
            justify="left").pack(anchor="w",pady=(0,6))
        try:
            from TrinityOX.pnx.core.pnx_bridge import catalogo as _catalogo_colectivo
            _entradas=_catalogo_colectivo("cpx")
        except Exception:
            _entradas=[]
        for _e in _entradas:
            if _e[0] in ('cpx_estado', 'cpx_malware'): continue
            _perm=_e[6]; _ok=_permiso(_perm)
            _req="FIXER" if _perm=="scripts.root" else "GHOST" if _perm=="lab.execute" else "RUNNER"
            _padre=self._tab_root_scroll if _perm in ("lab.execute","scripts.root") else _rev
            _b=ctk.CTkButton(_padre,text=(_e[2]+"\n"+_e[3]) if _ok else (_e[2]+"\nRequiere "+_req),
                width=240,height=42,fg_color="transparent",border_width=1,
                border_color=self.color,font=ctk.CTkFont(size=10),
                state="normal" if _ok else "disabled",
                command=lambda k=_e[0]: self.ejecutar_catalogo(k))
            _b.pack(fill="x",pady=2); self.botones_catalogo.append(_b)
        # CARGA-CERBERUS-V1 si el overlay ya pinto el
        # historial, no repintar al mostrar la pantalla.
        self.after(300, lambda: None if getattr(
            self, "_deck_carga_cerberus", False)
            else self.abrir_chat_deck())
        # DIAG-PANEL-CHAT-V1 panel antes de mostrar la
        # pantalla: after(700) quedaba detras del pintado
        # del historial (after 300) y se veia a medias
        # varios segundos. Directo = sin destello.
        try:
            self._panel_control_personalidad()
        except Exception:
            self.after(700, self._panel_control_personalidad)
        self.after(100, self._revisar_cola)

    # OPT-P0-V1 visibilidad: oculta duerme, visible despierta.
    def activar_opt(self):
        if getattr(self, "_opt_activa", True):
            self._opt_activa = True
            return
        self._opt_activa = True
        self._opt_gen = getattr(self, "_opt_gen", 0) + 1
        self._actualizar_reloj()
        self._animar_pulso()
        _sync = getattr(self, "_sincronizar_clones", None)
        if _sync is not None:
            _sync()

    def desactivar_opt(self):
        self._opt_activa = False
        self._opt_gen = getattr(self, "_opt_gen", 0) + 1

    def _actualizar_reloj(self, _gen=None):
        if _gen is not None and _gen != getattr(self, "_opt_gen", 0):
            return
        if not getattr(self, "_opt_activa", True):
            return
        if not self.winfo_exists():
            return
        try:
            self.lbl_reloj.configure(text=datetime.now().strftime("%H:%M:%S"))
        except Exception:
            pass
        self.after(1000, lambda g=getattr(self, '_opt_gen', 0): self._actualizar_reloj(g))

    def _animar_pulso(self, _gen=None):
        if _gen is not None and _gen != getattr(self, "_opt_gen", 0):
            return
        if not getattr(self, "_opt_activa", True):
            return
        # XNX-CPX-4-SECCIONES-V1 pulso = CPU/RAM reales del script o sistema.
        if not self.winfo_exists():
            return
        try:
            from ui.widgets.ia.ia_4_secciones import recursos
            cpu_h, ram_h, cpu_s, ram_s = recursos()
            ejecutando = bool(getattr(self, "ejecutando", False)) or ram_h > 0
            cpu = cpu_h if ejecutando else cpu_s
            ram = min(ram_h / 4.0, 100.0) if ejecutando else ram_s
            if not hasattr(self, "_pulso_cpu"):
                self._pulso_cpu = [0.0] * 90
                self._pulso_ram = [0.0] * 90
            self._pulso_cpu.append(cpu); self._pulso_cpu.pop(0)
            self._pulso_ram.append(ram); self._pulso_ram.pop(0)
            w = max(self.canvas_pulso.winfo_width(), 200)
            h = max(self.canvas_pulso.winfo_height(), 24)
            self.canvas_pulso.delete("all")
            for serie, col in ((self._pulso_ram, "#ffb020"),
                               (self._pulso_cpu, self._pulso_color)):
                coords = []
                for i, valor in enumerate(serie):
                    coords.extend([i * w / (len(serie) - 1),
                                   h - 2 - (h - 18) * min(valor, 100.0) / 100.0])
                self.canvas_pulso.create_line(coords, fill=col, width=1)
            texto = ("CPU script %.0f%% · RAM %.0f MiB" % (cpu_h, ram_h)
                     if ejecutando else
                     "CPU %.0f%% · RAM %.0f%%" % (cpu_s, ram_s))
            _tid = self.canvas_pulso.create_text(
                w - 6, 1, anchor="ne", text=texto, fill="#e8e8e8",
                font=("JetBrains Mono", 9, "bold"))
            _bb = self.canvas_pulso.bbox(_tid)
            if _bb:
                _fondo = self.canvas_pulso.create_rectangle(
                    _bb[0] - 4, _bb[1] - 1, _bb[2] + 4, _bb[3] + 1,
                    fill="#0a0a0a", outline="#444444")
                self.canvas_pulso.tag_lower(_fondo, _tid)
        except Exception:
            pass
        self.after(500, lambda g=getattr(self, '_opt_gen', 0): self._animar_pulso(g))

    def pedir_confirmacion(self, modo):
        """Muestra el panel de confirmación. No ejecuta nada todavía."""
        if (self.ejecutando or _coord_ocupado(self) or modo not in self.MODOS_ACCION
                or not _permiso("scripts.root")):
            return
        etiqueta, descripcion = self.MODOS_ACCION[modo]
        self._modo_pendiente = modo
        self.lbl_confirm.configure(
            text=f"CypherX va a ejecutar: {etiqueta}.\n{descripcion}\n"
                 "Al confirmar, pkexec abrirá la ventana de contraseña.")
        self.panel_confirm.pack(fill="x", pady=(8, 0))
        self._escribir(f"\n> Acción pendiente de confirmación: {etiqueta}\n")

    def cancelar_accion(self):
        self._modo_pendiente = None
        self.panel_confirm.pack_forget()
        self._escribir("> Acción cancelada. No se ejecutó nada.\n")
        self.estado.configure(text="En espera", text_color="gray")

    def confirmar_accion(self):
        modo = self._modo_pendiente
        self._modo_pendiente = None
        self.panel_confirm.pack_forget()
        if modo is None or self.ejecutando or not _permiso("scripts.root"):
            return
        if not _pkexec_disponible():
            self._escribir("> [!!] pkexec no está instalado. Instala policykit-1.\n")
            self.estado.configure(text="Falta pkexec", text_color="red")
            return
        self.ejecutando = _coord_tomar(self)
        self.boton.configure(state="disabled", text="Ejecutando...")
        for b in getattr(self, "botones_modo", []) + getattr(self, "botones_accion", []):
            b.configure(state="disabled")
        self.estado.configure(text="Esperando contraseña...", text_color="orange")
        self.lbl_chip_estado.configure(text="● EJECUTANDO…", text_color="orange")
        self._escribir("> Confirmado. Esperando ventana de contraseña de pkexec...\n")
        threading.Thread(target=self._hilo, args=(modo, True), daemon=True).start()

    def _buscar_asistente(self):
        """Busca el asistente subiendo por los padres (main_area -> dashboard).
        Si el dashboard es viejo y no lo pasa, devuelve None y al primer
        error se crea uno propio, para que el aviso sí salga."""
        try:
            padre = self.master
            for _ in range(5):
                if padre is None:
                    break
                a = getattr(padre, "asistente", None)
                if a is not None:
                    return a
                padre = getattr(padre, "master", None)
        except Exception:
            pass
        return None


# Alias por compatibilidad con el dashboard antiguo.
CPXFrame = CypherXFrame


def main():
    ctk.set_appearance_mode("dark")
    app = ctk.CTk()
    app.geometry("900x560")
    app.title("CypherX · SCS")
    CypherXFrame(app).pack(fill="both", expand=True)
    app.mainloop()


if __name__ == "__main__":
    main()
