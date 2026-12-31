"""XNX: controles."""
from .base import *


class XNXControles:

    def _panel_control_personalidad(self):
        # CORRECCIONES-PERSONALIDAD-IA-V5 panel de control: pestanas
        # con color de la IA, scripts con desplazamiento real (rueda
        # tambien sobre botones) y pie fijo Historial/Limpiar en una
        # sola linea lado a lado, sin texto de estado encima: cada
        # linea ganada es espacio para los botones de script.
        # Solo presentacion:
        # comandos existentes intactos, ningun boton desaparece
        # (los originales de Historial/Limpiar se ocultan y el pie
        # usa botones nuevos con su mismo comando).
        if getattr(self, "_panel_v5_aplicado", False):
            return
        try:
            import customtkinter as ctk
        except Exception:
            return
        orden = ['Intrusiones', 'Auditoría']  # PANEL-XNX-LIMPIO-V1
        inicializar = 'Inicializar NEURAL-NET'
        alias = {'Inicializar XentinelX': 'Inicializar NEURAL-NET', 'Auditoría XNX': 'Auditoría'}
        color = '#c86bff'
        oscuro = '#2a1240'
        nombre = 'XentinelX'
        raiz = getattr(self, "zona_acciones", self)
        tabs = getattr(self, "_tabs_acciones", None)

        def canonico(txt):
            limpio = txt.replace("●", " ").replace("▶", " ")
            limpio = " ".join(limpio.split())
            if limpio.startswith("Inicializar"):
                return inicializar
            if limpio.startswith("SMART"):
                return "SMART completo"
            if limpio.startswith("Auditoría"):
                return "Auditoría"
            return alias.get(limpio, limpio)

        def rango(txt):
            c = canonico(txt)
            return orden.index(c) if c in orden else 50

        def dentro_tabs(w):
            padre = getattr(w, "master", None)
            while padre is not None:
                if tabs is not None and padre is tabs:
                    return True
                padre = getattr(padre, "master", None)
            return False

        botones = []
        def _buscar(w):
            for h in w.winfo_children():
                try:
                    txt = str(h.cget("text"))
                except Exception:
                    txt = ""
                # Tambien dentro de pestanas: si no, Historial y
                # Limpiar originales de XNX/CPX no se ocultaban y
                # el pie quedaba duplicado y sin comando.
                if txt.strip():
                    botones.append((txt, h))
                _buscar(h)
        try:
            _buscar(raiz)
        except Exception:
            pass

        # Nombres aprobados y titulo del panel (nunca las pestanas).
        boton_ini = getattr(self, "boton", None)
        if boton_ini is not None:
            try:
                if "Inicializar" in str(boton_ini.cget("text")):
                    boton_ini.configure(text=inicializar)
            except Exception:
                pass
        for txt, b in botones:
            c = canonico(txt)
            if (c in alias.values() or c in orden)                     and "Requiere" not in txt                     and txt.strip() not in ("Acciones", "Revisiones",
                                            "Root"):
                try:
                    b.configure(text=c)
                except Exception:
                    pass
            if txt.strip() == "Acciones" and not dentro_tabs(b):
                try:
                    b.configure(text="⬢ PANEL // CONTROL ⬢")
                except Exception:
                    pass

        fijos = {}
        for txt, b in botones:
            c = canonico(txt)
            if c in ("Historial", "Limpiar terminal"):
                fijos.setdefault(c, b)

        # Orden de scripts dentro de su propio contenedor.
        try:
            padres = {}
            for txt, b in botones:
                if canonico(txt) in orden or (
                        rango(txt) == 50 and b not in fijos.values()
                        and "Requiere" not in txt
                        and txt.strip() not in ("Acciones", "Revisiones",
                                                "Root")):
                    padres.setdefault(str(b.master), []).append((txt, b))
            for grupo in padres.values():
                if len([1 for t, _b in grupo if rango(t) < 50]) < 2:
                    continue
                hijos = []
                for _t, b in grupo:
                    try:
                        info = b.pack_info()
                    except Exception:
                        continue
                    if info:
                        hijos.append((rango(_t), b, info))
                if len(hijos) < 2:
                    continue
                hijos.sort(key=lambda x: x[0])
                for _r, b, _i in hijos:
                    b.pack_forget()
                for _r, b, info in hijos:
                    try:
                        b.pack(**info)
                    except Exception:
                        b.pack(fill="x", pady=3)
            for txt, b in botones:
                if canonico(txt) in orden:
                    try:
                        actual = str(b.cget("text"))
                        if not actual.startswith("● "):
                            b.configure(text="● " + actual)
                    except Exception:
                        pass
        except Exception:
            pass

        # Pestanas Acciones/Revisiones/Root con el color de la IA.
        if tabs is not None:
            for clave, valor in (
                    ("fg_color", "transparent"),
                    ("segmented_button_fg_color", oscuro),
                    ("segmented_button_selected_color", color),
                    ("segmented_button_selected_hover_color", color),
                    ("segmented_button_unselected_color", "#141414"),
                    ("segmented_button_unselected_hover_color", oscuro),
                    ("text_color", "white"),
                    ("border_width", 1),
                    ("border_color", color)):
                try:
                    tabs.configure(**{clave: valor})
                except Exception:
                    pass

        # Pie fijo: Historial y Limpiar siempre completos. Sin
        # texto de estado encima (v3): en 1366x768 robaba la altura
        # de las pestanas y los botones quedaban escondidos. El
        # estado se ve en el chip superior y en el plan; la
        # etiqueta queda oculta para que las pantallas puedan
        # seguir actualizandola sin error.
        pie = ctk.CTkFrame(raiz, fg_color="transparent")
        # Una sola linea, dos columnas iguales: Historial a la
        # izquierda y Limpiar terminal a la derecha, juntos abajo.
        # La linea que se gana va al desplazamiento de scripts.
        pie.grid_columnconfigure(0, weight=1, uniform="pie_v5")
        pie.grid_columnconfigure(1, weight=1, uniform="pie_v5")
        estado_viejo = getattr(self, "estado", None)
        estado_oculto = ctk.CTkLabel(pie, text="")
        for columna, etiqueta in enumerate(
                ("Historial", "Limpiar terminal")):
            original_btn = fijos.get(etiqueta)
            comando = None
            ya_confirmaba = False
            if original_btn is not None:
                try:
                    comando = original_btn.cget("command")
                except Exception:
                    comando = None
                ya_confirmaba = bool(getattr(
                    original_btn, "_confirmacion_puesta", False))
            nuevo = ctk.CTkButton(
                pie, text=etiqueta, height=30, fg_color="transparent",
                border_width=1, border_color=color, hover_color=oscuro,
                command=comando)
            nuevo.grid(row=0, column=columna, sticky="ew",
                    padx=(0, 3) if columna == 0 else (3, 0))
            if etiqueta == "Limpiar terminal" and comando is not None                     and not ya_confirmaba:
                nuevo.configure(command=lambda o=comando:
                    self._confirmar_limpiar_terminal(o))
            if original_btn is not None:
                try:
                    original_btn.pack_forget()
                except Exception:
                    pass
                try:
                    original_btn.grid_remove()
                except Exception:
                    pass
        if estado_viejo is not None:
            try:
                estado_viejo.pack_forget()
            except Exception:
                pass
            try:
                estado_viejo.grid_remove()
            except Exception:
                pass
        self.estado = estado_oculto
        self._pie_fijo_personalidad = pie

        # Reempaquetar la zona: titulo, pie reservado abajo y en
        # medio pestanas (XNX/CPX) o desplazamiento (PNX), para que
        # ningun boton quede cortado ni tape el pie.
        try:
            hijos = list(raiz.winfo_children())
            titulo = None
            for h in hijos:
                try:
                    if "PANEL // CONTROL" in str(h.cget("text")):
                        titulo = h
                        break
                except Exception:
                    pass
            if titulo is None and hijos:
                titulo = hijos[0]
            contenedores = [h for h in hijos
                            if h is not titulo and h is not tabs
                            and h is not pie]
            for h in hijos:
                try:
                    h.pack_forget()
                except Exception:
                    pass
            if titulo is not None:
                titulo.pack(anchor="w", pady=(0, 2))
            pie.pack(side="bottom", fill="x", pady=(3, 0))
            if tabs is not None:
                # Altura pedida contenida: con la de fabrica y el
                # pie, en 1366x768 el contenido quedaba aplastado.
                try:
                    tabs.configure(height=110)
                except Exception:
                    pass
                # Cabecera de pestanas compacta: cada pixel va a
                # los botones de script de la pestana activa.
                try:
                    tabs._segmented_button.configure(height=24)
                except Exception:
                    pass
                tabs.pack(fill="both", expand=True)
            else:
                scroll = ctk.CTkScrollableFrame(
                    raiz, fg_color="transparent", height=90,
                    scrollbar_button_color=color,
                    scrollbar_button_hover_color=color)
                scroll.pack(fill="both", expand=True)
                self._acciones_scroll_v5 = scroll
                self._acciones_scroll_v4 = scroll
                # Tk no deja reparentar contenedores ya creados:
                # pack(in_=scroll) los dejaba fuera del area
                # desplazable, tapando el pie (foto v3). Se crean
                # botones espejo dentro del desplazamiento, con el
                # mismo comando, y se sincronizan texto/estado con
                # los originales (ocultos) para que Ejecutando /
                # Requiere FIXER se sigan viendo igual.
                clones = []
                scripts = [(rango(t), t, b) for t, b in botones
                        if canonico(t) in orden]
                for _r, _t, original_btn in sorted(
                        scripts, key=lambda x: x[0]):
                    try:
                        clon = ctk.CTkButton(
                            scroll, height=30,
                            text=str(original_btn.cget("text")),
                            fg_color=original_btn.cget("fg_color"),
                            text_color=original_btn.cget("text_color"),
                            font=original_btn.cget("font"),
                            border_width=1, border_color=color,
                            hover_color=oscuro,
                            state=original_btn.cget("state"),
                            command=original_btn.cget("command"))
                    except Exception:
                        continue
                    clon.pack(fill="x", pady=2)
                    clones.append((original_btn, clon))
                    try:
                        original_btn.pack_forget()
                    except Exception:
                        pass
                for cont in contenedores:
                    try:
                        cont.pack_forget()
                    except Exception:
                        pass
                self._clones_acciones = clones
                def _sincronizar_clones(_gen=None):
                    if _gen is not None and _gen != getattr(self, '_opt_gen', 0):
                        return
                    if not getattr(self, '_opt_activa', True):
                        return
                    if not self.winfo_exists():
                        return
                    for original_btn, clon in clones:
                        try:
                            texto = str(original_btn.cget("text"))
                            estado = original_btn.cget("state")
                            if str(clon.cget("text")) != texto:
                                clon.configure(text=texto)
                            if clon.cget("state") != estado:
                                clon.configure(state=estado)
                        except Exception:
                            pass
                    self.after(1000, lambda g=getattr(self, '_opt_gen', 0): _sincronizar_clones(g))  # OPT-P1-V1
                self._sincronizar_clones = _sincronizar_clones
                self.after(1000, lambda g=getattr(self, '_opt_gen', 0): _sincronizar_clones(g))  # OPT-P1-V1
        except Exception:
            try:
                pie.pack(side="bottom", fill="x", pady=(3, 0))
            except Exception:
                pass
        # Rueda del raton sobre botones/etiquetas: sin esto, el
        # desplazamiento solo respondia sobre el fondo vacio y los
        # botones de abajo parecian escondidos. Se enlaza de fuera
        # hacia dentro para que cada zona responda a su lienzo.
        def _rueda_para(lienzo):
            def _rueda(evento):
                if getattr(evento, "num", None) == 4:
                    lienzo.yview_scroll(-3, "units")
                elif getattr(evento, "num", None) == 5:
                    lienzo.yview_scroll(3, "units")
                elif getattr(evento, "delta", 0):
                    lienzo.yview_scroll(
                        -3 if evento.delta > 0 else 3, "units")
                return "break"
            return _rueda
        desplazables = []
        def _juntar(w):
            if getattr(w, "_parent_canvas", None) is not None:
                desplazables.append(w)
            for h in w.winfo_children():
                _juntar(h)
        try:
            _juntar(raiz)
            for zona in desplazables:
                manejador = _rueda_para(zona._parent_canvas)
                def _enlazar(w, manejador=manejador):
                    for secuencia in ("<MouseWheel>", "<Button-4>",
                                    "<Button-5>"):
                        try:
                            w.bind(secuencia, manejador)
                        except Exception:
                            pass
                    for h in w.winfo_children():
                        _enlazar(h)
                _enlazar(zona)
        except Exception:
            pass
        # Arrancar arriba: Inicializar primero a la vista, que no
        # parezca que el primer boton esta escondido sobre el area.
        def _arriba():
            try:
                for zona in desplazables:
                    zona._parent_canvas.yview_moveto(0)
            except Exception:
                pass
        try:
            self.after(60, _arriba)
            self.after(350, _arriba)
        except Exception:
            pass
        self._panel_v5_aplicado = True

    def _confirmar_limpiar_terminal(self, original):
        # Confirmacion en la misma pantalla, sin ventana nueva.
        import customtkinter as ctk
        if getattr(self, "_caja_limpiar", None) is not None:
            return
        caja = ctk.CTkFrame(self, fg_color="#141414", border_width=1,
                            border_color="#ffb020", corner_radius=8)
        self._caja_limpiar = caja
        caja.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(caja, wraplength=380, justify="left",
            text="¿Limpiar la terminal? Se borra la salida visible; "
                "el registro y el plan no se tocan.").pack(
            padx=16, pady=(14, 8))
        fila = ctk.CTkFrame(caja, fg_color="transparent")
        fila.pack(padx=16, pady=(0, 14))
        def _cerrar():
            caja.destroy(); self._caja_limpiar = None
        def _si():
            _cerrar()
            if original:
                original()
        cancelar = ctk.CTkButton(fila, text="Cancelar",
            fg_color="transparent", border_width=1, command=_cerrar)
        cancelar.pack(side="left", padx=4); cancelar.focus_set()
        ctk.CTkButton(fila, text="Limpiar", fg_color="#ffb020",
            text_color="black", command=_si).pack(side="left", padx=4)
