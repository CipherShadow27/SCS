"""CPX: ejecucion."""
from .base import *


class CPXEjecucion:

    def ejecutar(self, modo="status"):
        if self.ejecutando or _coord_ocupado(self) or not _permiso("modules.run"):
            return
        self.ejecutando = _coord_tomar(self)
        if modo not in self.MODOS_LECTURA:
            modo = "status"
        self.boton.configure(state="disabled", text="Ejecutando...")
        for b in getattr(self, "botones_modo", []) + getattr(self, "botones_accion", []):
            b.configure(state="disabled")
        self.estado.configure(text="Ejecutando...", text_color="orange")
        self.lbl_chip_estado.configure(text="● EJECUTANDO…", text_color="orange")
        self._escribir("\n> Inicializando CypherX...\n")
        threading.Thread(target=self._hilo, args=(modo,), daemon=True).start()

    def _hilo(self, modo="status", con_root=False):
        """Corre los scripts reales de Fase 1, en orden, en la terminal.
        Si un script no existe en la ruta de la tabla, no finge éxito:
        marca ERROR y sale la tarjeta de PrimeNodeX."""
        try:
            if _scripts_fase1 is None:
                self.cola.put(("error", "NO VALIDADO: falta un componente interno"))  # OPT-P2-V1
                return
            scripts = _scripts_fase1("cpx")
            if not scripts:
                self.cola.put(("error", "Fase 1 sin scripts para CypherX"))
                return
            for script in scripts:
                nombre = script["nombre"]
                ruta = script.get("ruta_resuelta")
                if ruta is None:
                    self.cola.put(("log", f"> \u2715 {nombre} no encontrado."))
                    self.cola.put(("log", "  Detalle registrado en el log."))
                    self.cola.put(("log", "  Revisa el registro de chequeos antes de reintentar."))
                    self.cola.put(("error", f"Error: {nombre} no encontrado"))
                    return
                self.cola.put(("log", f"> Ejecutando {nombre} {modo} ..."))
                try:
                    env = dict(os.environ)
                    env["SCS_APP"] = "1"  # emergente lo hace Python, no bash
                    if con_root:
                        comando = _comando_pkexec(ruta, modo, "--confirmar")
                    else:
                        comando = ["bash", str(ruta), modo]
                    proc = subprocess.Popen(
                        comando, stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                        text=True, bufsize=1, env=env, start_new_session=True)
                    try:
                        from core.sistema import procesos_scs as _proc
                        _proc.registrar(proc, nombre, 'cpx')
                    except Exception:
                        pass
                except Exception as error:
                    self.cola.put(("error", f"Error al lanzar {nombre}: {error}"))
                    return
                try:
                    for linea in proc.stdout:
                        self.cola.put(("log", linea.rstrip("\n")))
                    codigo = proc.wait(timeout=_TIMEOUT_SEG)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    self.cola.put(("error", f"Error: {nombre} tard\u00f3 m\u00e1s de {_TIMEOUT_SEG} s, se detuvo"))
                    return
                if codigo != 0:
                    mensaje = _mensaje_pkexec(codigo) if con_root else None
                    if mensaje:
                        self.cola.put(("error", mensaje))
                    else:
                        self.cola.put(("error", f"Error: {nombre} termin\u00f3 con c\u00f3digo {codigo}"))
                    return
            self.cola.put(("fin", "CypherX listo ✓"))
        except Exception as error:
            self.cola.put(("error", f"Error: {error}"))


    def ejecutar_auditoria_trinity(self, bundle="cpx_audit"):
        # TRINITY-SCRIPTS-V1 auditoria segura + resumen PNX humano.
        if self.ejecutando or _coord_ocupado(self) or not _permiso("modules.run"):
            return
        self.ejecutando = _coord_tomar(self)
        self.boton.configure(state="disabled", text="Ejecutando...")
        for b in getattr(self, "botones_script", []) + getattr(self, "botones_modo", []) + getattr(self, "botones_accion", []) + getattr(self, "botones_trinity", []):
            try: b.configure(state="disabled")
            except Exception: pass
        self.estado.configure(text="Auditando...", text_color="orange")
        self.lbl_chip_estado.configure(text="● EJECUTANDO…", text_color="orange")
        self._escribir("\n> CypherX audita; PrimeNodeX resume en lenguaje humano...\n")
        threading.Thread(target=self._hilo_auditoria_trinity, args=(bundle,), daemon=True).start()

    def _hilo_auditoria_trinity(self, bundle):
        try:
            from core.registro import trinity_scripts as _trinity
            resultado = _trinity.run_bundle(bundle, emit=lambda linea: self.cola.put(("log", linea)))
            estado = resultado.get("estado")
            if estado == "error":
                self.cola.put(("error", "Auditoria con error: revisa el plan de PrimeNodeX"))
            elif estado == "atencion":
                self.cola.put(("fin", "Atencion: plan de PrimeNodeX listo"))
            elif estado == "no_validado":
                self.cola.put(("fin", "NO VALIDADO: plan de PrimeNodeX listo"))
            else:
                self.cola.put(("fin", "Auditoria en orden"))
        except Exception as error:
            self.cola.put(("error", f"NO VALIDADO: {type(error).__name__}"))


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
                if tipo in ("fin", "error", "plan_pnx"):
                    self.ejecutando = _coord_liberar(self)
                    for _b in getattr(self,"botones_catalogo",[]):
                        try: _b.configure(state="normal")
                        except Exception: pass
                    if tipo=="plan_pnx" and getattr(self,"boton_plan_pnx",None) is not None:
                        self.boton_plan_pnx.configure(state="normal")
                    if getattr(self,"panel_plan",None) is not None:
                        self.panel_plan.actualizar_estado(tipo, texto)
                    self.boton.configure(
                        state="normal" if _permiso("modules.run")
                        else "disabled",
                        text="▶  Inicializar ECM"
                        if _permiso("modules.run") else "Requiere RUNNER")
                    for b in getattr(self, "botones_modo", []):
                        b.configure(
                            state="normal" if _permiso("modules.run")
                            else "disabled")
                    for b in getattr(self, "botones_accion", []):
                        b.configure(
                            state="normal" if _permiso("scripts.root")
                            else "disabled")
                    self.estado.configure(
                        text=texto, text_color="green" if tipo == "fin" else "red")
                    self.lbl_chip_estado.configure(
                        text="● LISTO ✓" if tipo == "fin" else "● ERROR",
                        text_color="green" if tipo == "fin" else "red")
                    if tipo == "error":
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
