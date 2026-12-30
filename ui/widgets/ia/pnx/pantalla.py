"""PNX: pantalla de 4 secciones."""
from .base import *
from .ejecucion import PNXEjecucion
from .plan import PNXPlan
from .controles import PNXControles


class PrimeNodeXFrame(PNXPlan, PNXEjecucion, PNXControles, ctk.CTkFrame):
    """Pantalla de PrimeNodeX: defensa / seguridad. Cypher protege."""

    # Scripts reales de Fase 1 (ver core/scripts_fase1.py).
    # PrimeNodeX analiza la tostadora y deja un plan.
    # Todo lectura, sin root: estado, discos, actualizaciones,
    # servicios. Inicializar corre estado, como "Analizar la
    # tostadora" de Génesis.
    SCRIPTS = ["scs_pnx_analyze_system.sh"]
    MODOS_LECTURA = ("status", "disks", "updates", "services")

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

        # PNX-4-SECCIONES-VISUAL-V1 rejilla fija, ninguna zona desaparece.
                # PNX-AJUSTE-FINAL-VISUAL-V3 plan mas ancho (terminal 44, plan 56)
        for _c, _w in enumerate((29, 15, 21, 35)):
            self.grid_columnconfigure(_c, weight=_w, uniform='pnx4')
        self.grid_rowconfigure(2, weight=46, uniform='pnx4r')  # PNX-AJUSTE-FINAL-VISUAL-V3 plan mas alto
        self.grid_rowconfigure(4, weight=38, uniform='pnx4r')

        # Encabezado centrado, como en Génesis: imagen, nombre,
        # rol, y chips de script / canal / estado.
        encabezado = ctk.CTkFrame(self, fg_color="transparent")
        encabezado.grid(row=0, column=0, columnspan=4, sticky="ew", padx=16, pady=(6, 0))
        self._foto_main = None
        lbl_img = ctk.CTkLabel(encabezado, text="●", font=ctk.CTkFont(size=32, weight="bold"), text_color="#4dff88")
        lbl_img.pack()
        if Image is not None:
            for base in [Path(__file__).resolve().parents[4], Path.cwd()]:
                ruta_img = base / "assets/images/trinityox/pnx/main_pnx.png"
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
            encabezado, text="PrimeNodeX  [PNX]",
            font=ctk.CTkFont(size=22, weight="bold"), text_color="#4dff88",
        ).pack()
        ctk.CTkLabel(
            encabezado, text="Lógica / arquitectura  ·  Protegiendo la manada con garras digitales",
            font=ctk.CTkFont(size=13), text_color="gray",
        ).pack()
        fila_chips = ctk.CTkFrame(encabezado, fg_color="transparent")
        fila_chips.pack(pady=(6, 2))
        ctk.CTkLabel(
            fila_chips, text="MODO: Lectura",
            font=ctk.CTkFont(family="JetBrains Mono", size=10), text_color="#4dff88",
        ).pack(side="left", padx=8)
        ctk.CTkLabel(
            fila_chips, text="CANAL: Análisis",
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
            barra_term, text="  PRIMENODEX_CORE // TERMINAL",
            font=ctk.CTkFont(family="JetBrains Mono", size=11), text_color="gray",
        ).pack(side="left")
        self.lbl_reloj = ctk.CTkLabel(
            barra_term, text="", font=ctk.CTkFont(family="JetBrains Mono", size=11),
            text_color="#4dff88",
        )
        self.lbl_reloj.place(relx=0.5, rely=0.5, anchor="center")  # PNX-4-SECCIONES-AJUSTE-V2 reloj centrado
        self.after(200, self._actualizar_reloj)

        self.terminal = ctk.CTkTextbox(
            self, font=("JetBrains Mono", 13),
            fg_color="black", text_color="#4dff88",
            border_width=1, border_color="#00cc00",
        )
        self.terminal.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=(16, 6))
        # Banner inicial centrado, no a la izquierda.
        self.terminal.tag_config("centro", justify="center")
        self.terminal.insert("0.0", "════════  PrimeNodeX // TERMINAL  ════════\nPrimeNodeX listo. Pulsa Inicializar.\nroot@shadowcore:~$ _\n")
        self.terminal.tag_add("centro", "1.0", "4.0")
        self.terminal.configure(state="disabled")

        # Pulso en vivo bajo la terminal, como en Génesis.
        self._pulso_t = 0.0
        self._pulso_puntos = [14] * 127
        self._pulso_color = "#4dff88"
        self.canvas_pulso = tk.Canvas(
            self, width=760, height=28, bg="black",
            highlightthickness=1, highlightbackground="#4dff88",
        )
        self.canvas_pulso.grid(row=3, column=0, columnspan=2, sticky="ew", padx=(16, 6), pady=(4, 0))
        self.after(200, self._animar_pulso)

        # PNX-4-SECCIONES-VISUAL-V1 zona 4 acciones, max 5 sin duplicados.
        self.zona_acciones = ctk.CTkFrame(self, fg_color="transparent")
        self.zona_acciones.grid(row=4, column=3, sticky="nsew", padx=(6, 16), pady=(8, 10))
        ctk.CTkLabel(self.zona_acciones, text="⬢ PANEL // CONTROL ⬢",
            font=ctk.CTkFont(size=13, weight="bold"), text_color="#4dff88").pack(anchor="w", pady=(0, 6))
        # PANEL-PNX-LIMPIO-V1 solo Acciones + Root, como XNX.
        self._tabs_acciones = ctk.CTkTabview(self.zona_acciones, fg_color="transparent")
        self._tabs_acciones.pack(fill="both", expand=True)
        self._tab_acciones = self._tabs_acciones.add("Acciones")
        self._tab_root = self._tabs_acciones.add("Root")
        self._tab_root_scroll = ctk.CTkScrollableFrame(self._tab_root, fg_color="transparent")
        self._tab_root_scroll.pack(fill="both", expand=True)
        fila = ctk.CTkFrame(self._tab_acciones, fg_color="transparent")
        fila.pack(fill="x")

        self.boton = ctk.CTkButton(
            fila,
            text="▶  Inicializar BIO-CHASSIS" if _permiso("modules.run")
            else "Requiere RUNNER",
            fg_color=self.color, text_color="black",
            font=ctk.CTkFont(size=13, weight="bold"),
            state="normal" if _permiso("modules.run") else "disabled",
            command=self.ejecutar,
        )
        self.boton.configure(width=240)
        # PANEL-PNX-LIMPIO-V1 Inicializar BIO-CHASSIS vive en
        # Génesis («Analizar la tostadora» / flotante de guardia),
        # no en esta pantalla. Objeto sin empaquetar: ejecutar()
        # sigue disponible desde Génesis sin romper referencias.

        self._detalle_visible = False  # PNX-PLAN-VISIBLE-V1
        ctk.CTkButton(
            fila, text="Limpiar terminal", fg_color="transparent",
            border_width=1, border_color=self.color,
            command=self.limpiar, width=240,
        ).pack(anchor="w", pady=3)

        self.botones_modo = []  # TRINITY-SCRIPTS-V1: Inicializar incluye discos/actualizaciones/servicios

        self.estado = ctk.CTkLabel(fila, text="En espera", text_color="gray")
        self.estado.pack_forget()  # PNX-4-SECCIONES-AJUSTE-V2 sin texto bajo Limpiar; estado en chip/plan

        # SALUD-MANADA-PNX-V1: chequeos PNX sin root + SMART FIXER.
        fila_salud = ctk.CTkFrame(self._tab_acciones, fg_color="transparent")
        fila_salud.pack(fill="x")
        self.botones_salud = []
        self._smart_confirmar = False
        for etiqueta, clave in [("Salud de la manada", "plan")]:  # PNX-UNIFICADO-V1 3 acciones
            b = ctk.CTkButton(
                fila_salud, text=etiqueta, fg_color="transparent",
                border_width=1, border_color=self.color,
                state="normal" if _permiso("modules.run") else "disabled",
                command=lambda c=clave: self.ejecutar_salud(c))
            b.configure(width=240)
            b.pack(anchor="w", pady=3)
            self.botones_salud.append(b)
        # PANEL-PNX-LIMPIO-V1 SMART es la acción root real de
        # PNX: vive en Root, solo FIXER con pkexec.
        self.boton_smart = ctk.CTkButton(
            self._tab_root_scroll,
            text="SMART completo" if _permiso("scripts.root")
            else "SMART · Requiere FIXER",
            fg_color="transparent", border_width=1,
            border_color=self.color,
            state="normal" if _permiso("scripts.root") else "disabled",
            command=lambda: self.ejecutar_salud("smart_full"))
        self.boton_smart.configure(width=240)
        self.boton_smart.pack(fill="x", pady=3)
        ctk.CTkButton(fila_salud, text="Historial", fg_color="transparent",
            border_width=1, border_color=self.color,
            width=240, command=lambda: self.abrir_chat_pnx()).pack(anchor="w", pady=3)
        self.botones_salud.append(self.boton_smart)


        # PNX-UNIFICADO-V1 panel guiado sustituye catalogo duplicado.
        self.botones_catalogo=[]; self._ultimo_evento_colectivo=None
        self.boton_plan_pnx=None
        try:
            from ui.widgets.ia.pnx.plan_guiado import PNXGuidedAuditFrame
            self.panel_guiado=PNXGuidedAuditFrame(
                self, on_explicar=self.pedir_plan_pnx,
                on_detalle=self._ver_detalle,
                on_accion=self._accion_plan_pnx,
                on_automatizar=self._automatizar_pnx,
                puede_ejecutar=_permiso("modules.run"))
            self.panel_guiado.grid(row=2, column=2, columnspan=2, rowspan=2, sticky="nsew", padx=(6, 16))  # PNX-4-SECCIONES-AJUSTE-V2 plan parejo con terminal
            # PNX-LAYOUT-PERSISTENCIA-V1 zona C alterna plan/Deck.
            self.chat_amplio=None; self._plan_actual=None; self._paso_chat=None
            try:
                from ui.widgets.ia.pnx.chat_amplio import PNXChatAmplio
                self.chat_amplio=PNXChatAmplio(self,on_volver=self._volver_plan)
                self.chat_amplio.grid(row=4, column=0, columnspan=3, sticky="nsew", padx=(16, 6), pady=(8, 10))
                pass  # PNX-4-SECCIONES-VISUAL-V1 chat siempre visible
            except Exception:
                self.chat_amplio=None
            self._restaurar_expediente()
            # DIAG-PANEL-CHAT-V1 Deck con expediente e
            # historial al entrar, como XNX/CPX: sin esto
            # PNX arrancaba limpio y no guardaba mensajes.
            self.abrir_chat_pnx()
        except Exception:
            self.panel_guiado=None
        self.after(100, self._revisar_cola)
        # DIAG-PANEL-CHAT-V1 panel antes de mostrar la
        # pantalla: after(700) quedaba detras del pintado
        # del historial (after 300) y se veia a medias
        # varios segundos. Directo = sin destello.
        try:
            self._panel_control_personalidad()
        except Exception:
            self.after(700, self._panel_control_personalidad)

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
        # PNX-4-SECCIONES-AJUSTE-V2 pulso = recursos reales, sin aleatorio.
        # Verde: CPU del script en turno (o del sistema en reposo).
        # Ambar: RAM del script en MiB escalada / RAM del sistema %.
        if not self.winfo_exists():
            return
        try:
            cpu_h, ram_h, cpu_s, ram_s = _pnx_recursos()
            ejecutando = bool(getattr(self, 'ejecutando', False)) or ram_h > 0
            cpu = cpu_h if ejecutando else cpu_s
            ram = min(ram_h / 4.0, 100.0) if ejecutando else ram_s
            if not hasattr(self, '_pulso_cpu'):
                self._pulso_cpu = [0.0] * 90
                self._pulso_ram = [0.0] * 90
            self._pulso_cpu.append(cpu); self._pulso_cpu.pop(0)
            self._pulso_ram.append(ram); self._pulso_ram.pop(0)
            w = max(self.canvas_pulso.winfo_width(), 200)
            h = max(self.canvas_pulso.winfo_height(), 24)
            self.canvas_pulso.delete('all')
            for serie, color in ((self._pulso_ram, '#ffb020'),
                                 (self._pulso_cpu, self._pulso_color)):
                coords = []
                for i, valor in enumerate(serie):
                    coords.extend([i * w / (len(serie) - 1),
                                   h - 2 - (h - 18) * min(valor, 100.0) / 100.0])
                self.canvas_pulso.create_line(coords, fill=color, width=1)
            texto = ('CPU script %.0f%% · RAM %.0f MiB' % (cpu_h, ram_h)
                     if ejecutando else
                     'CPU %.0f%% · RAM %.0f%%' % (cpu_s, ram_s))
            _tid = self.canvas_pulso.create_text(
                w - 6, 1, anchor='ne', text=texto, fill='#c8e6c9',
                font=('JetBrains Mono', 9, 'bold'))  # PNX-AJUSTE-FINAL-VISUAL-V3
            _bb = self.canvas_pulso.bbox(_tid)
            if _bb:
                _fondo = self.canvas_pulso.create_rectangle(
                    _bb[0] - 4, _bb[1] - 1, _bb[2] + 4, _bb[3] + 1,
                    fill='#0a0f0a', outline='#335533')
                self.canvas_pulso.tag_lower(_fondo, _tid)
        except Exception:
            pass
        self.after(500, lambda g=getattr(self, '_opt_gen', 0): self._animar_pulso(g))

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
PNXFrame = PrimeNodeXFrame


def main():
    ctk.set_appearance_mode("dark")
    app = ctk.CTk()
    app.geometry("900x560")
    app.title("PrimeNodeX · SCS")
    PrimeNodeXFrame(app).pack(fill="both", expand=True)
    app.mainloop()


if __name__ == "__main__":
    main()
