# PNX-AJUSTE-FINAL-VISUAL-V3 plan mas ancho/alto, texto sin cortar
# PNX-4-SECCIONES-AJUSTE-V2 plan parejo, sin anotaciones
# PNX-4-SECCIONES-VISUAL-V1 anchos zona plan, sin Ver detalle duplicado
# PNX-LAYOUT-PERSISTENCIA-V1
"""Plan guiado PNX zona grande: pasos, automatizar seguro, chat amplio.

Cada paso trae sus botones: Automatizar solucion (solo accion
registrada segura), Explicar en chat (chat amplio con contexto y
expediente del paso), Hecho siguiente paso, Ver detalle terminal.
Sin indice falso.
"""
try:
    import customtkinter as ctk
except Exception:
    ctk=None
COLOR="#4dff88"; AMBAR="#ffb020"

class ChecklistGuiado:
    def __init__(self,pasos=None):
        self.pasos=list(pasos or []); self.indice=0; self.resultados=[]
    def cargar(self,pasos,indice=0):
        self.pasos=list(pasos or []); self.indice=max(0,min(int(indice),len(self.pasos)))
        self.resultados=[]
    def actual(self):
        return self.pasos[self.indice] if self.indice<len(self.pasos) else None
    def avanzar(self,resultado=""):
        paso=self.actual()
        if paso is None: return None
        self.resultados.append({"paso":paso.get("paso",self.indice+1),
                                "resultado":str(resultado or "")[:500]})
        self.indice+=1; return self.actual()
    def terminado(self): return self.indice>=len(self.pasos)
    @staticmethod
    def texto_indice(datos):
        if not datos: return "Sin indice: aun no hay plan"
        if datos.get("indice") is not None:
            return "Indice de salud validado: %d/100"%datos["indice"]
        return "Sin indice: %s"%(datos.get("indice_motivo") or "falta validar")

