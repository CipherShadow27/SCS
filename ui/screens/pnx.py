"""
BIGSHADOW LABS | Shadow Core Security
PrimeNodeX Engine 0.1.0-beta "Genesis"
Author: CypherWolf

@Module: pnx.py
@Description: Pantalla de PrimeNodeX (PRI) con terminal embebida.
    Copia este archivo a ui/screens/pnx.py, reemplazando el
    esqueleto vacío. El dashboard lo importa como PrimeNodeXFrame
    (y también como PNXFrame, por compatibilidad).

    La terminal corre dentro de la misma ventana, sin abrir
    otra ventana. Los scripts corren en un hilo aparte para
    que la interfaz no se congele.
"""

import math
import os
import queue
import random
import subprocess
import threading
import time
import tkinter as tk
from datetime import datetime
from pathlib import Path

try:
    from core.scripts_fase1 import scripts_para as _scripts_fase1
    from core.scripts_fase1 import TIMEOUT_SEG as _TIMEOUT_SEG
    _FALLA_REGISTRO = None
except Exception as _err_registro:  # sin core/ en el path, o archivo ausente
    _scripts_fase1 = None
    _TIMEOUT_SEG = 120
    _FALLA_REGISTRO = _err_registro

import customtkinter as ctk

try:
    from PIL import Image
except Exception:
    Image = None

COLOR = "#00cc00"


def _permiso(clave):
    """ROLES-BD-V1: permiso por acción; sin sesión, nada."""
    try:
        from core import sesion as _sesion_roles
        return bool(_sesion_roles.tiene_permiso(clave))
    except Exception:
        return False


def _color_perfil(theme, default=COLOR):
    """Color principal de PrimeNodeX, desde el ThemeManager si existe."""
    try:
        if theme is not None and hasattr(theme, "get_ai_color"):
            c = theme.get_ai_color("primenodex", "primary")
            if c:
                return c
        if theme is not None and hasattr(theme, "get_ai_profile"):
            perfil = theme.get_ai_profile("primenodex") or {}
            if isinstance(perfil, dict) and perfil.get("primary"):
                return perfil["primary"]
    except Exception:
        pass
    return default


