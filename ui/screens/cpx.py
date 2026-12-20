"""
BIGSHADOW LABS | Shadow Core Security
CypherX Engine 0.1.0-beta "Genesis"
Author: CypherWolf

@Module: cpx.py
@Description: Pantalla de CypherX (CYP) con terminal embebida.
    Copia este archivo a ui/screens/cpx.py, reemplazando el
    esqueleto vacío. El dashboard lo importa como CypherXFrame
    (y también como CPXFrame, por compatibilidad).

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

try:
    from core.ejecutar_root import comando_pkexec as _comando_pkexec
    from core.ejecutar_root import mensaje_codigo_pkexec as _mensaje_pkexec
    from core.ejecutar_root import pkexec_disponible as _pkexec_disponible
except Exception:
    # Sin core/ejecutar_root.py, mismo comportamiento mínimo.
    import shutil as _shutil
    def _pkexec_disponible():
        return _shutil.which("pkexec") is not None
    def _comando_pkexec(ruta, *args):
        return ["pkexec", "bash", str(ruta), *args]
    def _mensaje_pkexec(codigo):
        if codigo == 126:
            return "Cancelaste la ventana de contraseña. No se ejecutó nada."
        if codigo == 127:
            return "No autorizado. pkexec no pudo autenticar, no se ejecutó nada."
        return None

import customtkinter as ctk

try:
    from PIL import Image
except Exception:
    Image = None

COLOR = "#ff0000"


def _permiso(clave):
    """ROLES-BD-V1: permiso por acción; sin sesión, nada."""
    try:
        from core import sesion as _sesion_roles
        return bool(_sesion_roles.tiene_permiso(clave))
    except Exception:
        return False


def _color_perfil(theme, default=COLOR):
    """Color principal de CypherX, desde el ThemeManager si existe."""
    try:
        if theme is not None and hasattr(theme, "get_ai_color"):
            c = theme.get_ai_color("cypherx", "primary")
            if c:
                return c
        if theme is not None and hasattr(theme, "get_ai_profile"):
            perfil = theme.get_ai_profile("cypherx") or {}
            if isinstance(perfil, dict) and perfil.get("primary"):
                return perfil["primary"]
    except Exception:
        pass
    return default


class CypherXFrame(ctk.CTkFrame):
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

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        # Encabezado centrado, como en Génesis: imagen, nombre,
        # rol, y chips de script / canal / estado.
        encabezado = ctk.CTkFrame(self, fg_color="transparent")
        encabezado.grid(row=0, column=0, sticky="ew", padx=16, pady=(10, 2))
        self._foto_main = None
        lbl_img = ctk.CTkLabel(encabezado, text="●", font=ctk.CTkFont(size=32, weight="bold"), text_color="#ff6b60")
        lbl_img.pack()
        if Image is not None:
            for base in [Path(__file__).resolve().parents[2], Path.cwd()]:
                ruta_img = base / "assets/images/trinityox/cpx/main_cpx.png"
                if ruta_img.is_file():
                    try:
                        img_main = Image.open(ruta_img).convert("RGBA")
                        self._foto_main = ctk.CTkImage(light_image=img_main, dark_image=img_main, size=(64, 64))
                        lbl_img.configure(image=self._foto_main, text="")
                        break
                    except Exception:
                        pass
        ctk.CTkLabel(
            encabezado, text="CypherX  [CYP]",
            font=ctk.CTkFont(size=22, weight="bold"), text_color="#ff6b60",
        ).pack()
        ctk.CTkLabel(
            encabezado, text="Defensa / seguridad  ·  Protegiendo la manada con garras digitales",
            font=ctk.CTkFont(size=13), text_color="gray",
        ).pack()
        fila_chips = ctk.CTkFrame(encabezado, fg_color="transparent")
        fila_chips.pack(pady=(6, 2))
        ctk.CTkLabel(
            fila_chips, text="SCRIPT: scs_cpx_guard.sh · lectura + root",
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
        barra_term.grid(row=1, column=0, sticky="ew", padx=16, pady=(4, 4))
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
        self.lbl_reloj.pack(side="right")
        self.after(200, self._actualizar_reloj)

        self.terminal = ctk.CTkTextbox(
            self, font=("JetBrains Mono", 13),
            fg_color="black", text_color="#ff6b60",
            border_width=1, border_color="#ff0000",
        )
        self.terminal.grid(row=3, column=0, sticky="nsew", padx=16)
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
        self.canvas_pulso.grid(row=4, column=0, sticky="ew", padx=16, pady=(6, 0))
        self.after(200, self._animar_pulso)

        fila = ctk.CTkFrame(self, fg_color="transparent")
        fila.grid(row=5, column=0, sticky="ew", padx=16, pady=(12, 16))

        self.boton = ctk.CTkButton(
            fila,
            text="▶  Inicializar CypherX" if _permiso("modules.run")
            else "Requiere RUNNER",
            fg_color=self.color, text_color="black",
            font=ctk.CTkFont(size=13, weight="bold"),
            state="normal" if _permiso("modules.run") else "disabled",
            command=self.ejecutar,
        )
        self.boton.pack(side="left")

        ctk.CTkButton(
            fila, text="Limpiar terminal", fg_color="transparent",
            border_width=1, border_color=self.color, command=self.limpiar,
        ).pack(side="left", padx=10)

        # Modos de lectura del único script de CypherX.
        # Inicializar corre estado, como "Activar Protocolo BSL".
        self.botones_modo = []
        for etiqueta, modo in [("Estado", "status"), ("Análisis", "analyze")]:
            b = ctk.CTkButton(
                fila, text=etiqueta, fg_color="transparent",
                border_width=1, border_color=self.color,
                state="normal" if _permiso("modules.run") else "disabled",
                command=lambda m=modo: self.ejecutar(modo=m),
            )
            b.pack(side="left", padx=4)
            self.botones_modo.append(b)

        self.botones_trinity = []
        for _etiqueta, _bundle in [("Auditoría CPX", "cpx_audit"), ("Malware", "cpx_malware")]:
            _b = ctk.CTkButton(
                fila, text=_etiqueta if _permiso("modules.run") else _etiqueta + " · Requiere RUNNER",
                fg_color="transparent", border_width=1, border_color=self.color,
                state="normal" if _permiso("modules.run") else "disabled",
                command=lambda b=_bundle: self.ejecutar_auditoria_trinity(b))
            _b.pack(side="left", padx=4); self.botones_trinity.append(_b)
        self.estado = ctk.CTkLabel(fila, text="En espera", text_color="gray")
        self.estado.pack(side="right")

        # Acciones con root: primero confirmación en esta misma
        # pantalla, luego pkexec pide la contraseña en su ventana.
        fila_acc = ctk.CTkFrame(self, fg_color="transparent")
        fila_acc.grid(row=6, column=0, sticky="ew", padx=16, pady=(0, 8))
        ctk.CTkLabel(
            fila_acc, text="Acciones (root):",
            font=ctk.CTkFont(family="JetBrains Mono", size=11),
            text_color="#ff6b60",
        ).pack(side="left", padx=(0, 6))
        self.botones_accion = []
        for modo, (etiqueta, _desc) in self.MODOS_ACCION.items():
            b = ctk.CTkButton(
                fila_acc, text=etiqueta, width=92, fg_color="transparent",
                border_width=1, border_color=self.color,
                state="normal" if _permiso("scripts.root") else "disabled",
                command=lambda m=modo: self.pedir_confirmacion(m),
            )
            b.pack(side="left", padx=3)
            self.botones_accion.append(b)

        # Panel de confirmación dentro de la misma ventana.
        self._modo_pendiente = None
        self.panel_confirm = ctk.CTkFrame(
            self, fg_color="#1a0505", border_width=1, border_color="#ff0000")
        self.panel_confirm.grid(row=7, column=0, sticky="ew", padx=16, pady=(0, 14))
        self.lbl_confirm = ctk.CTkLabel(
            self.panel_confirm, text="", justify="left", wraplength=760,
            text_color="#ffb3ab")
        self.lbl_confirm.pack(side="left", padx=12, pady=10)
        ctk.CTkButton(
            self.panel_confirm, text="Cancelar", fg_color="transparent",
            border_width=1, border_color="gray", command=self.cancelar_accion,
        ).pack(side="right", padx=8, pady=10)
        ctk.CTkButton(
            self.panel_confirm, text="Confirmar y pedir root",
            fg_color=self.color, text_color="black",
            font=ctk.CTkFont(weight="bold"), command=self.confirmar_accion,
        ).pack(side="right", padx=8, pady=10)
        self.panel_confirm.grid_remove()
        if not _permiso("scripts.root"):
            ctk.CTkLabel(
                self, text="Acciones root: Requiere FIXER",
                font=ctk.CTkFont(family="JetBrains Mono", size=11),
                text_color="gray").grid(
                row=8, column=0, sticky="w", padx=16, pady=(0, 10))


        # IA-COLECTIVA-V2 catalogo visible: botones claros, descripcion corta.
        self.botones_catalogo=[]; self._ultimo_evento_colectivo=None
        _fila_cat=ctk.CTkFrame(self,fg_color="transparent")
        _fila_cat.grid(row=9,column=0,sticky="ew",padx=16,pady=(0,10))
        ctk.CTkLabel(_fila_cat,text="Catalogo CPX · pulsa una revision:",
            font=ctk.CTkFont(size=11,weight="bold"),text_color=self.color).pack(anchor="w")
        try:
            from core.pnx_bridge import catalogo as _catalogo_colectivo
            _entradas=_catalogo_colectivo("cpx")
        except Exception:
            _entradas=[]
        _sub=None
        for _i,_e in enumerate(_entradas):
            if _i%4==0:
                _sub=ctk.CTkFrame(_fila_cat,fg_color="transparent"); _sub.pack(fill="x",pady=2)
            _perm=_e[6]; _ok=_permiso(_perm)
            _req="GHOST" if _perm=="lab.execute" else "RUNNER"
            _b=ctk.CTkButton(_sub,text=(_e[2]+"\n"+_e[3]) if _ok else (_e[2]+"\nRequiere "+_req),
                width=178,height=42,fg_color="transparent",border_width=1,
                border_color=self.color,font=ctk.CTkFont(size=10),
                state="normal" if _ok else "disabled",
                command=lambda k=_e[0]: self.ejecutar_catalogo(k))
            _b.pack(side="left",padx=3); self.botones_catalogo.append(_b)
        self.boton_plan_pnx=ctk.CTkButton(_fila_cat,
            text="Pedir Plan a PrimeNodeX",fg_color="#4dff88",text_color="black",
            font=ctk.CTkFont(size=12,weight="bold"),state="disabled",
            command=self.pedir_plan_pnx)
        self.boton_plan_pnx.pack(anchor="w",pady=(6,0))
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
        for b in getattr(self, "botones_modo", []) + getattr(self, "botones_accion", []):
            b.configure(state="disabled")
        self.estado.configure(text="Ejecutando...", text_color="orange")
        self.lbl_chip_estado.configure(text="● EJECUTANDO…", text_color="orange")
        self._escribir("\n> Inicializando CypherX...\n")
        threading.Thread(target=self._hilo, args=(modo,), daemon=True).start()

    def pedir_confirmacion(self, modo):
        """Muestra el panel de confirmación. No ejecuta nada todavía."""
        if (self.ejecutando or modo not in self.MODOS_ACCION
                or not _permiso("scripts.root")):
            return
        etiqueta, descripcion = self.MODOS_ACCION[modo]
        self._modo_pendiente = modo
        self.lbl_confirm.configure(
            text=f"CypherX va a ejecutar: {etiqueta}.\n{descripcion}\n"
                 "Al confirmar, pkexec abrirá la ventana de contraseña.")
        self.panel_confirm.grid()
        self._escribir(f"\n> Acción pendiente de confirmación: {etiqueta}\n")

    def cancelar_accion(self):
        self._modo_pendiente = None
        self.panel_confirm.grid_remove()
        self._escribir("> Acción cancelada. No se ejecutó nada.\n")
        self.estado.configure(text="En espera", text_color="gray")

    def confirmar_accion(self):
        modo = self._modo_pendiente
        self._modo_pendiente = None
        self.panel_confirm.grid_remove()
        if modo is None or self.ejecutando or not _permiso("scripts.root"):
            return
        if not _pkexec_disponible():
            self._escribir("> [!!] pkexec no está instalado. Instala policykit-1.\n")
            self.estado.configure(text="Falta pkexec", text_color="red")
            return
        self.ejecutando = True
        self.boton.configure(state="disabled", text="Ejecutando...")
        for b in getattr(self, "botones_modo", []) + getattr(self, "botones_accion", []):
            b.configure(state="disabled")
        self.estado.configure(text="Esperando contraseña...", text_color="orange")
        self.lbl_chip_estado.configure(text="● EJECUTANDO…", text_color="orange")
        self._escribir("> Confirmado. Esperando ventana de contraseña de pkexec...\n")
        threading.Thread(target=self._hilo, args=(modo, True), daemon=True).start()

    def _hilo(self, modo="status", con_root=False):
        """Corre los scripts reales de Fase 1, en orden, en la terminal.
        Si un script no existe en la ruta de la tabla, no finge éxito:
        marca ERROR y sale la tarjeta de PrimeNodeX."""
        try:
            if _scripts_fase1 is None:
                self.cola.put(("error", "Fase 1 no configurada: falta core/scripts_fase1.py"))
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
                    self.cola.put(("log", f"  Buscado en: {script.get('ruta')}"))
                    self.cola.put(("log", "  Corrige la ruta en core/scripts_fase1.py"))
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
                        from core import procesos_scs as _proc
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
        if self.ejecutando or not _permiso("modules.run"):
            return
        self.ejecutando = True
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
            from core import trinity_scripts as _trinity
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

    def pedir_plan_pnx(self):
        # Puente siempre tras hallazgo XNX/CPX; PNX checklist visible.
        try:
            from core import pnx_bridge as _bus
            lineas=_bus.plan_pnx()
        except Exception:
            lineas=["PrimeNodeX contigo. Repite la revision para armar el plan."]
        self._escribir("\n" + "\n".join(lineas) + "\n")
        self.estado.configure(text="Plan PNX listo",text_color="green")

    def _revisar_cola(self):
        try:
            while True:
                tipo, texto = self.cola.get_nowait()
                if tipo in ("fin", "error", "plan_pnx"):
                    self.ejecutando = False
                    for _b in getattr(self,"botones_catalogo",[]):
                        try: _b.configure(state="normal")
                        except Exception: pass
                    if tipo=="plan_pnx" and getattr(self,"boton_plan_pnx",None) is not None:
                        self.boton_plan_pnx.configure(state="normal")
                    self.boton.configure(
                        state="normal" if _permiso("modules.run")
                        else "disabled",
                        text="▶  Inicializar CypherX"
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

    def probar_riesgo(self):
        """Prueba manual de CPX Fase 1a: aviso de seguridad, sin acción.
        No toca firewall ni TOR, solo muestra la tarjeta roja de CypherX."""
        try:
            if getattr(self, "asistente", None) is None:
                self.asistente = self._buscar_asistente()
            if getattr(self, "asistente", None) is None:
                from ui.widgets.notificacion_ia import AsistenteTrinity
                self.asistente = AsistenteTrinity(self.master)
            self.asistente.avisar(
                "seguridad",
                "RIESGO DETECTADO. Prueba CPX, solo aviso, sin acción.")
        except Exception:
            pass

    def probar_error(self):
        """Prueba manual: simula que el script falló, para ver el aviso de PNX.
        No toca ningún script real. Llámalo desde la consola o con un botón de prueba."""
        self.cola.put(("error", "Error simulado: cypher_init.py no encontrado"))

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
CPXFrame = CypherXFrame


def main():
    ctk.set_appearance_mode("dark")
    app = ctk.CTk()
    app.geometry("900x560")
    app.title("CypherX - prueba")
    CypherXFrame(app).pack(fill="both", expand=True)
    app.mainloop()


if __name__ == "__main__":
    main()
