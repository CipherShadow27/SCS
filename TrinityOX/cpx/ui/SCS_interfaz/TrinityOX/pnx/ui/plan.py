"""PNX: plan."""
from .base import *


class PNXPlan:
    def _accion_plan_pnx(self, accion):
        # PLAN-CIERRE-V1 Confirmar hecho / pausa / retomar: guardar
        # el avance y sincronizar el Deck. Antes "paso_hecho" caia
        # en vacio y el chat seguia en el contexto del paso 1.
        # ACUSE-CONFIRMAR-PLAN-V1 ademas, al confirmar PrimeNodeX
        # responde en su Deck que recibio la instruccion.
        if accion in ("paso_hecho", "plan_pausado", "plan_retomado"):
            self._guardar_expediente()
            panel = getattr(self, "panel_guiado", None)
            if panel is not None and panel.checklist.terminado() \
                    and panel.checklist.pasos:
                self.estado.configure(
                    text="Todo en orden: plan completado",
                    text_color="green")
                try:
                    self.lbl_chip_estado.configure(
                        text="● LISTO ✓", text_color="green")
                except Exception:
                    pass
                if getattr(self, "_paso_chat", None) is not None \
                        or accion == "paso_hecho":
                    # Deck a contexto de cierre, sin numero de paso.
                    self.abrir_chat_pnx()
            elif panel is not None \
                    and getattr(self, "_paso_chat", None) is not None:
                # El Deck sigue al paso actual, no se queda en el
                # paso que el operador acaba de confirmar.
                self.abrir_chat_pnx(panel.checklist.actual())
            elif accion == "paso_hecho" and panel is not None \
                    and panel.checklist.pasos:
                # Deck aun sin paso del plan: abrirlo en el paso
                # actual para que el acuse se vea y se guarde en
                # el expediente de ese paso, no en un hilo ajeno.
                self.abrir_chat_pnx(panel.checklist.actual())
            if accion == "paso_hecho" and panel is not None:
                self._acuse_confirmar_plan_pnx(panel)
            return
        # CORRECCION-ACUSE-PNX-V1 boton dentro del paso: SMART
        # completo con su doble confirmacion y permiso FIXER de
        # ejecutar_salud. Esta rama vivia en este metodo; al
        # insertar _acuse_confirmar_plan_pnx quedo dentro de el,
        # donde "accion" no existe (NameError al Confirmar) y
        # Automatizar SMART ya no llegaba aqui.
        if accion == "smart_full":
            self.ejecutar_salud("smart_full")

    def _acuse_confirmar_plan_pnx(self, panel):
        # ACUSE-CONFIRMAR-PLAN-V1 acuse local y determinista de
        # PrimeNodeX en su Deck, sin Groq: confirma el paso
        # recien hecho y nombra el siguiente o el cierre. Se
        # escribe tras mover el Deck, asi queda visible al
        # final y guardado en el expediente del paso siguiente
        # (general al cerrar). Reabrir/reiniciar solo repinta
        # el historial: no se duplica.
        chk = panel.checklist
        indice = getattr(chk, "indice", 0)
        if not chk.pasos or indice < 1:
            return
        hecho = chk.pasos[indice - 1]
        num = hecho.get("paso", indice) \
            if isinstance(hecho, dict) else indice
        siguiente = chk.actual()
        if siguiente is None:
            texto = ("Recibido. Paso %s confirmado. "
                     "Todo en orden: plan completado." % num)
            esperado = "general"
        else:
            num_sig = siguiente.get("paso", indice + 1) \
                if isinstance(siguiente, dict) else indice + 1
            titulo = ""
            if isinstance(siguiente, dict):
                titulo = str(siguiente.get("titulo", "")).strip()
                titulo = titulo.rstrip(".")
            texto = ("Recibido. Paso %s confirmado. "
                     "Seguimos con el paso %s%s." % (
                         num, num_sig,
                         (": " + titulo) if titulo else ""))
            esperado = str(num_sig)
        deck = getattr(self, "chat_amplio", None)
        escribir = getattr(deck, "_escribir", None)
        if deck is None or not callable(escribir):
            return
        # Mismo aviso dos veces en la sesion: un solo acuse.
        if getattr(self, "_ultimo_acuse_plan", None) == (indice, texto):
            return
        self._ultimo_acuse_plan = (indice, texto)
        exp = getattr(deck, "expediente", None)
        try:
            if exp is not None \
                    and str(getattr(exp, "paso", "")) == esperado:
                hist = []
                try:
                    hist = exp.historial() or []
                except Exception:
                    hist = []
                if hist and hist[-1].get("texto") == texto:
                    return  # ya estaba guardado, no duplicar
                escribir("PrimeNodeX", texto,
                         guardar=True, autor="ia")
            else:
                # Sin expediente de ese paso (sin sesion): acuse
                # visible, sin guardarlo en un hilo ajeno.
                escribir("PrimeNodeX", texto,
                         guardar=False, autor="ia")
        except Exception:
            # El avance ya quedo guardado y la etiqueta lo dice;
            # un fallo al pintar el acuse no rompe Confirmar.
            pass
        # CORRECCION-ACUSE-PNX-V1 aqui terminaba infiltrada la
        # rama smart_full de _accion_plan_pnx: "accion" no
        # existe en este metodo y cada Confirmar hecho cerraba
        # con NameError tras escribir el acuse. Ya volvio a su
        # metodo; el acuse termina aqui.

    def _acuse_boot_doctor_plan(self, datos):
        # BOOT-DOCTOR-PLAN-V1 texto de arranque sin cambios.
        self._acuse_evidencia_plan(
            datos, "pnx_arranque", "_ultimo_acuse_boot",
            "Recibido. Evidencia de arranque integrada al "
            "plan. Precaución: puede ser un falso positivo; "
            "verifica antes de tocar nada y deja pendientes "
            "si no es el momento.",
            "Recibido. El arranque quedó sin validar y te lo "
            "dejé en el plan. No es un fallo confirmado: "
            "verifícalo cuando puedas o déjalo pendiente y "
            "retómalo cuando tú decidas.")

    def _acuse_higiene_plan(self, datos):
        # HYGIENE-PNX-V1 mismo acuse, evidencia de higiene.
        self._acuse_evidencia_plan(
            datos, "pnx_higiene", "_ultimo_acuse_higiene",
            "Recibido. Evidencia de higiene integrada al "
            "plan. Precaución: el conteo de paquetes sale de "
            "la caché local de APT y puede ir atrasado; "
            "verifica antes de actualizar y deja pendientes "
            "si no es el momento.",
            "Recibido. La higiene quedó sin validar y te la "
            "dejé en el plan. No es un fallo confirmado: "
            "verifícala cuando puedas o déjala pendiente y "
            "retómala cuando tú decidas.")

    def _acuse_analyze_plan(self, datos):
        # ANALYZE-PNX-V1 mismo acuse, resumen del chasis.
        self._acuse_evidencia_plan(
            datos, "pnx_tostadora", "_ultimo_acuse_analyze",
            "Recibido. Resumen del chasis integrado al plan. "
            "Precaución: un servicio fallido puede ser de "
            "una sola corrida y la RAM puede ser presión "
            "momentánea; verifica antes de tocar nada y deja "
            "pendientes si no es el momento.",
            "Recibido. El resumen del chasis quedó sin "
            "validar y te lo dejé en el plan. No es un fallo "
            "confirmado: repite Inicializar BIO-CHASSIS "
            "cuando puedas o déjalo pendiente y retómalo "
            "cuando tú decidas.")

    def _acuse_disk_plan(self, datos):
        # DISK-PNX-V1 mismo acuse, discos y SMART.
        self._acuse_evidencia_plan(
            datos, "pnx_discos", "_ultimo_acuse_disk",
            "Recibido. Evidencia de discos integrada al plan. "
            "Precaución: verifica el respaldo antes de tocar "
            "nada y deja pendientes si no es el momento.",
            "Recibido. SMART quedó sin validar y te lo dejé "
            "en el plan. No es un fallo confirmado: "
            "Automatizar pide la contraseña una sola vez "
            "cuando tú decidas, o déjalo pendiente.")

    def _acuse_evidencia_plan(self, datos, clave_plan,
                              attr_dedupe, texto_atencion,
                              texto_no_validado):
        # BOOT-DOCTOR-PLAN-V1 + HYGIENE-PNX-V1 PrimeNodeX acusa
        # en su Deck que la evidencia ya esta en el plan, con la
        # precaucion de falso positivo. Una vez por plan y clave
        # (dedupe por timestamp y titulos); el Deck queda en el
        # contexto del paso y Confirmar hecho acusa como ya
        # hacia. Sin paso de esa clave, silencio: no se inventa.
        try:
            pasos = (datos or {}).get("checklist") or []
            pasos_clave = [p for p in pasos
                           if isinstance(p, dict)
                           and p.get("clave") == clave_plan]
            if not pasos_clave:
                return
            clave_dedupe = (str((datos or {}).get("timestamp")),
                            tuple(p.get("titulo")
                                  for p in pasos_clave))
            if getattr(self, attr_dedupe, None) == clave_dedupe:
                return
            setattr(self, attr_dedupe, clave_dedupe)
            paso = pasos_clave[0]
            texto = (texto_no_validado
                     if "validación" in str(paso.get("titulo", ""))
                     else texto_atencion)
            self.abrir_chat_pnx(paso)
            deck = getattr(self, "chat_amplio", None)
            escribir = getattr(deck, "_escribir", None)
            if deck is None or not callable(escribir):
                return
            exp = getattr(deck, "expediente", None)
            esperado = str(paso.get("paso", "general"))
            guardar = bool(exp is not None and str(
                getattr(exp, "paso", "")) == esperado)
            if guardar:
                try:
                    hist = exp.historial() or []
                except Exception:
                    hist = []
                if hist and hist[-1].get("texto") == texto:
                    return
            escribir("PrimeNodeX", texto, guardar=guardar,
                     autor="ia")
        except Exception:
            # El plan ya quedo pintado; un fallo del acuse no
            # rompe la revision ni la pantalla.
            pass

    def mostrar_plan_pnx(self):
        # Tarjeta/sidebar abren el plan ya armado, sin re-ejecutar.
        # Sin evidencia en sesion, corre Salud una sola vez.
        try:
            from TrinityOX.pnx.core import pnx_bridge as _bus
            # PLAN-POR-PANTALLA-V3 PNX solo ve lo suyo.
            datos = _bus.plan_datos(ia="pnx")
            # PLAN-CIERRE-V1 sin esto _guardar_expediente no guardaba.
            self._plan_actual = datos
            if datos.get("resumen"):
                self._ocultar_detalle()
                if getattr(self, "panel_guiado", None) is not None:
                    self.panel_guiado.mostrar_plan(
                        datos["checklist"], _bus.ultimos("pnx"),
                        "Plan listo: empieza en el paso 1", datos=datos)
                self.estado.configure(text="Plan PNX listo",
                                      text_color="green")
                return
        except Exception:
            pass
        if _permiso("modules.run"):
            self.ejecutar_salud("plan")

    # PNX-LAYOUT-PERSISTENCIA-V1 metodos layout/expediente.
    def _usuario_sesion(self):
        try:
            from core import sesion as _s
            for fn in ("usuario","usuario_actual","username"):
                f=getattr(_s,fn,None)
                if callable(f) and f(): return str(f())
            u=getattr(_s,"USUARIO",None) or getattr(_s,"usuario_actual",None)
            if u: return str(u)
        except Exception: pass
        return None

    def _expediente(self, paso="general"):
        usuario=self._usuario_sesion()
        if not usuario: return None
        try:
            from core.registro.expediente import Expediente, plan_id
            plan=plan_id(self._plan_actual) if self._plan_actual else "chat_libre"
            return Expediente(usuario,"pnx",plan,str(paso))
        except Exception:
            return None

    def _guardar_expediente(self):
        exp=self._expediente()
        if exp and self._plan_actual:
            try:
                indice=self.panel_guiado.checklist.indice if self.panel_guiado else 0
                exp.guardar_plan(self._plan_actual,indice)
            except Exception: pass

    def _restaurar_expediente(self):
        # TARJETA-PLAN-PNX-V1 reanudar el ultimo plan PNX guardado
        # tras reiniciar SCS, mismo paso. Lee el mismo modulo que
        # la tarjeta de Genesis: lo que la tarjeta anuncia es lo
        # que aqui se ve. Un plan mezclado de antes no se reanuda.
        usuario = self._usuario_sesion()
        if not usuario:
            return
        try:
            from TrinityOX.pnx.core.plan_pnx_pendiente import leer_ultimo_plan
            ultimo = leer_ultimo_plan(usuario)
            if not ultimo:
                return
            datos = ultimo["datos"]
            pasos = ultimo["pasos"]
            self._plan_actual = datos
            if self.panel_guiado is not None and pasos:
                estado = ("Plan reanudado: seguimiento guardado"
                          if ultimo["pendiente"] else
                          "Todo en orden: plan completado, paso a paso.")
                self.panel_guiado.mostrar_plan(
                    pasos, [], estado, datos=datos,
                    indice=ultimo["indice"])
        except Exception:
            pass

    def _mostrar_zona(self, chat=False):
        # PNX-4-SECCIONES-VISUAL-V1 plan y chat siempre visibles.
        for w in (getattr(self, 'panel_guiado', None), getattr(self, 'chat_amplio', None)):
            if w is not None:
                try: w.grid()
                except Exception: pass
    def abrir_chat_pnx(self, paso=None):
        # Deck con contexto del paso y su expediente.
        # PLAN-CIERRE-V1 sin paso explicito: paso actual del plan, o
        # contexto de cierre si ya se confirmaron todos. Nunca el
        # paso 1 por inercia.
        panel=getattr(self,"panel_guiado",None)
        cierre=False
        if paso is None and panel is not None and panel.checklist.pasos:
            if panel.checklist.terminado():
                cierre=True
            else:
                paso=panel.checklist.actual()
        self._paso_chat=paso
        numero=paso.get("paso","general") if isinstance(paso,dict) else "general"
        exp=self._expediente(numero)
        contexto=""
        if cierre:
            contexto=("Plan Guiado PrimeNodeX completado: los %d pasos "
                      "quedaron confirmados. Todo en orden; no repitas "
                      "ningun paso ya hecho." % len(panel.checklist.pasos))
        elif isinstance(paso,dict):
            contexto=("Paso %s: %s. %s"%(numero,paso.get("titulo",""),paso.get("texto","")))
        if self.chat_amplio is not None and exp is not None:
            self._mostrar_zona(chat=True)
            self.chat_amplio.abrir(exp,contexto,
                f"PrimeNodeX-Deck #{numero}"
                if isinstance(paso,dict) else "PrimeNodeX-Deck")
        elif self.chat_amplio is not None:
            self.estado.configure(text="Sin sesion: chat sin expediente",text_color="orange")

    def _volver_plan(self):
        self._guardar_expediente(); self._mostrar_zona(chat=False)

    def _automatizar_pnx(self, accion, paso):
        # Solo registrada segura; root FIXER doble confirmacion existente.
        from TrinityOX.pnx.core.acciones_pnx import puede_automatizar, texto_confirmacion
        permisos=[]
        try:
            from core import sesion as _s
            for p in ("modules.run","scripts.root"):
                if _s.tiene_permiso(p): permisos.append(p)
        except Exception: pass
        if not puede_automatizar(accion,permisos):
            self.estado.configure(text="Automatizar requiere %s"%(
                "FIXER" if accion["tipo"]=="root" else "RUNNER"),text_color="orange")
            return
        if not getattr(self,"_auto_confirmar",None)==accion["clave"]:
            self._auto_confirmar=accion["clave"]
            self._escribir("\n[PNX] "+texto_confirmacion(accion)+
                           "\nPulsa Automatizar otra vez para confirmar.\n")
            self.estado.configure(text="Confirma automatizar: %s"%accion["titulo"],text_color="orange")
            return
        self._auto_confirmar=None
        exp=self._expediente(paso.get("paso","general") if isinstance(paso,dict) else "general")
        if exp:
            try: exp.guardar_mensaje("sistema","Automatizar: "+accion["titulo"])
            except Exception: pass
        if accion["clave"]=="smart_full":
            self.ejecutar_salud("smart_full")  # una elevacion, verifica al volver a Salud
        else:
            self.ejecutar_salud("plan")  # lectura + verificacion del chequeo

    def pedir_plan_pnx(self, paso=None):
        # PNX-LAYOUT-PERSISTENCIA-V1 Deck, no cuadrito.
        if paso is None and getattr(self,"panel_guiado",None) is not None:
            paso=self.panel_guiado.checklist.actual()
        self.abrir_chat_pnx(paso)