if ctk is not None:
    class PNXGuidedAuditFrame(ctk.CTkFrame):
        def __init__(self,master,on_explicar=None,on_detalle=None,
                     on_accion=None,on_automatizar=None,puede_ejecutar=True,**kw):
            super().__init__(master,fg_color="transparent",**kw)
            self.on_explicar=on_explicar; self.on_detalle=on_detalle
            self.on_accion=on_accion; self.on_automatizar=on_automatizar
            self.puede_ejecutar=puede_ejecutar
            self.checklist=ChecklistGuiado(); self._datos=None
            ctk.CTkLabel(self,text="Plan guiado PrimeNodeX",
                font=ctk.CTkFont(size=13,weight="bold"),text_color=COLOR).pack(anchor="w")
            self.lbl_estado=ctk.CTkLabel(self,
                text="Pulsa Salud de la manada: aqui aparece el plan.",
                font=ctk.CTkFont(size=11),text_color="gray",wraplength=self._ancho_texto(),justify="left")
            self.lbl_estado.pack(anchor="w",pady=(2,4))
            self.scroll=ctk.CTkScrollableFrame(self,height=10,fg_color="#0d140d",
                border_width=1,border_color=COLOR)
            self.scroll.pack(fill="both",expand=True)
            self._ancho_previo=0; self._repintar_id=None
            self.bind("<Configure>",self._al_redimensionar)  # PNX-AJUSTE-FINAL-VISUAL-V3
            self._vacio()

        def _ancho_texto(self):
            # PNX-AJUSTE-FINAL-VISUAL-V3 wrap segun ancho real de la
            # zona: ninguna linea del plan se corta.
            ancho = self.winfo_width()
            if ancho < 100:
                return 540
            return max(300, ancho - 64)

        def _al_redimensionar(self, _evento=None):
            ancho = self.winfo_width()
            if abs(ancho - getattr(self, "_ancho_previo", 0)) < 24:
                return
            self._ancho_previo = ancho
            if getattr(self, "_repintar_id", None):
                try:
                    self.after_cancel(self._repintar_id)
                except Exception:
                    pass
            self._repintar_id = self.after(250, self._repintar_plan)

        def _repintar_plan(self):
            self._repintar_id = None
            try:
                self.lbl_estado.configure(
                    wraplength=self._ancho_texto())
            except Exception:
                pass
            if getattr(self, "_datos", None):
                self._pintar()
            else:
                for w in self.scroll.winfo_children():
                    w.destroy()
                self._vacio()

        def _vacio(self):
            ctk.CTkLabel(self.scroll,text="Resumen de cada chequeo y pasos del plan. "
                "Aqui ves el resumen y los pasos.",
                font=ctk.CTkFont(size=11),text_color="gray",wraplength=self._ancho_texto(),
                justify="left").pack(anchor="w",padx=10,pady=8)
        def mostrar_plan(self,pasos,evidencias=None,estado="",datos=None,indice=0):
            if datos is None:
                datos={"checklist":list(pasos or []),"resumen":[],"indice":None,
                       "indice_motivo":"falta validar el plan"}
            self._datos=datos
            self.checklist.cargar(datos.get("checklist") or pasos,indice=indice)
            self.lbl_estado.configure(text="%s · %s"%(
                estado or "Plan listo",ChecklistGuiado.texto_indice(datos)))
            self._pintar()
        def _pintar(self):
            for w in self.scroll.winfo_children(): w.destroy()
            datos=self._datos or {}
            try:
                from core.acciones_pnx import accion_para_paso
            except Exception:
                accion_para_paso=lambda p: None
            for r in datos.get("resumen") or []:
                ctk.CTkLabel(self.scroll,text="%s: %s. Ganaste: %s."%(
                    r.get("etiqueta",""),r.get("marca",""),r.get("beneficio","")),
                    font=ctk.CTkFont(size=11,weight="bold"),
                    text_color=COLOR if r.get("estado")=="ok" else AMBAR,
                    wraplength=self._ancho_texto(),justify="left").pack(anchor="w",padx=10,pady=(6,0))
            for i,paso in enumerate(self.checklist.pasos):
                actual=i==self.checklist.indice; hecho=i<self.checklist.indice
                tarjeta=ctk.CTkFrame(self.scroll,fg_color="#12240f" if actual else "#101010",
                    border_width=1,border_color=COLOR if actual else "#335533",corner_radius=6)
                tarjeta.pack(fill="x",padx=8,pady=5)
                marca="✓" if hecho else "▶" if actual else "·"
                ctk.CTkLabel(tarjeta,text="%s PASO %s: %s"%(marca,paso.get("paso",i+1),paso.get("titulo","")),
                    font=ctk.CTkFont(size=12,weight="bold"),
                    text_color=COLOR if actual else "white",wraplength=self._ancho_texto(),
                    justify="left").pack(anchor="w",padx=10,pady=(6,2))
                ctk.CTkLabel(tarjeta,text=paso.get("texto",""),font=ctk.CTkFont(size=11),
                    text_color="white",wraplength=self._ancho_texto(),justify="left").pack(anchor="w",padx=10,pady=(0,2))
                for ev in paso.get("evidencia") or []:
                    ctk.CTkLabel(tarjeta,text="• "+str(ev),font=ctk.CTkFont(size=11),
                        text_color="#c8e6c9",wraplength=self._ancho_texto(),justify="left").pack(anchor="w",padx=22,pady=(0,1))
                if actual:
                    fila=ctk.CTkFrame(tarjeta,fg_color="transparent")
                    fila.pack(anchor="w",padx=10,pady=(6,8))
                    accion=accion_para_paso(paso)
                    if accion:
                        ctk.CTkButton(fila,text="Automatizar solucion",
                            fg_color=COLOR,text_color="black",
                            font=ctk.CTkFont(size=11,weight="bold"),
                            state="normal" if self.puede_ejecutar else "disabled",
                            command=lambda a=accion,p=paso: self.on_automatizar and self.on_automatizar(a,p)
                        ).pack(side="left",padx=3)
                    ctk.CTkButton(fila,text="Explicar en chat",fg_color="transparent",
                        border_width=1,border_color=COLOR,
                        command=lambda p=paso: self.on_explicar and self.on_explicar(p)
                    ).pack(side="left",padx=3)
                    ctk.CTkButton(fila,text="Hecho, siguiente paso",fg_color="transparent",
                        border_width=1,border_color=COLOR,
                        state="normal" if self.puede_ejecutar else "disabled",
                        command=self._hecho).pack(side="left",padx=3)
            if self.checklist.terminado() and self.checklist.pasos:
                ctk.CTkLabel(self.scroll,text="Checklist completo. PrimeNodeX contigo.",
                    font=ctk.CTkFont(size=11,weight="bold"),text_color=COLOR).pack(anchor="w",padx=10,pady=6)
        def _hecho(self):
            self.checklist.avanzar(""); self._pintar()
            if self.on_accion: self.on_accion("paso_hecho")
else:
    PNXGuidedAuditFrame=None
