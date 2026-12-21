# PNX-CHAT-DECK-V1 chat escribible, titulo PrimeNodeX-Deck
# PNX-4-SECCIONES-AJUSTE-V2 sin anotaciones de desarrollo
# PNX-4-SECCIONES-VISUAL-V1 chat zona 3 siempre visible, sin Volver duplicado
# PNX-LAYOUT-PERSISTENCIA-V1
"""Chat amplio PNX: zona de trabajo grande, no cuadrito flotante.

Historial con scroll a todo el ancho, caja multilinea grande,
contexto del paso cargado, Volver al plan al mismo paso. Cada
mensaje se guarda redactado en el expediente IA+plan+paso+usuario
y se reanuda al volver, incluso tras reiniciar SCS.
"""
import threading
try:
    import customtkinter as ctk
except Exception:
    ctk=None
COLOR="#4dff88"

if ctk is not None:
    class PNXChatAmplio(ctk.CTkFrame):
        def __init__(self, master, on_volver=None, usuario=None, **kw):
            super().__init__(master, fg_color="transparent", **kw)
            self.on_volver=on_volver; self.usuario=usuario
            self.expediente=None; self.contexto=""; self._ocupado=False
            # PNX-CHAT-DECK-V1 rejilla: historial cede, entrada reservada
            self.grid_columnconfigure(0,weight=1)
            self.grid_rowconfigure(1,weight=1)
            cab=ctk.CTkFrame(self,fg_color="transparent")
            cab.grid(row=0,column=0,sticky="ew")
            self.lbl=ctk.CTkLabel(cab,text="PrimeNodeX-Deck",
                font=ctk.CTkFont(size=13,weight="bold"),text_color=COLOR)
            self.lbl.pack(side="left")
            self.salida=ctk.CTkTextbox(self,height=120,fg_color="#0d140d",
                text_color="white",font=ctk.CTkFont(size=12),wrap="word",
                border_width=1,border_color=COLOR)
            self.salida.grid(row=1,column=0,sticky="nsew",pady=(6,6))
            self.salida.configure(state="disabled")
            fila=ctk.CTkFrame(self,fg_color="transparent")
            fila.grid(row=2,column=0,sticky="ew")
            self.entrada=ctk.CTkTextbox(fila,height=64,fg_color="#111111",
                text_color="white",font=ctk.CTkFont(size=12),wrap="word")
            self.entrada.pack(side="left",fill="both",expand=True,padx=(0,6))
            self.btn=ctk.CTkButton(fila,text="Enviar",width=90,
                fg_color=COLOR,text_color="black",
                font=ctk.CTkFont(size=12,weight="bold"),command=self._enviar)
            self.btn.pack(side="right",fill="y")
            # PNX-CHAT-DECK-V1 escribir siempre: normal, foco, Enter
            self.entrada.configure(state="normal")
            self.entrada.bind("<Button-1>",lambda e: self.entrada.focus_set())
            self.entrada.bind("<Return>",self._enter)
            self.entrada.bind("<Shift-Return>",lambda e: None)
            self.after(150,self.entrada.focus_set)

        def abrir(self, expediente, contexto="", titulo=""):
            self.expediente=expediente; self.contexto=contexto or ""
            self.lbl.configure(text="PrimeNodeX-Deck")  # PNX-CHAT-DECK-V1 titulo unico
            self._pintar_historial()
            if contexto:
                self._escribir("PrimeNodeX",contexto,guardar=False)
            self.entrada.configure(state="normal")
            self.btn.configure(state="normal",text="Enviar")
            self.entrada.focus_set()

        def _enter(self, _evento=None):
            self._enviar(); return "break"

        def _pintar_historial(self):
            self.salida.configure(state="normal")
            self.salida.delete("1.0","end")
            hist=self.expediente.historial() if self.expediente else []
            for m in hist:
                quien={"usuario":"Tu","pnx":"PrimeNodeX","sistema":"Sistema"}.get(m.get("autor"),m.get("autor",""))
                self.salida.insert("end","%s: %s\n\n"%(quien,m.get("texto","")))
            if hist:
                self.salida.insert("end","— reanudado —\n\n")
            self.salida.see("end"); self.salida.configure(state="disabled")

        def _escribir(self, quien, texto, guardar=True, autor="pnx"):
            texto=str(texto).replace("**","")
            if guardar and self.expediente:
                try: self.expediente.guardar_mensaje(autor,texto)
                except Exception: pass
            self.salida.configure(state="normal")
            self.salida.insert("end","%s: %s\n\n"%(quien,texto))
            self.salida.see("end"); self.salida.configure(state="disabled")

        def _enviar(self):
            if self._ocupado: return
            mensaje=self.entrada.get("1.0","end-1c").strip()
            if not mensaje: return
            self.entrada.delete("1.0","end")
            self._escribir("Tu",mensaje,autor="usuario")
            # Comandos delegantes locales, sin nube ni root.
            if mensaje.startswith("/"):
                try:
                    from core import pnx_bridge as _bus
                    from core import sesion as _ses
                    r=_bus.responder_comando("pnx",mensaje,
                        puede_ejecutar=_ses.tiene_permiso("modules.run"))
                except Exception: r=None
                if r:
                    self._escribir("PrimeNodeX",r["respuesta"])
                    return
            self._ocupado=True; self.btn.configure(state="disabled",text="…")
            contexto=self.contexto
            contexto_enviar = getattr(self, "_contexto", "") or getattr(self, "contexto", "")
            if not contexto_enviar:
                try:
                    from core.pnx_bridge import _bus
                    contexto_enviar = "\n".join(_bus.plan_pnx())
                except Exception:
                    contexto_enviar = ""
            def trabajar():
                try:
                    from brain.chat_brain import ChatTrinity
                    resp=ChatTrinity().responder("pnx",mensaje,contexto)
                except Exception:
                    resp="NO VALIDADO: no pude consultar el cerebro PNX; tu mensaje quedo guardado en el expediente."
                try: self.after(0,lambda: self._recibir(resp))
                except Exception: pass
            threading.Thread(target=trabajar,daemon=True).start()

        def _recibir(self, resp):
            self._ocupado=False; self.btn.configure(state="normal",text="Enviar")
            self.entrada.configure(state="normal"); self.entrada.focus_set()
            self._escribir("PrimeNodeX",resp)
else:
    PNXChatAmplio=None
