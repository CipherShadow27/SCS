# CORRECCIONES-PERSONALIDAD-IA-V5 pantalla con personalidad
# PNX-CHAT-DECK-V1 titulo chat PrimeNodeX-Deck
"""
BIGSHADOW LABS | Shadow Core Security
PrimeNodeX Engine 0.1.0-beta "Genesis"
Author: CypherWolf

@Module: pnx.py
@Description: Pantalla de PrimeNodeX (PNX) con terminal embebida.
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

# OPT-P0-V1 coordinador unico: un trabajo a la vez.
try:
    from core.sistema.coordinador_trabajos import (
        tomar as _coord_tomar, liberar as _coord_liberar,
        ocupado_por_otro as _coord_ocupado)
except Exception:
    def _coord_tomar(dueno, nombre="trabajo"):
        return True
    def _coord_liberar(dueno):
        return False
    def _coord_ocupado(dueno):
        return False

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



# PNX-4-SECCIONES-AJUSTE-V2 recursos reales desde /proc, sin aleatorio.
_PNX_RES_PREV = {}

def _pnx_hijos():
    """PIDs descendientes de este proceso (el script en turno)."""
    hijos = {}
    try:
        for d in Path('/proc').iterdir():
            if not d.name.isdigit():
                continue
            try:
                for linea in (d / 'status').read_text(errors='ignore').splitlines():
                    if linea.startswith('PPid:'):
                        hijos.setdefault(int(linea.split()[1]), []).append(int(d.name))
                        break
            except Exception:
                continue
    except Exception:
        return []
    salida, pila = [], list(hijos.get(os.getpid(), []))
    while pila:
        pid = pila.pop()
        salida.append(pid)
        pila.extend(hijos.get(pid, []))
    return salida

def _pnx_recursos():
    """(cpu_hijos_%, ram_hijos_mib, cpu_sistema_%, ram_sistema_%) reales.

    CPU hijos: delta utime+stime de /proc/<pid>/stat entre muestras
    (100% = un nucleo). RAM hijos: suma VmRSS. Sistema: /proc/stat y
    /proc/meminfo. Sin hijos, cpu/ram hijos = 0 y manda el sistema.
    """
    ahora = time.monotonic()
    ticks = 0
    rss_kb = 0
    for pid in _pnx_hijos():
        try:
            stat = Path('/proc/%d/stat' % pid).read_text(errors='ignore')
            campos = stat.rsplit(')', 1)[1].split()
            ticks += int(campos[11]) + int(campos[12])
        except Exception:
            pass
        try:
            for linea in Path('/proc/%d/status' % pid).read_text(errors='ignore').splitlines():
                if linea.startswith('VmRSS:'):
                    rss_kb += int(linea.split()[1]); break
        except Exception:
            pass
    cpu_total = cpu_idle = 0
    try:
        campos = Path('/proc/stat').read_text().splitlines()[0].split()[1:]
        vals = [int(x) for x in campos]
        cpu_total, cpu_idle = sum(vals), vals[3] + (vals[4] if len(vals) > 4 else 0)
    except Exception:
        pass
    ram_pct = 0.0
    try:
        info = {}
        for linea in Path('/proc/meminfo').read_text().splitlines():
            k, _, v = linea.partition(':')
            info[k] = int(v.split()[0]) if v.split() else 0
        if info.get('MemTotal'):
            ram_pct = 100.0 * (1 - info.get('MemAvailable', 0) / info['MemTotal'])
    except Exception:
        pass
    prev = _PNX_RES_PREV
    cpu_hijos = cpu_sistema = 0.0
    if prev:
        dt = max(ahora - prev['t'], 0.01)
        hz = os.sysconf('SC_CLK_TCK') if hasattr(os, 'sysconf') else 100
        cpu_hijos = max(0.0, (ticks - prev['ticks']) / hz / dt * 100.0)
        dtot = cpu_total - prev['total']
        if dtot > 0:
            cpu_sistema = max(0.0, 100.0 * (1 - (cpu_idle - prev['idle']) / dtot))
    _PNX_RES_PREV.update(t=ahora, ticks=ticks, total=cpu_total, idle=cpu_idle)
    return (min(cpu_hijos, 100.0), rss_kb / 1024.0,
            min(cpu_sistema, 100.0), ram_pct)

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

        # PNX-4-SECCIONES-VISUAL-V1 rejilla fija, ninguna zona desaparece.
                # PNX-AJUSTE-FINAL-VISUAL-V3 plan mas ancho (terminal 44, plan 56)
        for _c, _w in enumerate((29, 15, 21, 35)):
            self.grid_columnconfigure(_c, weight=_w, uniform='pnx4')
        self.grid_rowconfigure(2, weight=46, uniform='pnx4r')  # PNX-AJUSTE-FINAL-VISUAL-V3 plan mas alto
        self.grid_rowconfigure(4, weight=38, uniform='pnx4r')

        # Encabezado centrado, como en Génesis: imagen, nombre,
        # rol, y chips de script / canal / estado.
        encabezado = ctk.CTkFrame(self, fg_color="transparent")
        encabezado.grid(row=0, column=0, columnspan=4, sticky="ew", padx=16, pady=(6, 0))
        self._foto_main = None
        lbl_img = ctk.CTkLabel(encabezado, text="●", font=ctk.CTkFont(size=32, weight="bold"), text_color="#4dff88")
        lbl_img.pack()
        if Image is not None:
            for base in [Path(__file__).resolve().parents[2], Path.cwd()]:
                ruta_img = base / "assets/images/trinityox/pnx/main_pnx.png"
                if ruta_img.is_file():
                    try:
                        img_main = Image.open(ruta_img).convert("RGBA")
                        img_main.thumbnail((128, 128))  # OPT-P2-V1
                        self._foto_main = ctk.CTkImage(light_image=img_main, dark_image=img_main, size=(64, 64))
                        lbl_img.configure(image=self._foto_main, text="")
                        break
                    except Exception:
                        pass
        ctk.CTkLabel(
            encabezado, text="PrimeNodeX  [PNX]",
            font=ctk.CTkFont(size=22, weight="bold"), text_color="#4dff88",
        ).pack()
        ctk.CTkLabel(
            encabezado, text="Lógica / arquitectura  ·  Protegiendo la manada con garras digitales",
            font=ctk.CTkFont(size=13), text_color="gray",
        ).pack()
        fila_chips = ctk.CTkFrame(encabezado, fg_color="transparent")
        fila_chips.pack(pady=(6, 2))
        ctk.CTkLabel(
            fila_chips, text="MODO: Lectura",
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
        barra_term.grid(row=1, column=0, columnspan=2, sticky="ew", padx=(16, 6), pady=(2, 4))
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
        self.lbl_reloj.place(relx=0.5, rely=0.5, anchor="center")  # PNX-4-SECCIONES-AJUSTE-V2 reloj centrado
        self.after(200, self._actualizar_reloj)

        self.terminal = ctk.CTkTextbox(
            self, font=("JetBrains Mono", 13),
            fg_color="black", text_color="#4dff88",
            border_width=1, border_color="#00cc00",
        )
        self.terminal.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=(16, 6))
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
        self.canvas_pulso.grid(row=3, column=0, columnspan=2, sticky="ew", padx=(16, 6), pady=(4, 0))
        self.after(200, self._animar_pulso)

        # PNX-4-SECCIONES-VISUAL-V1 zona 4 acciones, max 5 sin duplicados.
        self.zona_acciones = ctk.CTkFrame(self, fg_color="transparent")
        self.zona_acciones.grid(row=4, column=3, sticky="nsew", padx=(6, 16), pady=(8, 10))
        ctk.CTkLabel(self.zona_acciones, text="⬢ PANEL // CONTROL ⬢",
            font=ctk.CTkFont(size=13, weight="bold"), text_color="#4dff88").pack(anchor="w", pady=(0, 6))
        # PANEL-PNX-LIMPIO-V1 solo Acciones + Root, como XNX.
        self._tabs_acciones = ctk.CTkTabview(self.zona_acciones, fg_color="transparent")
        self._tabs_acciones.pack(fill="both", expand=True)
        self._tab_acciones = self._tabs_acciones.add("Acciones")
        self._tab_root = self._tabs_acciones.add("Root")
        self._tab_root_scroll = ctk.CTkScrollableFrame(self._tab_root, fg_color="transparent")
        self._tab_root_scroll.pack(fill="both", expand=True)
        fila = ctk.CTkFrame(self._tab_acciones, fg_color="transparent")
        fila.pack(fill="x")

        self.boton = ctk.CTkButton(
            fila,
            text="▶  Inicializar BIO-CHASSIS" if _permiso("modules.run")
            else "Requiere RUNNER",
            fg_color=self.color, text_color="black",
            font=ctk.CTkFont(size=13, weight="bold"),
            state="normal" if _permiso("modules.run") else "disabled",
            command=self.ejecutar,
        )
        self.boton.configure(width=240)
        # PANEL-PNX-LIMPIO-V1 Inicializar BIO-CHASSIS vive en
        # Génesis («Analizar la tostadora» / flotante de guardia),
        # no en esta pantalla. Objeto sin empaquetar: ejecutar()
        # sigue disponible desde Génesis sin romper referencias.

        self._detalle_visible = False  # PNX-PLAN-VISIBLE-V1
        ctk.CTkButton(
            fila, text="Limpiar terminal", fg_color="transparent",
            border_width=1, border_color=self.color,
            command=self.limpiar, width=240,
        ).pack(anchor="w", pady=3)

        self.botones_modo = []  # TRINITY-SCRIPTS-V1: Inicializar incluye discos/actualizaciones/servicios

        self.estado = ctk.CTkLabel(fila, text="En espera", text_color="gray")
        self.estado.pack_forget()  # PNX-4-SECCIONES-AJUSTE-V2 sin texto bajo Limpiar; estado en chip/plan

        # SALUD-MANADA-PNX-V1: chequeos PNX sin root + SMART FIXER.
        fila_salud = ctk.CTkFrame(self._tab_acciones, fg_color="transparent")
        fila_salud.pack(fill="x")
        self.botones_salud = []
        self._smart_confirmar = False
        for etiqueta, clave in [("Salud de la manada", "plan")]:  # PNX-UNIFICADO-V1 3 acciones
            b = ctk.CTkButton(
                fila_salud, text=etiqueta, fg_color="transparent",
                border_width=1, border_color=self.color,
                state="normal" if _permiso("modules.run") else "disabled",
                command=lambda c=clave: self.ejecutar_salud(c))
            b.configure(width=240)
            b.pack(anchor="w", pady=3)
            self.botones_salud.append(b)
        # PANEL-PNX-LIMPIO-V1 SMART es la acción root real de
        # PNX: vive en Root, solo FIXER con pkexec.
        self.boton_smart = ctk.CTkButton(
            self._tab_root_scroll,
            text="SMART completo" if _permiso("scripts.root")
            else "SMART · Requiere FIXER",
            fg_color="transparent", border_width=1,
            border_color=self.color,
            state="normal" if _permiso("scripts.root") else "disabled",
            command=lambda: self.ejecutar_salud("smart_full"))
        self.boton_smart.configure(width=240)
        self.boton_smart.pack(fill="x", pady=3)
        ctk.CTkButton(fila_salud, text="Historial", fg_color="transparent",
            border_width=1, border_color=self.color,
            width=240, command=lambda: self.abrir_chat_pnx()).pack(anchor="w", pady=3)
        self.botones_salud.append(self.boton_smart)


        # PNX-UNIFICADO-V1 panel guiado sustituye catalogo duplicado.
        self.botones_catalogo=[]; self._ultimo_evento_colectivo=None
        self.boton_plan_pnx=None
        try:
            from ui.widgets.ia.pnx_guided_audit import PNXGuidedAuditFrame
            self.panel_guiado=PNXGuidedAuditFrame(
                self, on_explicar=self.pedir_plan_pnx,
                on_detalle=self._ver_detalle,
                on_accion=self._accion_plan_pnx,
                on_automatizar=self._automatizar_pnx,
                puede_ejecutar=_permiso("modules.run"))
            self.panel_guiado.grid(row=2, column=2, columnspan=2, rowspan=2, sticky="nsew", padx=(6, 16))  # PNX-4-SECCIONES-AJUSTE-V2 plan parejo con terminal
            # PNX-LAYOUT-PERSISTENCIA-V1 zona C alterna plan/Deck.
            self.chat_amplio=None; self._plan_actual=None; self._paso_chat=None
            try:
                from ui.widgets.chat.pnx_chat_amplio import PNXChatAmplio
                self.chat_amplio=PNXChatAmplio(self,on_volver=self._volver_plan)
                self.chat_amplio.grid(row=4, column=0, columnspan=3, sticky="nsew", padx=(16, 6), pady=(8, 10))
                pass  # PNX-4-SECCIONES-VISUAL-V1 chat siempre visible
            except Exception:
                self.chat_amplio=None
            self._restaurar_expediente()
            # DIAG-PANEL-CHAT-V1 Deck con expediente e
            # historial al entrar, como XNX/CPX: sin esto
            # PNX arrancaba limpio y no guardaba mensajes.
            self.abrir_chat_pnx()
        except Exception:
            self.panel_guiado=None
        self.after(100, self._revisar_cola)
        # DIAG-PANEL-CHAT-V1 panel antes de mostrar la
        # pantalla: after(700) quedaba detras del pintado
        # del historial (after 300) y se veia a medias
        # varios segundos. Directo = sin destello.
        try:
            self._panel_control_personalidad()
        except Exception:
            self.after(700, self._panel_control_personalidad)

    # OPT-P0-V1 visibilidad: oculta duerme, visible despierta.
    def activar_opt(self):
        if getattr(self, "_opt_activa", True):
            self._opt_activa = True
            return
        self._opt_activa = True
        self._opt_gen = getattr(self, "_opt_gen", 0) + 1
        self._actualizar_reloj()
        self._animar_pulso()
        _sync = getattr(self, "_sincronizar_clones", None)
        if _sync is not None:
            _sync()

    def desactivar_opt(self):
        self._opt_activa = False
        self._opt_gen = getattr(self, "_opt_gen", 0) + 1

    def _actualizar_reloj(self, _gen=None):
        if _gen is not None and _gen != getattr(self, "_opt_gen", 0):
            return
        if not getattr(self, "_opt_activa", True):
            return
        if not self.winfo_exists():
            return
        try:
            self.lbl_reloj.configure(text=datetime.now().strftime("%H:%M:%S"))
        except Exception:
            pass
        self.after(1000, lambda g=getattr(self, '_opt_gen', 0): self._actualizar_reloj(g))

    def _animar_pulso(self, _gen=None):
        if _gen is not None and _gen != getattr(self, "_opt_gen", 0):
            return
        if not getattr(self, "_opt_activa", True):
            return
        # PNX-4-SECCIONES-AJUSTE-V2 pulso = recursos reales, sin aleatorio.
        # Verde: CPU del script en turno (o del sistema en reposo).
        # Ambar: RAM del script en MiB escalada / RAM del sistema %.
        if not self.winfo_exists():
            return
        try:
            cpu_h, ram_h, cpu_s, ram_s = _pnx_recursos()
            ejecutando = bool(getattr(self, 'ejecutando', False)) or ram_h > 0
            cpu = cpu_h if ejecutando else cpu_s
            ram = min(ram_h / 4.0, 100.0) if ejecutando else ram_s
            if not hasattr(self, '_pulso_cpu'):
                self._pulso_cpu = [0.0] * 90
                self._pulso_ram = [0.0] * 90
            self._pulso_cpu.append(cpu); self._pulso_cpu.pop(0)
            self._pulso_ram.append(ram); self._pulso_ram.pop(0)
            w = max(self.canvas_pulso.winfo_width(), 200)
            h = max(self.canvas_pulso.winfo_height(), 24)
            self.canvas_pulso.delete('all')
            for serie, color in ((self._pulso_ram, '#ffb020'),
                                 (self._pulso_cpu, self._pulso_color)):
                coords = []
                for i, valor in enumerate(serie):
                    coords.extend([i * w / (len(serie) - 1),
                                   h - 2 - (h - 18) * min(valor, 100.0) / 100.0])
                self.canvas_pulso.create_line(coords, fill=color, width=1)
            texto = ('CPU script %.0f%% · RAM %.0f MiB' % (cpu_h, ram_h)
                     if ejecutando else
                     'CPU %.0f%% · RAM %.0f%%' % (cpu_s, ram_s))
            _tid = self.canvas_pulso.create_text(
                w - 6, 1, anchor='ne', text=texto, fill='#c8e6c9',
                font=('JetBrains Mono', 9, 'bold'))  # PNX-AJUSTE-FINAL-VISUAL-V3
            _bb = self.canvas_pulso.bbox(_tid)
            if _bb:
                _fondo = self.canvas_pulso.create_rectangle(
                    _bb[0] - 4, _bb[1] - 1, _bb[2] + 4, _bb[3] + 1,
                    fill='#0a0f0a', outline='#335533')
                self.canvas_pulso.tag_lower(_fondo, _tid)
        except Exception:
            pass
        self.after(500, lambda g=getattr(self, '_opt_gen', 0): self._animar_pulso(g))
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
                from core.ia import pnx_bridge as _bus_prep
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
            from core.ia import pnx_bridge as _bus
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
            from core.ia import pnx_bridge as _bus
            from core.ia import pnx_health as _salud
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
            from core.ia import pnx_bridge as _bus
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
            from core.ia.plan_pnx_pendiente import leer_ultimo_plan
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
        from core.ia.acciones_pnx import puede_automatizar, texto_confirmacion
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
        if self.ejecutando or _coord_ocupado(self):
            return
        try:
            from core.ia.pnx_bridge import POR_CLAVE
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
            from core.ia import pnx_bridge as _bus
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

    def pedir_plan_pnx(self, paso=None):
        # PNX-LAYOUT-PERSISTENCIA-V1 Deck, no cuadrito.
        if paso is None and getattr(self,"panel_guiado",None) is not None:
            paso=self.panel_guiado.checklist.actual()
        self.abrir_chat_pnx(paso)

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
                            from core.ia import pnx_bridge as _bus3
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
        orden = ['Salud de la manada', 'SMART completo']  # PANEL-PNX-LIMPIO-V1
        inicializar = 'Inicializar BIO-CHASSIS'
        alias = {'Inicializar PrimeNodeX': 'Inicializar BIO-CHASSIS'}
        color = '#4dff88'
        oscuro = '#123d1e'
        nombre = 'PrimeNodeX'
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


# Alias por compatibilidad con el dashboard antiguo.
PNXFrame = PrimeNodeXFrame


def main():
    ctk.set_appearance_mode("dark")
    app = ctk.CTk()
    app.geometry("900x560")
    app.title("PrimeNodeX · SCS")
    PrimeNodeXFrame(app).pack(fill="both", expand=True)
    app.mainloop()


if __name__ == "__main__":
    main()
