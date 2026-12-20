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

        ctk.CTkButton(
            fila, text="Limpiar terminal", fg_color="transparent",
            border_width=1, border_color=self.color, command=self.limpiar,
        ).pack(side="left", padx=10)

        self.botones_modo = []  # TRINITY-SCRIPTS-V1: Inicializar incluye discos/actualizaciones/servicios

        self.estado = ctk.CTkLabel(fila, text="En espera", text_color="gray")
        self.estado.pack(side="right")

        # SALUD-MANADA-PNX-V1: chequeos PNX sin root + SMART FIXER.
        fila_salud = ctk.CTkFrame(self, fg_color="transparent")
        fila_salud.grid(row=6, column=0, sticky="ew", padx=16, pady=(0, 14))
        self.botones_salud = []
        self._smart_confirmar = False
        for etiqueta, clave in [("Salud de la manada", "plan"),
                                ("Arranque", "boot"),
                                ("Higiene", "higiene")]:  # TRINITY-SCRIPTS-V1 sin Discos duplicado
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


        # IA-COLECTIVA-V2 catalogo visible: botones claros, descripcion corta.
        self.botones_catalogo=[]; self._ultimo_evento_colectivo=None
        _fila_cat=ctk.CTkFrame(self,fg_color="transparent")
        _fila_cat.grid(row=7,column=0,sticky="ew",padx=16,pady=(0,10))
        ctk.CTkLabel(_fila_cat,text="Catalogo PNX · pulsa una revision:",
            font=ctk.CTkFont(size=11,weight="bold"),text_color=self.color).pack(anchor="w")
        try:
            from core.pnx_bridge import catalogo as _catalogo_colectivo
            _entradas=_catalogo_colectivo("pnx")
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
        nombre = "smartctl" if clave == "smart_full" else clave
        try:
            from core import pnx_health as _salud
            from core import registro_eventos as _reg
        except Exception as error:
            self.cola.put(("salud_error", f"NO VALIDADO: {error}"))
            return
        comandos = []
        if clave == "smart_full":
            import shutil as _shutil
            if not _salud.resolver_herramienta("smartctl"):  # IA-COLECTIVA-V2 /usr/sbin
                self.cola.put(("log", "[..] SMART completo: NO VALIDADO (smartctl no encontrado en PATH ni /usr/sbin; verifica smartmontools)."))
                self.cola.put(("log", "--- PLAN PRIMENODEX ---"))
                self.cola.put(("log", "PASO 1: Instalar smartmontools desde el repositorio oficial de Debian."))
                self.cola.put(("log", "PASO 2: Repetir SMART completo como FIXER para leer atributos."))
                self.cola.put(("log", "FIN: OK"))
                self.cola.put(("salud_fin", "SMART NO VALIDADO: plan listo, sin alerta"))
                return
            if not _salud.resolver_herramienta("pkexec"):
                self.cola.put(("log", "[..] SMART completo: NO VALIDADO (pkexec no disponible)."))
                self.cola.put(("salud_fin", "SMART NO VALIDADO: falta pkexec"))
                return
            for dev in _salud.smart_devices():
                cmd = _salud.smart_full_command(dev)
                if cmd:
                    comandos.append((f"smartctl {dev}", cmd))
            if not comandos:
                self.cola.put(("salud_error",
                               "SMART: NO VALIDADO (sin discos detectados)"))
                return
        else:
            cmd = _salud.command_for(clave)
            if not cmd or not Path(cmd[1]).is_file():
                self.cola.put(("salud_error",
                               f"NO VALIDADO: chequeo {clave} no encontrado"))
                return
            nombre = Path(cmd[1]).name
            comandos = [(nombre, cmd)]
        _reg.script(nombre, "inicio", ia="pnx")
        atencion = False
        try:
            for etiqueta, comando in comandos:
                self.cola.put(("log", f"> Ejecutando {etiqueta} ..."))
                env = dict(os.environ, SCS_APP="1")
                proc = subprocess.Popen(
                    comando, stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                    text=True, bufsize=1, env=env, start_new_session=True)
                try:
                    from core import procesos_scs as _proc
                    _proc.registrar(proc, etiqueta, "pnx")
                except Exception:
                    pass
                for linea in proc.stdout:
                    self.cola.put(("log", linea.rstrip("\n")))
                codigo = proc.wait(timeout=120)
                if codigo == 2:
                    atencion = True
                elif codigo != 0:
                    _reg.script(nombre, "error", f"codigo={codigo}", ia="pnx")
                    self.cola.put(("salud_error",
                                   f"{etiqueta} terminó con código {codigo}"))
                    return
        except subprocess.TimeoutExpired:
            _reg.script(nombre, "error", "timeout", ia="pnx")
            self.cola.put(("salud_error", "Salud de la manada: tiempo agotado"))
            return
        except Exception as error:
            _reg.script(nombre, "error", type(error).__name__, ia="pnx")
            self.cola.put(("salud_error", f"NO VALIDADO: {error}"))
            return
        _reg.script(nombre, "atencion" if atencion else "fin", ia="pnx")
        self.cola.put(("salud_atencion" if atencion else "salud_fin",
                       "PrimeNodeX dejó un plan de atención" if atencion
                       else "Salud de la manada en orden ✓"))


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