class PrimeNodeXFrame(ctk.CTkFrame):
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

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        # Encabezado centrado, como en Génesis: imagen, nombre,
        # rol, y chips de script / canal / estado.
        encabezado = ctk.CTkFrame(self, fg_color="transparent")
        encabezado.grid(row=0, column=0, sticky="ew", padx=16, pady=(10, 2))
        self._foto_main = None
        lbl_img = ctk.CTkLabel(encabezado, text="●", font=ctk.CTkFont(size=32, weight="bold"), text_color="#4dff88")
        lbl_img.pack()
        if Image is not None:
            for base in [Path(__file__).resolve().parents[2], Path.cwd()]:
                ruta_img = base / "assets/images/trinityox/pnx/main_pnx.png"
                if ruta_img.is_file():
                    try:
                        img_main = Image.open(ruta_img).convert("RGBA")
                        self._foto_main = ctk.CTkImage(light_image=img_main, dark_image=img_main, size=(64, 64))
                        lbl_img.configure(image=self._foto_main, text="")
                        break
                    except Exception:
                        pass
        ctk.CTkLabel(
            encabezado, text="PrimeNodeX  [PRI]",
            font=ctk.CTkFont(size=22, weight="bold"), text_color="#4dff88",
        ).pack()
        ctk.CTkLabel(
            encabezado, text="Lógica / arquitectura  ·  Protegiendo la manada con garras digitales",
            font=ctk.CTkFont(size=13), text_color="gray",
        ).pack()
        fila_chips = ctk.CTkFrame(encabezado, fg_color="transparent")
        fila_chips.pack(pady=(6, 2))
        ctk.CTkLabel(
            fila_chips, text="SCRIPT: scs_pnx_analyze_system.sh · lectura",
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
        barra_term.grid(row=1, column=0, sticky="ew", padx=16, pady=(4, 4))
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
        self.lbl_reloj.pack(side="right")
        self.after(200, self._actualizar_reloj)

        self.terminal = ctk.CTkTextbox(
            self, font=("JetBrains Mono", 13),
            fg_color="black", text_color="#4dff88",
            border_width=1, border_color="#00cc00",
        )
        self.terminal.grid(row=3, column=0, sticky="nsew", padx=16)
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
        self.canvas_pulso.grid(row=4, column=0, sticky="ew", padx=16, pady=(6, 0))
        self.after(200, self._animar_pulso)

        fila = ctk.CTkFrame(self, fg_color="transparent")
        fila.grid(row=5, column=0, sticky="ew", padx=16, pady=(12, 16))

        self.boton = ctk.CTkButton(
            fila,
            text="▶  Inicializar PrimeNodeX" if _permiso("modules.run")
            else "Requiere RUNNER",
            fg_color=self.color, text_color="black",
            font=ctk.CTkFont(size=13, weight="bold"),
            state="normal" if _permiso("modules.run") else "disabled",
            command=self.ejecutar,
        )
        self.boton.pack(side="left")

        self._detalle_visible = False  # PNX-PLAN-VISIBLE-V1
        ctk.CTkButton(
            fila, text="Ver detalle", fg_color="transparent",
            border_width=1, border_color=self.color,
            command=self._ver_detalle,
        ).pack(side="left", padx=10)

        self.botones_modo = []  # TRINITY-SCRIPTS-V1: Inicializar incluye discos/actualizaciones/servicios

        self.estado = ctk.CTkLabel(fila, text="En espera", text_color="gray")
        self.estado.pack(side="right")

        # SALUD-MANADA-PNX-V1: chequeos PNX sin root + SMART FIXER.
        fila_salud = ctk.CTkFrame(self, fg_color="transparent")
        fila_salud.grid(row=6, column=0, sticky="ew", padx=16, pady=(0, 14))
        self.botones_salud = []
        self._smart_confirmar = False
        for etiqueta, clave in [("Salud de la manada", "plan")]:  # PNX-UNIFICADO-V1 3 acciones
            b = ctk.CTkButton(
                fila_salud, text=etiqueta, fg_color="transparent",
                border_width=1, border_color=self.color,
                state="normal" if _permiso("modules.run") else "disabled",
                command=lambda c=clave: self.ejecutar_salud(c))
            b.pack(side="left", padx=4)
            self.botones_salud.append(b)
        self.boton_smart = ctk.CTkButton(
            fila_salud,
            text="SMART completo" if _permiso("scripts.root")
            else "SMART · Requiere FIXER",
            fg_color="transparent", border_width=1,
            border_color=self.color,
            state="normal" if _permiso("scripts.root") else "disabled",
            command=lambda: self.ejecutar_salud("smart_full"))
        self.boton_smart.pack(side="left", padx=4)
        self.botones_salud.append(self.boton_smart)


        # PNX-UNIFICADO-V1 panel guiado sustituye catalogo duplicado.
        self.botones_catalogo=[]; self._ultimo_evento_colectivo=None
        self.boton_plan_pnx=None
        try:
            from ui.widgets.pnx_guided_audit import PNXGuidedAuditFrame
            self.panel_guiado=PNXGuidedAuditFrame(
                self, on_explicar=self.pedir_plan_pnx,
                on_detalle=self._ver_detalle,
                on_accion=self._accion_plan_pnx,
                on_automatizar=self._automatizar_pnx,
                puede_ejecutar=_permiso("modules.run"))
            self.panel_guiado.grid(row=7,column=0,sticky="nsew",padx=16,pady=(0,10))
            # PNX-LAYOUT-PERSISTENCIA-V1 zona C alterna plan/chat amplio.
            self.chat_amplio=None; self._plan_actual=None; self._paso_chat=None
            try:
                from ui.widgets.pnx_chat_amplio import PNXChatAmplio
                self.chat_amplio=PNXChatAmplio(self,on_volver=self._volver_plan)
                self.chat_amplio.grid(row=7,column=0,sticky="nsew",padx=16,pady=(0,10))
                self.chat_amplio.grid_remove()
            except Exception:
                self.chat_amplio=None
            self._restaurar_expediente()
        except Exception:
            self.panel_guiado=None
        self.after(100, self._revisar_cola)

    def _actualizar_reloj(self):
        if not self.winfo_exists():
            return
        try:
            self.lbl_reloj.configure(text=datetime.now().strftime("%H:%M:%S"))
        except Exception:
            pass
        self.after(1000, self._actualizar_reloj)

    def _animar_pulso(self):
        if not self.winfo_exists():
            return
        try:
            self._pulso_t += 0.35
            y = 14 + int(math.sin(self._pulso_t) * 6) + random.randint(-2, 2)
            if random.random() < 0.05:
                y += random.choice([-10, 10])
            y = max(2, min(26, y))
            self._pulso_puntos.append(y)
            self._pulso_puntos.pop(0)
            coords = []
            for i, valor in enumerate(self._pulso_puntos):
                coords.extend([i * 6, valor])
            self.canvas_pulso.delete("all")
            self.canvas_pulso.create_line(coords, fill=self._pulso_color, width=1)
        except Exception:
            pass
        self.after(70, self._animar_pulso)

    def ejecutar(self, modo="status"):
        if self.ejecutando or not _permiso("modules.run"):
            return
        self.ejecutando = True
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
                self.cola.put(("error", "Fase 1 no configurada: falta core/scripts_fase1.py"))
                return
            scripts = _scripts_fase1("pnx")
            if not scripts:
                self.cola.put(("error", "Fase 1 sin scripts para PrimeNodeX"))
                return
            for script in scripts:
                nombre = script["nombre"]
                ruta = script.get("ruta_resuelta")
                if ruta is None:
                    self.cola.put(("log", f"> \u2715 {nombre} no encontrado."))
                    self.cola.put(("log", f"  Buscado en: {script.get('ruta')}"))
                    self.cola.put(("log", "  Corrige la ruta en core/scripts_fase1.py"))
                    self.cola.put(("error", f"Error: {nombre} no encontrado"))
                    return
                self.cola.put(("log", f"> Ejecutando {nombre} {modo} ..."))
                try:
                    env = dict(os.environ)
                    env["SCS_APP"] = "1"  # emergente lo hace Python, no bash
                    comando = ["bash", str(ruta), modo]
                    proc = subprocess.Popen(
                        comando, stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                        text=True, bufsize=1, env=env, start_new_session=True)
                    try:
                        from core import procesos_scs as _proc
                        _proc.registrar(proc, nombre, 'pnx')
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
                    self.cola.put(("error", f"Error: {nombre} termin\u00f3 con c\u00f3digo {codigo}"))
                    return
            self.cola.put(("fin", "PrimeNodeX listo ✓"))
        except Exception as error:
            self.cola.put(("error", f"Error: {error}"))

    def ejecutar_salud(self, clave):
        # SALUD PNX
        permiso = "scripts.root" if clave == "smart_full" else "modules.run"
        if self.ejecutando or not _permiso(permiso):
            return
        if clave == "smart_full" and not self._smart_confirmar:
            self._smart_confirmar = True
            self.boton_smart.configure(text="Confirmar SMART (pkexec)")
            self.estado.configure(
                text="Pulsa otra vez: pedirá contraseña del sistema",
                text_color="orange")
            return
        self._smart_confirmar = False
        self.ejecutando = True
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
            from core import pnx_bridge as _bus
            from core import pnx_health as _salud
            from core import registro_eventos as _reg
        except Exception as error:
            self.cola.put(("salud_error", f"NO VALIDADO: {error}"))
            return
        if clave == "smart_full":
            estado = _salud.smart_estado()
            if estado == "NO INSTALADO":
                self.cola.put(("log", "[..] NO INSTALADO: smartctl ausente en PATH y /usr/sbin; verifica smartmontools."))
                self.cola.put(("log", "PASO 1: Instalar smartmontools desde el repositorio oficial de Debian."))
                self.cola.put(("log", "FIN: OK"))
                self.cola.put(("salud_fin", "SMART NO INSTALADO: plan listo, sin alerta"))
                return
            if estado == "SIN PERMISO":
                self.cola.put(("log", "[..] SIN PERMISO: pkexec no disponible para elevar SMART."))
                self.cola.put(("salud_fin", "SMART SIN PERMISO: sin alerta"))
                return
            cmd = _salud.smart_full_command_todos()
            if not cmd:
                self.cola.put(("salud_error", "SMART: NO VALIDADO (sin discos detectados)"))
                return
            _reg.script("smartctl", "inicio", ia="pnx")
            try:
                env = dict(os.environ, SCS_APP="1")
                proc = subprocess.Popen(cmd, stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                    text=True, bufsize=1, env=env, start_new_session=True)
                try:
                    from core import procesos_scs as _proc
                    _proc.registrar(proc, "smartctl", "pnx")
                except Exception:
                    pass
                for linea in proc.stdout:
                    self.cola.put(("log", linea.rstrip("\n")))
                codigo = proc.wait(timeout=180)
            except subprocess.TimeoutExpired:
                _reg.script("smartctl", "error", "timeout", ia="pnx")
                self.cola.put(("salud_error", "SMART: tiempo agotado"))
                return
            except Exception as error:
                _reg.script("smartctl", "error", type(error).__name__, ia="pnx")
                self.cola.put(("salud_error", f"ERROR SMART: {type(error).__name__}"))
                return
            if codigo == 2:
                _reg.script("smartctl", "atencion", ia="pnx")
                self.cola.put(("salud_atencion", "SMART: atencion, revisa mi plan"))
            elif codigo == 3:
                _reg.script("smartctl", "fin", ia="pnx")
                self.cola.put(("salud_fin", "SMART NO VALIDADO: plan listo, sin alerta"))
            elif codigo == 0:
                _reg.script("smartctl", "fin", ia="pnx")
                self.cola.put(("salud_fin", "SMART completo en orden"))
            else:
                _reg.script("smartctl", "error", f"codigo={codigo}", ia="pnx")
                self.cola.put(("salud_error", f"ERROR SMART codigo {codigo}"))
            return
        if clave == "plan":
            # PNX-PLAN-VISIBLE-V1 evidencia real en este proceso:
            # discos+arranque+higiene secuencial, plan al panel.
            eventos = [_bus.run_one(k, emitir_plan=False)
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
        # PNX-UNIFICADO-V1 terminal solo bajo demanda.
        self._detalle_visible = not getattr(self, "_detalle_visible", True)
        for w in (getattr(self, "terminal", None),
                  getattr(self, "canvas_pulso", None)):
            if w is None:
                continue
            if self._detalle_visible:
                w.grid()
            else:
                w.grid_remove()

    def _ocultar_detalle(self):
        # PNX-LAYOUT-PERSISTENCIA-V1 terminal arriba plegada a resumen,
        # nunca hueco vacio; Ver detalle la re-expande.
        self._detalle_visible=False
        term=getattr(self,"terminal",None)
        if term is not None:
            try:
                term.grid(); term.configure(height=90)
            except Exception: pass

    def _accion_plan_pnx(self, accion):
        # Boton dentro del paso: SMART completo con su doble
        # confirmacion y permiso FIXER de ejecutar_salud.
        if accion == "smart_full":
            self.ejecutar_salud("smart_full")

    def mostrar_plan_pnx(self):
        # Tarjeta/sidebar abren el plan ya armado, sin re-ejecutar.
        # Sin evidencia en sesion, corre Salud una sola vez.
        try:
            from core import pnx_bridge as _bus
            datos = _bus.plan_datos()
            if datos.get("resumen"):
                self._ocultar_detalle()
                if getattr(self, "panel_guiado", None) is not None:
                    self.panel_guiado.mostrar_plan(
                        datos["checklist"], _bus.ultimos(),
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
            from core.expediente import Expediente, plan_id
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
        # Reanudar plan en curso tras reiniciar SCS, mismo paso.
        usuario=self._usuario_sesion()
        if not usuario: return
        try:
            from core.expediente import historial_usuario, Expediente
            for h in historial_usuario(usuario,"pnx"):
                exp=Expediente(usuario,"pnx",h["plan"],"general")
                guardado=exp.cargar_plan()
                if guardado and guardado.get("datos"):
                    self._plan_actual=guardado["datos"]
                    if self.panel_guiado is not None:
                        datos=self._plan_actual
                        self.panel_guiado.mostrar_plan(datos.get("checklist",[]),[],
                            "Plan reanudado: seguimiento guardado",datos=datos,
                            indice=guardado.get("paso_actual",0))
                    return
        except Exception:
            pass

    def _mostrar_zona(self, chat=False):
        if self.panel_guiado is not None:
            self.panel_guiado.grid_remove() if chat else self.panel_guiado.grid()
        if getattr(self,"chat_amplio",None) is not None:
            self.chat_amplio.grid() if chat else self.chat_amplio.grid_remove()

    def abrir_chat_pnx(self, paso=None):
        # Chat amplio con contexto del paso y su expediente.
        self._paso_chat=paso
        numero=paso.get("paso","general") if isinstance(paso,dict) else "general"
        exp=self._expediente(numero)
        contexto=""
        if isinstance(paso,dict):
            contexto=("Paso %s: %s. %s"%(numero,paso.get("titulo",""),paso.get("texto","")))
        if self.chat_amplio is not None and exp is not None:
            self._mostrar_zona(chat=True)
            self.chat_amplio.abrir(exp,contexto,
                "PrimeNodeX · paso %s · seguimiento guardado"%numero)
        elif self.chat_amplio is not None:
            self.estado.configure(text="Sin sesion: chat sin expediente",text_color="orange")

    def _volver_plan(self):
        self._guardar_expediente(); self._mostrar_zona(chat=False)

    def _automatizar_pnx(self, accion, paso):
        # Solo registrada segura; root FIXER doble confirmacion existente.
        from core.acciones_pnx import puede_automatizar, texto_confirmacion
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

    def ejecutar_catalogo(self, clave):
        # IA-COLECTIVA-V2 un trabajo a la vez; hallazgo abre puente a PNX.
        if self.ejecutando:
            return
        try:
            from core.pnx_bridge import POR_CLAVE
            _perm=POR_CLAVE[clave][6]
        except Exception:
            return
        if not _permiso(_perm):
            self._escribir("\n> Requiere "+("GHOST" if _perm=="lab.execute" else "RUNNER")+".\n")
            return
        if _perm=="lab.execute":
            self._escribir("\n> Laboratorio GHOST: esta herramienta pide entrada y vive en KERNEL > UTIL_DECK modo experto. No se ejecuta sin dato autorizado.\n")
            return
        self.ejecutando=True
        for b in getattr(self,"botones_catalogo",[]):
            try: b.configure(state="disabled")
            except Exception: pass
        self.estado.configure(text="Analizando...",text_color="orange")
        threading.Thread(target=self._hilo_catalogo,args=(clave,),daemon=True).start()

    def _hilo_catalogo(self, clave):
        try:
            from core import pnx_bridge as _bus
            ev=_bus.run_one(clave,emit=lambda linea: self.cola.put(("log",linea)))
            self._ultimo_evento_colectivo=ev
            if ev["estado"] in ("atencion","error","no_validado"):
                self.cola.put(("plan_pnx","Atencion: Pedir Plan a PrimeNodeX"))
            elif ev["estado"]=="ok":
                self.cola.put(("fin","En orden: PrimeNodeX contigo"))
            else:
                self.cola.put(("fin","Revision terminada"))
        except Exception as error:
            self.cola.put(("error","NO VALIDADO: "+type(error).__name__))

    def pedir_plan_pnx(self, paso=None):
        # PNX-LAYOUT-PERSISTENCIA-V1 chat amplio, no cuadrito.
        if paso is None and getattr(self,"panel_guiado",None) is not None:
            paso=self.panel_guiado.checklist.actual()
        self.abrir_chat_pnx(paso)

    def _revisar_cola(self):
        try:
            while True:
                tipo, texto = self.cola.get_nowait()
                if tipo in ("fin", "error", "plan_pnx", "salud_fin",
                            "salud_atencion", "salud_error"):
                    self.ejecutando = False
                    for _b in getattr(self,"botones_catalogo",[]):
                        try: _b.configure(state="normal")
                        except Exception: pass
                    if tipo=="plan_pnx" and getattr(self,"boton_plan_pnx",None) is not None:
                        self.boton_plan_pnx.configure(state="normal")
                    self.boton.configure(
                        state="normal" if _permiso("modules.run")
                        else "disabled",
                        text="▶  Inicializar PrimeNodeX"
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
                            from core import pnx_bridge as _bus3
                            self._ocultar_detalle()
                            if getattr(self, "panel_guiado", None) is not None:
                                datos = _bus3.plan_datos()
                                self.panel_guiado.mostrar_plan(
                                    datos["checklist"], _bus3.ultimos(),
                                    texto, datos=datos)
                        except Exception:
                            pass
                    if tipo in ("error", "salud_error"):
                        self._avisar_error(
                            f"Eso falló, pero no es el fin del mundo. Te armo el plan.")
                self._escribir(f"{texto}\n")
        except queue.Empty:
            pass
        self.after(100, self._revisar_cola)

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

    def _avisar_error(self, texto):
        try:
            if getattr(self, "asistente", None) is None:
                # No venía del dashboard: crear uno propio en main_area.
                from ui.widgets.notificacion_ia import AsistenteTrinity
                self.asistente = AsistenteTrinity(self.master)
            if self.asistente is not None:
                self.asistente.avisar("script_error", texto)
        except Exception:
            pass

    def probar_error(self):
        """Prueba manual: simula que el script falló, para ver el aviso de PNX.
        No toca ningún script real. Llámalo desde la consola o con un botón de prueba."""
        self.cola.put(("error", "Error simulado: primenodex_init.py no encontrado"))

    def _escribir(self, texto):
        # Igual que XNX: la fuente de la terminal no trae emoji y
        # Tk puede dejar la línea en blanco; se quitan solo los
        # caracteres fuera del BMP y selectores de variación.
        texto = "".join(c for c in texto if ord(c) <= 0xFFFF and ord(c) != 0xFE0F)
        self.terminal.configure(state="normal")
        self.terminal.insert("end", texto)
        self.terminal.see("end")
        self.terminal.configure(state="disabled")

    def limpiar(self):
        self.terminal.configure(state="normal")
        self.terminal.delete("0.0", "end")
        self.terminal.configure(state="disabled")
        self.estado.configure(text="En espera", text_color="gray")
        self.lbl_chip_estado.configure(text="● EN ESPERA", text_color="gray")


# Alias por compatibilidad con el dashboard antiguo.
PNXFrame = PrimeNodeXFrame


def main():
    ctk.set_appearance_mode("dark")
    app = ctk.CTk()
    app.geometry("900x560")
    app.title("PrimeNodeX - prueba")
    PrimeNodeXFrame(app).pack(fill="both", expand=True)
    app.mainloop()


if __name__ == "__main__":
    main()
