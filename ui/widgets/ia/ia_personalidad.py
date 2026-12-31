# CHAT-ADAPTATIVO-V1 Deck adaptativo
# CORRECCIONES-PERSONALIDAD-IA-V4
"""Plan Guiado PrimeNodeX carpeta y Deck con personalidad por IA.

La seguridad no debe ser siempre cuadrada: misma estructura en las
tres pantallas, acabado distinto por IA. Sin scripts ni ejecucion:
solo presentacion, estado del plan y chat existente.
"""
try:
    import customtkinter as ctk
except Exception:
    ctk = None

VERDE = "#4dff88"; AMBAR = "#ffb020"
PERSONALIDAD = {
    "pnx": dict(deck="PrimeNodeX-Deck", nombre="PrimeNodeX",
        color="#4dff88", acento="#ffb020", estado="ONLINE",
        micro="NODO LOCAL // ENLACE SEGURO",
        placeholder="¿Qué vamos a romper hoy?",
        envio="[ EJECUTAR ]", escribiendo="Preparando algo solo para ti...",
        marca="Seguimiento guardado"),
    "xnx": dict(deck="XentinelX-Deck", nombre="XentinelX",
        color="#c86bff", acento="#ff4fd8", estado="EN GUARDIA",
        micro="NODO LOCAL // ENLACE SEGURO",
        placeholder="Deja tu rastro en la red...",
        envio="[ TRANSMITE ]", escribiendo="Decodificando tus intenciones...",
        marca="RECIBIDO // PULSO ELEVADO"),
    "cpx": dict(deck="CypherX-Deck", nombre="CypherX",
        color="#ff6b60", acento="#ff2a2a", estado="FRECUENCIA ABIERTA",
        micro="SEC-09 // ENLACE CIFRADO · LAT 19.30° // PING 12ms",
        placeholder="Transmite antes de que rastreen el nodo...",
        envio="[ INYECTAR ]", escribiendo="Analizando pulso... interesante.",
        marca="Enlace cifrado"),
}
CIERRE_ORDEN = ("PrimeNodeX: Manada en orden. Revisamos, corregiste y "
    "verificamos. Respira: tu equipo quedó cuidado.")
class _SinBotonPlan:
    """Compatibilidad: pantallas viejas guardan panel.boton_plan y le
    hacen configure(state=...). Ya no hay boton Pedir Plan visible:
    el plan llega solo. Este objeto absorbe esas llamadas."""
    def configure(self, **kw):
        pass
    config = configure
    def cget(self, clave):
        return "disabled" if clave == "state" else ""
    def pack(self, **kw):
        pass
    def pack_forget(self):
        pass
    def grid(self, **kw):
        pass
    def grid_remove(self):
        pass
    def destroy(self):
        pass


CIERRE_PRECAUCION = ("PrimeNodeX: Ojo, operador. Quedaron puntos por "
    "revisar, pero no lo doy por hecho ni te fuerzo a seguir ahora: "
    "algunos análisis pueden dar falsos positivos. Cuida tu equipo y, "
    "si tú lo decides en algún momento, retomamos el plan donde quedó "
    "y lo validamos con calma.")


class EstadoPlan:
    """Logica pura del plan: confirmar avanza, cierre alternativo."""
    def __init__(self, pasos=None, indice=0):
        self.cargar(pasos, indice)

    def cargar(self, pasos, indice=0):
        self.pasos = [self._norm(p, i) for i, p in enumerate(pasos or [])]
        self.indice = max(0, min(int(indice or 0), len(self.pasos)))
        self.hechos = set(range(self.indice))
        self.pausado = False

    @staticmethod
    def _norm(p, i):
        if isinstance(p, dict):
            return dict(p, paso=p.get("paso", i + 1),
                        titulo=p.get("titulo", ""),
                        texto=p.get("texto", ""))
        return {"paso": i + 1, "titulo": "", "texto": str(p)}

    def actual(self):
        return self.pasos[self.indice] if self.indice < len(self.pasos) else None

    def confirmar(self):
        """Confirmar hecho: marca el paso actual y avanza al siguiente."""
        if self.actual() is None:
            return None
        self.hechos.add(self.indice); self.indice += 1
        return self.actual()

    def avanzar(self, resultado=""):
        return self.confirmar()

    def terminado(self):
        return not self.pendientes()

    def pendientes(self):
        return [p for i, p in enumerate(self.pasos) if i not in self.hechos]

    def cierre(self):
        """(tipo, texto) o None; orden y precaucion nunca a la vez."""
        if not self.pasos:
            return None
        if not self.pendientes():
            return ("orden", CIERRE_ORDEN)
        if self.pausado:
            return ("precaucion", CIERRE_PRECAUCION)
        return None

    def pausar(self):
        """Dejar pendientes sin forzar: cierre de precaucion."""
        self.pausado = bool(self.pendientes())
        return self.cierre()

    def retomar(self):
        """Solo cuando el operador decide: sigue donde quedo."""
        self.pausado = False
        return self.actual()


