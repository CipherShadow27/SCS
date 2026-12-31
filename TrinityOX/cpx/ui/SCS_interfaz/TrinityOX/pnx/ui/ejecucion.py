"""PNX: ejecucion."""
from .base import *


class PNXEjecucion:
    def ejecutar(self, modo="status"):
        if self.ejecutando or _coord_ocupado(self) or not _permiso("modules.run"):
            return
        self.ejecutando = _coord_tomar(self)
        if modo not in self.MODOS_LECTURA:
            modo = "status"
        self.boton.configure(state="disabled", text="Ejecutando...")
        for b in getattr(self, "botones_modo", []):
            b.configure(state="disabled")
        self.estado.configure(text="Ejecutando...", text_color="orange")
        self.lbl_chip_estado.configure(text="● EJECUTANDO…", text_color="orange")
        self._escribir("\n> Inicializando PrimeNodeX...\n")
        threading.Thread(target=self._hilo, args=(modo,), daemon=True).start()

    def _hilo(self, modo="status"):
        """Corre los scripts reales de Fase 1, en orden, en la terminal.
        Si un script no existe en la ruta de la tabla, no finge éxito:
        marca ERROR y sale la tarjeta de PrimeNodeX."""
        try:
            if _scripts_fase1 is None:
                self.cola.put(("error", "NO VALIDADO: falta un componente interno"))  # OPT-P2-V1
                return
            scripts = _scripts_fase1("pnx")
            if not scripts:
                self.cola.put(("error", "Fase 1 sin scripts para PrimeNodeX"))
                return
            lineas_evidencia = []  # BOOT-DOCTOR-PLAN-V2
            # ANALYZE-PNX-V1 Inicializar BIO-CHASSIS al
            # contrato: se borra el resultado anterior del
            # resumen para no consumir evidencia vieja.
            try:
                from TrinityOX.pnx.core import pnx_bridge as _bus_prep
                _bus_prep.preparar_resultado_analyze()
            except Exception:
                pass
            for script in scripts:
                nombre = script["nombre"]
                ruta = script.get("ruta_resuelta")
                if ruta is None:
                    self.cola.put(("log", f"> \u2715 {nombre} no encontrado."))
                    self.cola.put(("log", "  Detalle registrado en el log."))
                    self.cola.put(("log", "  Revisa el registro de chequeos antes de reintentar."))
                    self.cola.put(("error", f"Error: {nombre} no encontrado"))
                    return
                self.cola.put(("log", "> BIO-CHASSIS · Análisis ..."))  # ESTRUCTURA-PNX-V1
                try:
                    env = dict(os.environ)
                    env["SCS_APP"] = "1"  # emergente lo hace Python, no bash
                    comando = ["bash", str(ruta), modo]
                    proc = subprocess.Popen(
                        comando, stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                        text=True, bufsize=1, env=env, start_new_session=True)
                    try:
                        from core.sistema import procesos_scs as _proc
                        _proc.registrar(proc, nombre, 'pnx')
                    except Exception:
                        pass
                except Exception as error:
                    self.cola.put(("error", f"Error al lanzar {nombre}: {error}"))
                    return
                try:
                    for linea in proc.stdout:
                        texto_linea = linea.rstrip("\n")
                        lineas_evidencia.append(texto_linea)
                        self.cola.put(("log", texto_linea))
                    codigo = proc.wait(timeout=_TIMEOUT_SEG)
                except subprocess.TimeoutExpired:
                    # ANALYZE-PNX-V2 timeout = no validado (24)
                    # del contrato: se detiene y el cierre de
                    # abajo registra la evidencia y pinta el
                    # plan; no es tarjeta de error sin plan.
                    proc.kill()
                    try:
                        proc.wait(timeout=5)
                    except Exception:
                        pass
                    codigo = 24
                    texto_timeout = (
                        "[..] NO VALIDADO: %s tardo mas de "
                        "%s s, se detuvo" % (nombre, _TIMEOUT_SEG))
                    lineas_evidencia.append(texto_timeout)
                    self.cola.put(("log", texto_timeout))
                    break
                # ANALYZE-PNX-V2 tabla unica scs_lib: 10 es
                # finding y 20-25 no validado; ninguno es
                # error de ejecucion. Antes todo codigo != 0
                # retornaba aqui con tarjeta de error y el
                # cierre que registra evidencia y repinta el
                # Plan Guiado nunca corria (analyze salia 0
                # antes del contrato y por eso no se veia).
                # El 2 heredado de atencion tampoco es error.
                # Error real (1 y demas) conserva su tarjeta.
                if codigo not in (0, 2, 10, 20, 21, 22, 23,
                                  24, 25):
                    self.cola.put(("error", f"Error: {nombre} termin\u00f3 con c\u00f3digo {codigo}"))
                    return
            # BOOT-DOCTOR-PLAN-V2 cerrar como salud_* para que
            # el handler pinte el Plan Guiado (con "fin" el
            # plan nunca se refrescaba y quedaba vacio).
            # ANALYZE-PNX-V1 codigo real del proceso: el
            # contrato distingue hallazgo (10) de no validado
            # (20-25); antes se registraba siempre 0.
            estado = self._registrar_tostadora(
                lineas_evidencia,
                codigo if "codigo" in locals() else 0)
            if estado in ("atencion", "error"):
                self.cola.put(
                    ("salud_atencion",
                     "PrimeNodeX dejo un plan de atencion: "
                     "sigueme en el panel guiado"))
            elif estado == "no_validado":
                self.cola.put(
                    ("salud_fin",
                     "Plan listo: queda algo sin validar, "
                     "te lo muestro en el panel"))
            else:
                self.cola.put(("salud_fin",
                               "PrimeNodeX listo ✓"))
        except Exception as error:
            self.cola.put(("error", f"Error: {error}"))

    def _registrar_tostadora(self, lineas, codigo):
        # BOOT-DOCTOR-PLAN-V2 + ANALYZE-PNX-V1 Inicializar
        # BIO-CHASSIS (analyze_system, resumen sin duplicar)
        # registra su evidencia estructurada en el bus como
        # pnx_tostadora y el Plan Guiado la consume igual que
        # la de Salud/boot_doctor/higiene. Sin JSON valido o
        # fresco, el bus clasifica el texto como antes.
        try:
            from TrinityOX.pnx.core import pnx_bridge as _bus
            estado, ev = _bus.registrar_tostadora(
                lineas, codigo)
            self._ultimo_evento_colectivo = ev
            return estado
        except Exception:
            return "error"

    def ejecutar_salud(self, clave):
        # SALUD PNX
        permiso = "scripts.root" if clave == "smart_full" else "modules.run"
        if self.ejecutando or _coord_ocupado(self) or not _permiso(permiso):
            return
        if clave == "smart_full" and not self._smart_confirmar:
            self._smart_confirmar = True
            self.boton_smart.configure(text="Confirmar SMART (pkexec)")
            self.estado.configure(
                text="Pulsa otra vez: pedirá contraseña del sistema",
                text_color="orange")
            return
        self._smart_confirmar = False
        self.ejecutando = _coord_tomar(self)
        self.boton.configure(state="disabled", text="Ejecutando...")
        for b in getattr(self, "botones_modo", []) + getattr(self, "botones_salud", []):
            b.configure(state="disabled")
        self.estado.configure(text="Ejecutando salud...", text_color="orange")
        self.lbl_chip_estado.configure(text="● EJECUTANDO…", text_color="orange")
        self._escribir("\n> PrimeNodeX revisa la salud de la manada...\n")
        threading.Thread(target=self._hilo_salud, args=(clave,),
                         daemon=True).start()

    def _hilo_salud(self, clave):
        # PNX-UNIFICADO-V1: salud via bus; SMART una sola elevacion.
        try:
            from TrinityOX.pnx.core import pnx_bridge as _bus
            from TrinityOX.pnx.core import pnx_health as _salud
            from core.registro import registro_eventos as _reg
        except Exception as error:
            self.cola.put(("salud_error", f"NO VALIDADO: {error}"))
            return
        if clave == "smart_full":
            # DISK-PNX-V1 SMART completo al contrato: una sola
            # elevacion pkexec corre disk_health modo smart
            # para todos los discos y su evidencia estructurada
            # entra al bus como pnx_discos, igual que Salud.
            # Hallazgo (10) va al plan, no validado (20-25) y
            # cancelacion de pkexec (126/127) quedan como no
            # validado con su paso; solo error real (1) avisa
            # como error. Antes el helper aparte no dejaba
            # evidencia y el plan no se enteraba.
            _bus.preparar_resultado_disk()
            estado_herramienta = _salud.smart_estado()
            if estado_herramienta == "NO INSTALADO":
                lineas = [
                    "[..] NO INSTALADO: smartctl ausente en "
                    "PATH y /usr/sbin; verifica smartmontools.",
                    "PASO 1: Instalar smartmontools desde el "
                    "repositorio oficial de Debian.",
                    "FIN: NO INSTALADO"]
                for linea in lineas:
                    self.cola.put(("log", linea))
                _estado, ev = _bus.registrar_discos(lineas, 21)
                self._ultimo_evento_colectivo = ev
                self.cola.put(("salud_fin",
                               "SMART NO INSTALADO: plan listo, "
                               "sin alerta"))
                return
            if estado_herramienta == "SIN PERMISO":
                lineas = [
                    "[..] SIN PERMISO: pkexec no disponible "
                    "para elevar SMART.",
                    "FIN: SIN PERMISO"]
                for linea in lineas:
                    self.cola.put(("log", linea))
                _estado, ev = _bus.registrar_discos(lineas, 22)
                self._ultimo_evento_colectivo = ev
                self.cola.put(("salud_fin",
                               "SMART SIN PERMISO: plan listo, "
                               "sin alerta"))
                return
            cmd = _salud.smart_full_command_todos()
            if not cmd:
                lineas = ["[..] NO VALIDADO: SMART sin discos "
                          "detectados o script ausente.",
                          "FIN: NO VALIDADO"]
                for linea in lineas:
                    self.cola.put(("log", linea))
                _estado, ev = _bus.registrar_discos(lineas, 20)
                self._ultimo_evento_colectivo = ev
                self.cola.put(("salud_fin",
                               "SMART NO VALIDADO: plan listo, "
                               "sin alerta"))
                return
            _reg.script("smartctl", "inicio", ia="pnx")
            lineas = []
            proc = None
            try:
                env = dict(os.environ, SCS_APP="1")
                proc = subprocess.Popen(cmd, stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                    text=True, bufsize=1, env=env, start_new_session=True)
                try:
                    from core.sistema import procesos_scs as _proc
                    _proc.registrar(proc, "smartctl", "pnx")
                except Exception:
                    pass
                for linea in proc.stdout:
                    linea = linea.rstrip("\n")
                    lineas.append(linea)
                    self.cola.put(("log", linea))
                codigo = proc.wait(timeout=180)
            except subprocess.TimeoutExpired:
                try:
                    if proc is not None:
                        proc.kill()
                except Exception:
                    pass
                lineas.append("[..] NO VALIDADO: SMART tiempo "
                              "agotado.")
                _reg.script("smartctl", "error", "timeout", ia="pnx")
                _estado, ev = _bus.registrar_discos(lineas, 24)
                self._ultimo_evento_colectivo = ev
                self.cola.put(("salud_fin",
                               "SMART NO VALIDADO: tiempo "
                               "agotado, plan listo"))
                return
            except Exception as error:
                _reg.script("smartctl", "error", type(error).__name__, ia="pnx")
                self.cola.put(("salud_error", f"ERROR SMART: {type(error).__name__}"))
                return
            if codigo in (126, 127):
                # pkexec cancelado o no autorizado: no validado
                # con su paso en el plan, nunca tarjeta de error
                # ni dictamen inventado.
                lineas.append("[..] SIN PERMISO: elevación "
                              "SMART cancelada o no autorizada.")
                codigo = 22
            estado, ev = _bus.registrar_discos(lineas, codigo)
            self._ultimo_evento_colectivo = ev
            if estado == "atencion":
                _reg.script("smartctl", "atencion", ia="pnx")
                self.cola.put(("salud_atencion",
                               "SMART: atencion, revisa mi plan"))
            elif estado == "error":
                _reg.script("smartctl", "error",
                            f"codigo={codigo}", ia="pnx")
                self.cola.put(("salud_error",
                               f"ERROR SMART codigo {codigo}"))
            elif estado == "no_validado":
                _reg.script("smartctl", "fin", ia="pnx")
                self.cola.put(("salud_fin",
                               "SMART NO VALIDADO: plan listo, "
                               "sin alerta"))
            else:
                _reg.script("smartctl", "fin", ia="pnx")
                self.cola.put(("salud_fin",
                               "SMART completo en orden"))
            return
        if clave == "plan":
            # PNX-PLAN-VISIBLE-V1 evidencia real en este proceso:
            # discos+arranque+higiene secuencial, plan al panel.
            # BOOT-DOCTOR-PLAN-V2 con emit: Salud se ve en la
            # terminal (discos/arranque/higiene); antes corria
            # en silencio y no se sabia si boot_doctor corrio.
            eventos = [_bus.run_one(
                k, emit=lambda linea: self.cola.put(
                    ("log", linea)), emitir_plan=False)
                for k in ("pnx_discos", "pnx_arranque",
                          "pnx_higiene")]
            self._ultimo_evento_colectivo = eventos[-1] if eventos else None
            if any(e["estado"] in ("atencion", "error") for e in eventos):
                self.cola.put(("salud_atencion",
                               "PrimeNodeX dejo un plan de atencion: "
                               "sigueme en el panel guiado"))
            elif any(e["estado"] == "no_validado" for e in eventos):
                self.cola.put(("salud_fin",
                               "Plan listo: queda algo sin validar, "
                               "te lo muestro en el panel"))
            else:
                self.cola.put(("salud_fin", "Salud de la manada en orden"))
            return
        clave_bus = {"disk": "pnx_discos", "boot": "pnx_arranque",
                     "higiene": "pnx_higiene"}.get(clave, "pnx_discos")
        ev = _bus.run_one(clave_bus,
                          emit=lambda linea: self.cola.put(("log", linea)),
                          emitir_plan=False)
        self._ultimo_evento_colectivo = ev
        if ev["estado"] == "atencion":
            self.cola.put(("salud_atencion", "PrimeNodeX dejo un plan de atencion"))
        elif ev["estado"] == "error":
            self.cola.put(("salud_error", "ERROR: chequeo no termino; no finjo dictamen"))
        else:
            self.cola.put(("salud_fin", "Salud de la manada en orden"))

    def _ver_detalle(self):
        # PNX-4-SECCIONES-VISUAL-V1 terminal fija zona 1, nunca se esconde.
        self._detalle_visible = True
        for w in (getattr(self, 'terminal', None), getattr(self, 'canvas_pulso', None)):
            if w is not None:
                try: w.grid()
                except Exception: pass
    def _ocultar_detalle(self):
        self._ver_detalle()

    def ejecutar_catalogo(self, clave):
        # IA-COLECTIVA-V2 un trabajo a la vez; hallazgo abre puente a PNX.
        if self.ejecutando or _coord_ocupado(self):
            return
        try:
            from TrinityOX.pnx.core.pnx_bridge import POR_CLAVE
            _perm=POR_CLAVE[clave][6]
        except Exception:
            return
        if not _permiso(_perm):
            self._escribir("\n> Requiere "+("GHOST" if _perm=="lab.execute" else "RUNNER")+".\n")
            return
        if _perm=="lab.execute":
            self._escribir("\n> Laboratorio GHOST: esta herramienta pide entrada y vive en KERNEL > UTIL_DECK modo experto. No se ejecuta sin dato autorizado.\n")
            return
        self.ejecutando = _coord_tomar(self)
        for b in getattr(self,"botones_catalogo",[]):
            try: b.configure(state="disabled")
            except Exception: pass
        self.estado.configure(text="Analizando...",text_color="orange")
        threading.Thread(target=self._hilo_catalogo,args=(clave,),daemon=True).start()

    def _hilo_catalogo(self, clave):
        try:
            from TrinityOX.pnx.core import pnx_bridge as _bus
            ev=_bus.run_one(clave,emit=lambda linea: self.cola.put(("log",linea)))
            self._ultimo_evento_colectivo=ev
            if ev["estado"] in ("atencion","error","no_validado"):
                self.cola.put(("plan_pnx","Atención: plan de PrimeNodeX listo"))
            elif ev["estado"]=="ok":
                self.cola.put(("fin","En orden: PrimeNodeX contigo"))
            else:
                self.cola.put(("fin","Revision terminada"))
        except Exception as error:
            self.cola.put(("error","NO VALIDADO: "+type(error).__name__))

    def _revisar_cola(self):
        try:
            for _opt_n in range(200):  # OPT-P1-V1 lote
                tipo, texto = self.cola.get_nowait()
                if tipo in ("fin", "error", "plan_pnx", "salud_fin",
                            "salud_atencion", "salud_error"):
                    self.ejecutando = _coord_liberar(self)
                    for _b in getattr(self,"botones_catalogo",[]):
                        try: _b.configure(state="normal")
                        except Exception: pass
                    if tipo=="plan_pnx" and getattr(self,"boton_plan_pnx",None) is not None:
                        self.boton_plan_pnx.configure(state="normal")
                    self.boton.configure(
                        state="normal" if _permiso("modules.run")
                        else "disabled",
                        text="▶  Inicializar BIO-CHASSIS"
                        if _permiso("modules.run") else "Requiere RUNNER")
                    for b in getattr(self, "botones_modo", []):
                        b.configure(
                            state="normal" if _permiso("modules.run")
                            else "disabled")
                    for b in getattr(self, "botones_salud", []):
                        es_smart = b is getattr(self, "boton_smart", None)
                        ok = _permiso("scripts.root" if es_smart
                                      else "modules.run")
                        b.configure(state="normal" if ok else "disabled")
                    if getattr(self, "boton_smart", None) is not None:
                        self.boton_smart.configure(
                            text="SMART completo"
                            if _permiso("scripts.root")
                            else "SMART · Requiere FIXER")
                    ok = tipo in ("fin", "salud_fin")
                    atencion = tipo == "salud_atencion"
                    self.estado.configure(
                        text=texto,
                        text_color="green" if ok else
                        ("orange" if atencion else "red"))
                    self.lbl_chip_estado.configure(
                        text="● LISTO ✓" if ok else
                        ("● ATENCIÓN" if atencion else "● ERROR"),
                        text_color="green" if ok else
                        ("orange" if atencion else "red"))
                    if atencion and getattr(self, "asistente", None) is not None:
                        self.asistente.avisar(
                            "salud_manada",
                            "Salud de la manada: revisa el plan que te dejé.",
                            ia="pnx")
                    if tipo in ("salud_fin", "salud_atencion", "plan_pnx"):
                        try:
                            from TrinityOX.pnx.core import pnx_bridge as _bus3
                            self._ocultar_detalle()
                            if getattr(self, "panel_guiado", None) is not None:
                                datos = _bus3.plan_datos(ia="pnx")
                                self._plan_actual = datos
                                self.panel_guiado.mostrar_plan(
                                    datos["checklist"],
                                    _bus3.ultimos("pnx"),
                                    texto, datos=datos)
                                # BOOT-DOCTOR-PLAN-V1 acuse en
                                # el Deck al integrar arranque.
                                self._acuse_boot_doctor_plan(datos)
                                # HYGIENE-PNX-V1 acuse de higiene.
                                self._acuse_higiene_plan(datos)
                                # ANALYZE-PNX-V1 acuse del
                                # resumen del chasis.
                                self._acuse_analyze_plan(datos)
                                # DISK-PNX-V1 acuse de
                                # discos/SMART.
                                self._acuse_disk_plan(datos)
                                # TARJETA-PLAN-PNX-V1 el plan
                                # queda guardado al pintarlo: si
                                # SCS se cierra sin confirmar ni
                                # pausar, al volver PNX avisa el
                                # pendiente; si cerro limpio, el
                                # plan vacio apaga avisos viejos.
                                self._guardar_expediente()
                        except Exception as _error_plan:
                            # BOOT-DOCTOR-PLAN-V2 sin silencio:
                            # si el plan no se pinta, se dice.
                            self._escribir(
                                "[..] NO VALIDADO: el plan no "
                                "se pudo pintar (%s). Repite "
                                "Salud de la manada.\n"
                                % type(_error_plan).__name__)
                    if tipo in ("error", "salud_error"):
                        self._avisar_error(
                            f"Eso falló, pero no es el fin del mundo. Te armo el plan.")
                self._escribir(f"{texto}\n")
        except queue.Empty:
            pass
        self.after(10 if not self.cola.empty() else
                   (100 if getattr(self, 'ejecutando', False) else 1000),
                   self._revisar_cola)  # OPT-P1-V1

    def _avisar_error(self, texto):
        try:
            if getattr(self, "asistente", None) is None:
                # No venía del dashboard: crear uno propio en main_area.
                from ui.widgets.ia.notificacion_ia import AsistenteTrinity
                self.asistente = AsistenteTrinity(self.master)
            if self.asistente is not None:
                self.asistente.avisar("script_error", texto)
        except Exception:
            pass


    def _escribir(self, texto):
        # Igual que XNX: la fuente de la terminal no trae emoji y
        # Tk puede dejar la línea en blanco; se quitan solo los
        # caracteres fuera del BMP y selectores de variación.
        texto = "".join(c for c in texto if ord(c) <= 0xFFFF and ord(c) != 0xFE0F)
        self.terminal.configure(state="normal")
        self.terminal.insert("end", texto)
        self.terminal.see("end")
        self.terminal.configure(state="disabled")

        # OPT-P1-V1 tope de terminal: recorte por bloques.
        try:
            _lineas = int(self.terminal.index("end-1c").split(".")[0])
            if _lineas > 2000:
                self.terminal.configure(state="normal")
                self.terminal.delete("1.0", f"{_lineas - 2000}.0")
                self.terminal.configure(state="disabled")
        except Exception:
            pass

    def limpiar(self):
        self.terminal.configure(state="normal")
        self.terminal.delete("0.0", "end")
        self.terminal.configure(state="disabled")
        self.estado.configure(text="En espera", text_color="gray")
        self.lbl_chip_estado.configure(text="● EN ESPERA", text_color="gray")