if ctk is not None:
    class PlanGuiadoPNX(ctk.CTkFrame):
        """Carpeta/cuaderno verde de PrimeNodeX en las tres pantallas."""
        def __init__(self, master, nombre="PrimeNodeX", color=VERDE,
                     on_plan=None, on_explicar=None, on_automatizar=None,
                     on_detalle=None, on_accion=None, puede_ejecutar=True,
                     **kw):
            super().__init__(master, fg_color="transparent", **kw)
            self.nombre = nombre; self.on_plan = on_plan
            self.on_explicar = on_explicar; self.on_automatizar = on_automatizar
            self.on_detalle = on_detalle; self.on_accion = on_accion
            self.puede_ejecutar = puede_ejecutar
            self.estado_plan = EstadoPlan(); self.checklist = self.estado_plan
            self._datos = None; self._ancho = 340; self._solo_texto = True
            self.boton_plan = _SinBotonPlan()
            self.grid_columnconfigure(1, weight=1)
            self.grid_rowconfigure(2, weight=1)
            # Pestana de carpeta + anillas de cuaderno.
            pestana = ctk.CTkFrame(self, fg_color="#123d1e", corner_radius=6,
                border_width=1, border_color=VERDE)
            pestana.grid(row=0, column=1, sticky="w", padx=(14, 0))
            ctk.CTkLabel(pestana, text="  Plan Guiado PrimeNodeX  ",
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color=VERDE).pack(padx=6, pady=2)
            anillas = ctk.CTkFrame(self, fg_color="transparent")
            anillas.grid(row=1, column=0, rowspan=3, sticky="ns", pady=8)
            for _ in range(5):
                ctk.CTkLabel(anillas, text="◯", text_color=VERDE,
                    font=ctk.CTkFont(size=13)).pack(pady=14)
            self.lbl_estado = ctk.CTkLabel(self,
                text="Ejecuta una revisión y aquí aparece el plan paso a paso.",
                font=ctk.CTkFont(size=11), text_color="gray",
                wraplength=340, justify="left")
            self.lbl_estado.grid(row=1, column=1, sticky="w", pady=(2, 4))
            # height bajo a proposito: si pide 200, en 1366x768 el
            # reparto lo aplasta y el texto parece cortado. La
            # rejilla (row 2 con peso) le da el alto real.
            self.scroll = ctk.CTkScrollableFrame(self, fg_color="#0d140d",
                height=80, border_width=1, border_color=VERDE,
                corner_radius=8)
            self.scroll.grid(row=2, column=1, sticky="nsew")
            self.scroll.bind("<Configure>", self._al_redimensionar)
            # Barra fija del paso actual, siempre visible: el plan
            # llega solo al terminar la revision, sin pedirlo.
            fila = ctk.CTkFrame(self, fg_color="transparent")
            fila.grid(row=3, column=1, sticky="ew", pady=(6, 0))
            self.btn_automatizar = ctk.CTkButton(fila, text="Automatizar",
                fg_color=VERDE, text_color="black",
                font=ctk.CTkFont(size=11, weight="bold"), state="disabled",
                command=self._automatizar_actual)
            self.btn_automatizar.pack(side="left", fill="x", expand=True,
                                      padx=(0, 3))
            self.btn_explicar = ctk.CTkButton(fila, text="Explicar en chat",
                fg_color="transparent", border_width=1, border_color=VERDE,
                font=ctk.CTkFont(size=11), state="disabled",
                command=self._explicar_actual)
            self.btn_explicar.pack(side="left", fill="x", expand=True, padx=3)
            self.btn_confirmar = ctk.CTkButton(fila,
                text="Confirmar hecho ✓", fg_color="transparent",
                border_width=1, border_color=VERDE,
                font=ctk.CTkFont(size=11), state="disabled",
                command=self._confirmar)
            self.btn_confirmar.pack(side="left", fill="x", expand=True,
                                    padx=(3, 0))
            self._vacio()

        def _al_redimensionar(self, evento=None, forzar=False):
            # Ancho real de la zona, no un numero fijo: en 1366x768
            # el plan mide ~430 y ajustar a 460 cortaba el texto.
            try:
                ancho_zona = self.scroll.winfo_width()
            except Exception:
                ancho_zona = 0
            if ancho_zona < 120:
                return
            ancho = max(260, ancho_zona - 64)
            if forzar or abs(ancho - self._ancho) > 16:
                self._ancho = ancho
                self.lbl_estado.configure(wraplength=ancho)
                self._pintar()

        def _rueda_plan(self, evento):
            # La rueda sobre tarjetas/etiquetas no llegaba al lienzo
            # interno y el plan no bajaba: se reenvia aqui.
            lienzo = getattr(self.scroll, "_parent_canvas", None)
            if lienzo is None:
                return "break"
            if getattr(evento, "num", None) == 4:
                lienzo.yview_scroll(-3, "units")
            elif getattr(evento, "num", None) == 5:
                lienzo.yview_scroll(3, "units")
            elif getattr(evento, "delta", 0):
                lienzo.yview_scroll(
                    -3 if evento.delta > 0 else 3, "units")
            return "break"

        def _enlazar_rueda_plan(self):
            def _enlazar(w):
                for secuencia in ("<MouseWheel>", "<Button-4>",
                                  "<Button-5>"):
                    try:
                        w.bind(secuencia, self._rueda_plan)
                    except Exception:
                        pass
                for h in w.winfo_children():
                    _enlazar(h)
            try:
                _enlazar(self.scroll)
                lienzo = getattr(self.scroll, "_parent_canvas", None)
                if lienzo is not None:
                    lienzo.update_idletasks()
                    lienzo.configure(
                        scrollregion=lienzo.bbox("all"))
            except Exception:
                pass

        def _vacio(self):
            for w in self.scroll.winfo_children():
                w.destroy()
            self.after_idle(self._enlazar_rueda_plan)
            ctk.CTkLabel(self.scroll,
                text="Sin hallazgos todavía. Si algo requiere atención, "
                     "PrimeNodeX arma el plan paso a paso aquí.",
                font=ctk.CTkFont(size=11), text_color="gray",
                wraplength=max(240, self._ancho - 20), justify="left"
                ).pack(anchor="w", padx=10, pady=8)

        def actualizar_estado(self, tipo, texto=""):
            if tipo == "plan_pnx":
                self.lbl_estado.configure(text_color=AMBAR, text=
                    "Atención: hallazgo listo. PrimeNodeX dejó el plan "
                    "paso a paso aquí mismo.")
                # Sin boton que pedir: el plan se arma solo. En
                # XNX/CPX on_plan construye y muestra el plan; en PNX
                # la propia pantalla ya lo muestra y on_plan es None.
                if self.on_plan:
                    try:
                        self.on_plan()
                    except Exception:
                        pass
            elif tipo == "fin":
                self.lbl_estado.configure(text="En orden.", text_color=VERDE)
                self._poner("En orden: sin hallazgos que requieran plan. "
                            "PrimeNodeX contigo.")
            elif tipo == "error":
                self.lbl_estado.configure(text_color=AMBAR, text=
                    "Atención: la revisión no se pudo validar.")
                self._poner("NO VALIDADO: revisa el detalle en la terminal "
                            "PrimeNodeX deja el plan aquí cuando la revisión se valide.")

        def _poner(self, texto):
            self.estado_plan.cargar([{"texto": str(texto)}])
            self._solo_texto = True
            self._pintar(solo_texto=True)

        def mostrar_plan(self, pasos, evidencias=None, estado="",
                         datos=None, indice=0):
            if datos is not None:
                self._datos = datos
                pasos = datos.get("checklist") or pasos
            if isinstance(pasos, (list, tuple)) and pasos and \
                    all(isinstance(p, str) for p in pasos):
                pasos = [{"texto": p} for p in pasos]
            self.estado_plan.cargar(pasos, indice=indice)
            self._solo_texto = False
            # PLAN-CIERRE-V1 reanudado completo = cierre, no paso 1.
            if self.estado_plan.pasos and self.estado_plan.terminado():
                estado = "Todo en orden: plan completado, paso a paso."
            self.lbl_estado.configure(text=estado or "Plan listo: paso a paso.",
                                      text_color=VERDE)
            self._pintar()
            self.after_idle(
                lambda: self._al_redimensionar(forzar=True))

        def _pintar(self, solo_texto=False):
            for w in self.scroll.winfo_children():
                w.destroy()
            datos = self._datos or {}
            _vistos = set()
            for r in datos.get("resumen") or []:
                _clave = (r.get("etiqueta", ""), r.get("marca", ""))
                if _clave in _vistos:
                    continue
                _vistos.add(_clave)
                ctk.CTkLabel(self.scroll, text="%s: %s" % (
                    r.get("etiqueta", ""), r.get("marca", "")),
                    font=ctk.CTkFont(size=11, weight="bold"),
                    text_color=VERDE if r.get("estado") == "ok" else AMBAR,
                    wraplength=max(240, self._ancho - 20), justify="left"
                    ).pack(anchor="w", padx=10, pady=(6, 0))
            try:
                from TrinityOX.pnx.core.acciones_pnx import accion_para_paso
            except Exception:
                accion_para_paso = lambda p: None
            for i, paso in enumerate(self.estado_plan.pasos):
                actual = i == self.estado_plan.indice
                hecho = i in self.estado_plan.hechos
                tarjeta = ctk.CTkFrame(self.scroll,
                    fg_color="#12240f" if actual else "#101010",
                    border_width=1, corner_radius=6,
                    border_color=VERDE if actual else "#335533")
                tarjeta.pack(fill="x", padx=8, pady=5)
                marca = "✓" if hecho else "▶" if actual else "·"
                titulo = paso.get("titulo") or ""
                ctk.CTkLabel(tarjeta, text="%s PASO %s%s" % (
                    marca, paso.get("paso", i + 1),
                    (": " + titulo) if titulo else ""),
                    font=ctk.CTkFont(size=12, weight="bold"),
                    text_color=VERDE if actual else "white",
                    wraplength=max(240, self._ancho - 36), justify="left"
                    ).pack(anchor="w", padx=10, pady=(6, 2))
                if paso.get("texto"):
                    ctk.CTkLabel(tarjeta, text=paso["texto"],
                        font=ctk.CTkFont(size=11), text_color="white",
                        wraplength=max(240, self._ancho - 36), justify="left"
                        ).pack(anchor="w", padx=10, pady=(0, 2))
                for ev in paso.get("evidencia") or []:
                    ctk.CTkLabel(tarjeta, text="• " + str(ev),
                        font=ctk.CTkFont(size=11), text_color="#c8e6c9",
                        wraplength=max(240, self._ancho - 20), justify="left"
                        ).pack(anchor="w", padx=22, pady=(0, 1))
            cierre = self.estado_plan.cierre()
            if cierre and not solo_texto:
                tipo, texto = cierre
                caja = ctk.CTkFrame(self.scroll, corner_radius=6,
                    fg_color="#12240f" if tipo == "orden" else "#241a08",
                    border_width=1,
                    border_color=VERDE if tipo == "orden" else AMBAR)
                caja.pack(fill="x", padx=8, pady=6)
                ctk.CTkLabel(caja, text=texto, font=ctk.CTkFont(size=11),
                    text_color="white",
                    wraplength=max(240, self._ancho - 36),
                    justify="left").pack(anchor="w", padx=10, pady=8)
                if tipo == "orden":
                    # PLAN-CIERRE-V1 pasos reales confirmados, no 1-2-3 fijo.
                    _hechos = " · ".join(
                        "✓ Paso %s" % p.get("paso", i + 1)
                        for i, p in enumerate(self.estado_plan.pasos)
                        if i in self.estado_plan.hechos)
                    ctk.CTkLabel(caja, text=_hechos,
                        font=ctk.CTkFont(size=11, weight="bold"),
                        text_color=VERDE).pack(anchor="w", padx=10, pady=(0, 8))
                else:
                    ctk.CTkButton(caja, text="Retomar cuando yo decida",
                        fg_color="transparent", border_width=1,
                        border_color=AMBAR, command=self._retomar
                        ).pack(anchor="w", padx=10, pady=(0, 8))
            elif self.estado_plan.pendientes() and not solo_texto:
                ctk.CTkButton(self.scroll, text="Dejar pendientes por ahora",
                    fg_color="transparent", border_width=1,
                    border_color=AMBAR, command=self._pausar
                    ).pack(anchor="w", padx=10, pady=6)
            # Margen final: el ultimo paso se ve completo al bajar todo.
            ctk.CTkLabel(self.scroll, text="", height=18).pack()
            self._actualizar_barra()
            self.after_idle(self._enlazar_rueda_plan)

        def _accion_actual(self):
            paso = self.estado_plan.actual()
            if not paso or self._solo_texto:
                return None, None
            try:
                from TrinityOX.pnx.core.acciones_pnx import accion_para_paso
                return accion_para_paso(paso), paso
            except Exception:
                return None, paso

        def _actualizar_barra(self):
            if not hasattr(self, "btn_automatizar"):
                return
            paso = self.estado_plan.actual()
            hay = bool(paso) and not self._solo_texto and                 not self.estado_plan.pausado
            accion, _p = self._accion_actual()
            self.btn_automatizar.configure(state="normal" if (
                hay and accion and self.on_automatizar
                and self.puede_ejecutar) else "disabled")
            self.btn_explicar.configure(state="normal" if (
                hay and self.on_explicar) else "disabled")
            self.btn_confirmar.configure(state="normal" if (
                hay and self.puede_ejecutar) else "disabled")

        def _automatizar_actual(self):
            accion, paso = self._accion_actual()
            if accion and paso and self.on_automatizar:
                self.on_automatizar(accion, paso)

        def _explicar_actual(self):
            paso = self.estado_plan.actual()
            if paso:
                self._explicar(paso)

        def _explicar(self, paso):
            if not self.on_explicar:
                return
            try:
                import inspect
                params = [q for q in inspect.signature(
                    self.on_explicar).parameters.values()
                    if q.kind in (q.POSITIONAL_ONLY,
                                  q.POSITIONAL_OR_KEYWORD)]
                if params:
                    self.on_explicar(paso)
                else:
                    self.on_explicar()
            except (TypeError, ValueError):
                self.on_explicar()

        def _sincronizar_estado(self):
            # PLAN-CIERRE-V1 la etiqueta dice donde va el plan: paso
            # en curso, precaucion o cierre todo en orden. Antes
            # quedaba el texto de la revision ("revisa mi plan")
            # aunque los 3 pasos ya estuvieran confirmados.
            est = self.estado_plan
            if est.pasos and est.terminado():
                self.lbl_estado.configure(
                    text="Todo en orden: plan completado, paso a paso.",
                    text_color=VERDE)
            elif est.pausado:
                self.lbl_estado.configure(
                    text="Plan en pausa: se retoma cuando tú decidas.",
                    text_color=AMBAR)
            elif est.actual() is not None:
                self.lbl_estado.configure(
                    text="Plan en curso: vas en el paso %s de %s." % (
                        est.actual().get("paso", est.indice + 1),
                        len(est.pasos)), text_color=VERDE)

        def _confirmar(self):
            if self.estado_plan.actual() is None:
                return
            self.estado_plan.confirmar(); self._pintar()
            self._sincronizar_estado()
            if self.on_accion:
                self.on_accion("paso_hecho")

        def _pausar(self):
            self.estado_plan.pausar(); self._pintar()
            self._sincronizar_estado()
            if self.on_accion:
                self.on_accion("plan_pausado")

        def _retomar(self):
            self.estado_plan.retomar(); self._pintar()
            self._sincronizar_estado()
            if self.on_accion:
                self.on_accion("plan_retomado")

    # CHAT-ADAPTATIVO-V1 Deck adaptativo: identidad de la IA activa,
    # turno horario solo ambiente, burbujas chamfer con animacion
    # ligera y cola de respuestas en orden.
    from ui.widgets.chat.chat_adaptativo import DeckAdaptativo as _DeckAdaptativo

    class DeckPersonalidad(_DeckAdaptativo):
        """Deck de PNX/XNX/CPX en su zona de siempre."""
        pass
else:
    PlanGuiadoPNX = None
    DeckPersonalidad = None
