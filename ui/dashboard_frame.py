# CHAT-ADAPTATIVO-V1 Genesis: chat desde tarjeta de guardia
# DOCK-GUARDIA-V1 marco segun IA en guardia, destinos literales
# DOCK-GUARDIA-V2 sin anclas SISTEMA/RED, solo cabecera de guardia
# TARJETAS-GENESIS-V2 sin notas de dock, roles del README
# PNX-AJUSTE-FINAL-VISUAL-V3 dock sin Salud/plan PNX
"""
BIGSHADOW LABS | Shadow Core Security
CypherX Engine 0.1.0-beta "Genesis"
Author: CypherWolf

@Module: dashboard_frame.py
@Description: Dashboard principal, una sola pantalla.
    Reemplaza ui/dashboard_frame.py en el repo SCS.

    Cambios respecto al archivo original:
    - Sin ventanas emergentes: Configuración ya no abre un
      CTkToplevel, se muestra como un panel dentro del área
      principal, como en la web.
    - TRINITY ya no reutiliza el frame de CPX: tiene su propio
      panel de resumen con los 3 módulos.
    - Los frames de cada IA se reutilizan (no se destruyen y
      recrean cada vez), como en la web.
    - La barra lateral usa el ancho de themes.json cuando
      existe, si no 180.
    - Imports opcionales con try/except, para que un módulo
      que falte no tumbe toda la app.

    CORREGIDO (v2, 2026-12-04): core/app.py llama al dashboard
    con on_logout=... y on_exit=... . La v1 no los aceptaba y
    se los pasaba a CTkFrame, que los rechazaba con ValueError
    y dejaba la ventana en blanco sin botones. Ahora se aceptan
    como parámetros propios y Salir/EXIT los usan.

    HUD (2026-12-04, Cerberus cerrado): las esquinas y LEDs de
    Cerberus se heredan aquí para mantener la coherencia:
    esquinas dibujadas con líneas (simétricas), marco fino de
    1px en el color del turno, y LEDs SYS / SEC / NET / PWR
    recorriendo las esquinas. En reposo ciclan lento (600ms);
    al cambiar de módulo, o cuando un script corre y llama a
    set_hud_activo(True, color), ciclan rápido (200ms) en el
    color del módulo, como señal visual de que está cargando.
    Cerberus queda así en segundo plano.
"""

import json
import random
import math
import os
import random
import re
import threading
import tkinter as tk
import urllib.request
from datetime import datetime
from pathlib import Path
from core.sistema.resource_manager import Data

import customtkinter as ctk
try:
    from core.ia.sonido_ia import sonar as _sonar_evento
except Exception:
    _sonar_evento = None


def _sonido_evento(clave):
    """Sonido de evento, sutil y opcional. Nunca bloquea ni falla."""
    if _sonar_evento is not None:
        try:
            _sonar_evento(clave)
        except Exception:
            pass


def _permiso(clave):
    """ROLES-BD-V1: permiso por acción; sin sesión, nada."""
    try:
        from core import sesion as _sesion_roles
        return bool(_sesion_roles.tiene_permiso(clave))
    except Exception:
        return False

try:
    from core.red.red_en_vivo import RedEnVivo, estado_tor_vpn, formato
    try:
        from core.red.red_en_vivo import interfaz_fisica
    except Exception:
        def interfaz_fisica():
            return "wlan0"
    try:
        from core.red.red_en_vivo import registrar, HIST_RX, HIST_TX
    except Exception:
        HIST_RX=[0.0]*114; HIST_TX=[0.0]*114
        def registrar(vrx,vtx):
            HIST_RX.append(vrx); HIST_RX.pop(0); HIST_TX.append(vtx); HIST_TX.pop(0)
except Exception as e:
    pass  # OPT-P2-V1 sin print a consola
    RedEnVivo = None

try:
    from PIL import Image
except Exception:
    Image = None

VERDE = "#00ff00"
MORADO = "#c86bff"
ROJO = "#ff3b30"
GRIS = "#aaaaaa"
FONDO = "#0a0a0a"


def _turno_actual():
    """(nombre, ia, color) según la hora, igual que en Cerberus."""
    # TURNO-PRUEBA-V1 solo guardia visual; sin variable, hora real.
    import os as _os
    _prueba = _os.environ.get("SCS_TURNO_PRUEBA", "").strip().lower()
    hora = {"matutino": 9, "vespertino": 15,
            "nocturno": 21}.get(_prueba, datetime.now().hour)
    if 6 <= hora < 12:
        return ("TURNO MATUTINO", "PrimeNodeX", VERDE)
    if 12 <= hora < 19:
        return ("TURNO VESPERTINO", "XentinelX", MORADO)
    return ("TURNO NOCTURNO", "CypherX", ROJO)


# DOCK-GUARDIA-V1 nombres por turno de Adamska. La guardia
# re-etiqueta el marco, nunca el destino: los botones del
# dock quedan GENESIS/PNX/XNX/CPX/KERNEL y SALIR literales.
_GUARDIA = {
    "PrimeNodeX": {
        "encabezado": "TURNO MATUTINO \u00b7 PRIMENODEX AL MANDO",
        "dock": "\u25a0 ROOT // ZONAS",
        "sistema": "PULSO // HARDWARE",
        "red": "T\u00daNEL // {iface}",
        "tarjetas": {
            "pnx": ("\u25cf AL MANDO // MODO MENTOR",
                    "PROTEGIENDO \u00b7 SIN FILTROS"),
            "xnx": ("DESCANSANDO // TURNO VESPERTINO",
                    ""),
            "cpx": ("EN CUARTEL // GUARDIA NOCTURNA",
                    ""),
        },
    },
    "XentinelX": {
        "encabezado": "TURNO VESPERTINO \u00b7 XENTINELX VIGILANDO",
        "dock": "\u25a0 RED // SECTORES",
        "sistema": "LATIDO // INTRUSOS",
        "red": "SE\u00d1AL // SUSURROS",
        "tarjetas": {
            "pnx": ("FUERA DE L\u00cdNEA // NOS VEMOS MA\u00d1ANA",
                    ""),
            "xnx": ("\u25cf OBSERV\u00c1NDOTE // LECTURA PROFUNDA",
                    "BUSCANDO INFILTRADOS \u00b7 \u00bfOCULTAS ALGO?"),
            "cpx": ("EN ACECHO // DEMASIADO SERIO A\u00daN",
                    ""),
        },
    },
    "CypherX": {
        "encabezado": "TURNO NOCTURNO \u00b7 CYPHERX EN GUARDIA",
        "dock": "\u25a0 CMD // VECTORES",
        "sistema": "SYS // CARGA_CR\u00cdTICA",
        "red": "UPLINK // {iface}",
        "tarjetas": {
            "pnx": ("OFFLINE // STANDBY",
                    ""),
            "xnx": ("OFFLINE // STANDBY",
                    ""),
            "cpx": ("\u25cf EN GUARDIA // PER\u00cdMETRO SELLADO",
                    "EJECUCI\u00d3N AUT\u00d3NOMA \u00b7 CERO TOLERANCIA"),
        },
    },
}


def _datos_guardia(ia):
    return _GUARDIA.get(ia, _GUARDIA["PrimeNodeX"])


_ESTADO_CPU = {"total": None, "idle": None}


def _leer_sistema():
    """(cpu_pct, ram_usada_gb, ram_total_gb) reales, desde /proc, sin psutil.

    CPU por delta de /proc/stat entre lecturas, no por loadavg:
    el loadavg marcaba 100% con la carga de arranque, aunque el
    CPU real estuviera al 10%.
    """
    cpu_pct = 0.0
    try:
        with open("/proc/stat", encoding="utf-8") as f:
            partes = f.readline().split()[1:]
        valores = [int(v) for v in partes]
        total = sum(valores)
        idle = valores[3] + valores[4]  # idle + iowait
        if _ESTADO_CPU["total"] is not None:
            d_total = total - _ESTADO_CPU["total"]
            d_idle = idle - _ESTADO_CPU["idle"]
            if d_total > 0:
                cpu_pct = max(0.0, min(100.0, (1.0 - d_idle / d_total) * 100.0))
        _ESTADO_CPU["total"] = total
        _ESTADO_CPU["idle"] = idle
    except Exception:
        pass
    ram_usada = ram_total = 0.0
    try:
        mem = {}
        with open("/proc/meminfo", encoding="utf-8") as f:
            for linea in f:
                partes = linea.split()
                if len(partes) >= 2:
                    mem[partes[0].rstrip(":")] = int(partes[1])  # kB
        ram_total = mem.get("MemTotal", 0) / 1024 / 1024
        ram_usada = (mem.get("MemTotal", 0) - mem.get("MemAvailable", 0)) / 1024 / 1024
    except Exception:
        pass
    return cpu_pct, ram_usada, ram_total

try:
    from ui.screens.pnx import PrimeNodeXFrame
except Exception:
    PrimeNodeXFrame = None
try:
    from ui.screens.xnx import XentinelXFrame
except Exception:
    XentinelXFrame = None
try:
    from ui.screens.cpx import CypherXFrame
except Exception:
    CypherXFrame = None
try:
    from ui.screens.extras import ExtrasFrame
except Exception:
    ExtrasFrame = None

try:
    from core.sistema.scs_guardia import ThemeManager
except Exception:
    ThemeManager = None

# Glitch: solo el título TrinityOX en Génesis, cada 7 s, 180 ms.
try:
    from ui.widgets.efectos.scs_fx_phantom import GlitchLabel
except Exception:
    GlitchLabel = None

# Asistente Trinity, Fase 1: notificaciones no invasivas.
# Si el módulo no está, la app sigue sin asistente, no se cae.
try:
    from ui.widgets.ia.notificacion_ia import AsistenteTrinity
except Exception:
    AsistenteTrinity = None

try:
    from ui.widgets.chat.chat_overlay import ChatOverlay
except Exception:
    ChatOverlay = None

# CPX Fase 1a: solo aviso, nunca actúa.
try:
    from brain.seguridad import revisar_seguridad_basica
except Exception:
    revisar_seguridad_basica = None

# Sensor .onion -> tarjeta CPX (solo aviso): XentinelX detecta, CypherX firma la tarjeta.
try:
    from core.red.sensor_onion_tarjeta import VigilanteOnion
except Exception:
    VigilanteOnion = None

# Tip random
try:
    from core.ia.phrases_manager import PhraseManager
except Exception:
    PhraseManager = None

try:
    from core.sistema.tip_manager import get_random_tip
except Exception:
    def get_random_tip():
        return "El acceso root es un privilegio de emergencia, no una rutina de trabajo."

try:
    from config.settings import init_directories
    init_directories()
except Exception:
    pass


class _TrinityFrame(ctk.CTkFrame):
    """Lobby / GÉNESIS: la pantalla principal, la más cargada.

    - Título "TrinityOX" centrado, con el eslogan
      "Protegiendo la manada con garras digitales" debajo.
    - Las 3 IA en tarjetas, en una fila centrada. Las que no
      están de guardia muestran su lobo puro (main_*.png);
      la de guardia muestra su
      forma humana (bnr_*.png), más grande, con borde en el
      color del turno y "★ EN GUARDIA".
      Nota: wolf_*.png queda solo para Cerberus. Aquí solo
      se usan los main_*.png, que ya están en assets.
    - Franja del turno en vivo bajo el eslogan.
    - Barra de monitoreo bajo la IA en turno, animada.
    - Diálogos centrados abajo, rotando cada 3s (las IA
      "hablan" en movimiento, como en el mini-terminal del
      login), con el nombre en el color de cada IA.
    """

    def __init__(self, master, theme=None, ir_a=None,
                 abrir_chat=None, **kwargs):
        self.ir_a = kwargs.pop("ir_a", None)
        self.abrir_chat = abrir_chat  # CHAT-ADAPTATIVO-V1
        kwargs.pop("theme", None)
        super().__init__(master, fg_color="#0a0a0a", **kwargs)
        self.ir_a = ir_a
        self._fotos = {}
        self._tarjetas_guardia = {}  # DOCK-GUARDIA-V1
        _nombre_turno, ia_turno, self.color_turno = _turno_actual()
        self._ia_turno = ia_turno
        self._clave_turno = {"PrimeNodeX": "pnx", "XentinelX": "xnx", "CypherX": "cpx"}[ia_turno]

        # Título centrado + eslogan. Glitch solo aquí, no en todo Génesis.
        if GlitchLabel is not None:
            self.titulo_glitch = GlitchLabel(
                self, texto="TrinityOX", color=self.color_turno,
                fuente=ctk.CTkFont(size=30, weight="bold"),
                intervalo_ms=7000, duracion_ms=180,
            )
            self.titulo_glitch.pack(pady=(14, 0))
        else:
            ctk.CTkLabel(
                self, text="TrinityOX",
                font=ctk.CTkFont(size=30, weight="bold"),
                text_color=self.color_turno,
            ).pack(pady=(14, 0))
        ctk.CTkLabel(
            self, text="Protegiendo la manada con garras digitales",
            font=ctk.CTkFont(family="JetBrains Mono", size=12),
            text_color=GRIS,
        ).pack(pady=(2, 0))
        ctk.CTkLabel(
            self, text="Una sola mente con tres formas de ver el mundo.",
            font=ctk.CTkFont(size=13), text_color="gray",
        ).pack(pady=(2, 2))
        # Franja del turno, en vivo, con la hora.
        self.lbl_turno = ctk.CTkLabel(
            self, text="",
            font=ctk.CTkFont(family="JetBrains Mono", size=10),
            text_color=self.color_turno,
        )
        self.lbl_turno.pack(pady=(0, 8))
        self.after(200, self._actualizar_turno)

        # Tarjetas de las 3 IA, en fila centrada.
        fila = ctk.CTkFrame(self, fg_color="transparent")
        fila.pack()
        self._barra_monitoreo = None
        self._valor_monitoreo = 0.8
        for nombre, color, clave, rol, desc in [
            ("PrimeNodeX", VERDE, "pnx", "Lógica, líder y arquitecto", "Contacto directo · siempre deja un plan"),
            ("XentinelX", MORADO, "xnx", "Visión y centinela", "Vigilancia · ingeniería social"),
            ("CypherX", ROJO, "cpx", "Defensa y guardián", "Respuesta inmediata ante riesgo alto"),
        ]:
            es_turno = clave == self._clave_turno
            tarjeta = ctk.CTkFrame(
                fila, fg_color="#111111", width=240, height=300,
                border_width=2 if es_turno else 1,
                border_color=color if es_turno else "#222222",
                corner_radius=10,
            )
            tarjeta.pack(side="left", padx=10, pady=4)
            tarjeta.pack_propagate(False)
            # Imagen: forma humana si está de guardia, lobo si no.
            if es_turno:
                ruta = f"assets/images/trinityox/{clave}/bnr_{clave}.png"
                # 140px: sin botón Abrir en esta tarjeta, cabe
                # bien y la de guardia se ve más grande.
                foto = self._foto(ruta, 128)  # DOCK-GUARDIA-V1
            else:
                ruta = f"assets/images/trinityox/{clave}/main_{clave}.png"
                foto = self._foto(ruta, 100)
            etiqueta, subtexto = _datos_guardia(ia_turno)["tarjetas"][clave]
            img = ctk.CTkLabel(tarjeta, text="●", font=ctk.CTkFont(size=40, weight="bold"), text_color=color)
            img.pack(pady=(8, 2))
            if foto is not None:
                img.configure(image=foto, text="")
            ctk.CTkLabel(
                tarjeta, text=nombre, font=ctk.CTkFont(size=15, weight="bold"),
                text_color=color,
            ).pack()
            # TARJETAS-GENESIS-V2 rol del README en dos lineas.
            ctk.CTkLabel(
                tarjeta, text=f"{rol}\n{desc}",
                font=ctk.CTkFont(size=10), text_color="gray",
            ).pack()
            lbl_estado = ctk.CTkLabel(
                tarjeta, text=etiqueta,
                font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
                text_color=color if es_turno else GRIS,
            )
            lbl_estado.pack(pady=(2, 0))
            lbl_sub = ctk.CTkLabel(
                tarjeta, text=subtexto,
                font=ctk.CTkFont(family="JetBrains Mono", size=8),
                text_color=color if es_turno else GRIS,
            )
            lbl_sub.pack(pady=(0, 1))
            self._tarjetas_guardia[clave] = (tarjeta, img, lbl_estado, lbl_sub, color)
            if es_turno:
                # Barra de monitoreo bajo la IA en turno.
                ctk.CTkLabel(
                    tarjeta, text="MONITOREO  ·  CPU EN VIVO",
                    font=ctk.CTkFont(family="JetBrains Mono", size=9), text_color=GRIS,
                ).pack(pady=(2, 1))
                self._barra_monitoreo = ctk.CTkProgressBar(
                    tarjeta, width=190, height=8, mode="determinate",
                    fg_color="#1a1a1a", progress_color=color,
                )
                self._barra_monitoreo.pack()
                self._barra_monitoreo.set(0.8)
            if es_turno:
                # Sin botón Abrir en la de guardia, para que no
                # se vea amontonada: se entra por su botón del
                # dock lateral, que ya queda habilitado.
                # TARJETAS-GENESIS-V2 sin nota de desarrollo:
                # la tarjeta en guardia no explica el dock.
                pass
                # CHAT-ADAPTATIVO-V4 sin boton en la tarjeta:
                # quedaba encimado y quitaba estetica. El chat
                # se abre desde Preguntar en la notificacion
                # de la IA en guardia, directo a este panel.
            elif ir_a is not None:
                # Botón de Génesis: entra al módulo Y ejecuta su
                # análisis completo. El dock solo entra, para
                # elegir scripts individuales.
                etiqueta_boton = {
                    "pnx": "Analizar la tostadora",
                    "xnx": "Veamos qué secretos ocultas",
                    "cpx": "Activar Protocolo BSL",
                }[clave]
                _puede = _permiso("modules.run")
                ctk.CTkButton(
                    tarjeta,
                    text=etiqueta_boton if _puede
                    else "Requiere RUNNER",
                    width=200, fg_color=color, text_color="black",
                    font=ctk.CTkFont(size=12, weight="bold"),
                    state="normal" if _puede else "disabled",
                    command=lambda k=clave: ir_a(k, ejecutar=True),
                ).pack(pady=(6, 4))
        if self._barra_monitoreo is not None:
            self.after(600, self._animar_monitoreo)

        # Cuadro de diálogo, como en tu referencia CYPHERX_CORE:
        # PERSONALITY_CORE.log con root@shadowcore:~$ y, abajo,
        # SYSTEM_PULSE // LIVE_FEED con la onda en vivo.
        # Hablan las 3 IA, rotando, pero la de guardia habla
        # el doble de veces (es la que manda en este turno).
        otras = [ia for ia in ["PrimeNodeX", "XentinelX", "CypherX"] if ia != ia_turno]
        self._dialogo_orden = [ia_turno, otras[0], ia_turno, otras[1]]
        self._dialogo_indice = 0
        self._pulso_t = 0.0
        self._pulso_puntos = [14] * 114
        caja = ctk.CTkFrame(self, fg_color="#050505", border_width=1, border_color=self.color_turno, corner_radius=8, width=680)
        caja.pack(pady=(12, 4))
        fila_log = ctk.CTkFrame(caja, fg_color="transparent")
        fila_log.pack(fill="x", padx=12, pady=(8, 0))
        ctk.CTkLabel(fila_log, text="●", font=ctk.CTkFont(size=10), text_color=VERDE).pack(side="left")
        ctk.CTkLabel(fila_log, text="●", font=ctk.CTkFont(size=10), text_color=MORADO).pack(side="left", padx=4)
        ctk.CTkLabel(fila_log, text="●", font=ctk.CTkFont(size=10), text_color=ROJO).pack(side="left")
        self.lbl_log_titulo = ctk.CTkLabel(
            fila_log, text="SYSTEM_PULSE  //  LIVE_FEED",
            font=ctk.CTkFont(family="JetBrains Mono", size=10), text_color=GRIS,
        )
        self.lbl_log_titulo.pack(side="left", padx=(8, 0))
        self.canvas_pulso = tk.Canvas(caja, width=640, height=72, bg="#050505", highlightthickness=0)
        self.canvas_pulso.pack(padx=12, pady=(2, 10))
        self.after(200, self._animar_pulso)

    def _foto(self, ruta_relativa, size):
        # Solo PNG, como pediste: los main_*.png ya están en
        # assets. Nada de SVG aquí.
        if Image is None:
            return None
        llave = (ruta_relativa, size)
        if llave in self._fotos:
            return self._fotos[llave]
        bases = [Path(__file__).resolve().parents[2], Path.cwd()]
        for base in bases:
            ruta = base / ruta_relativa
            if ruta.is_file():
                try:
                    img = Image.open(ruta).convert("RGBA")
                    img.thumbnail((size * 2, size * 2))  # OPT-P2-V1
                    foto = ctk.CTkImage(light_image=img, dark_image=img, size=(size, size))
                    self._fotos[llave] = foto
                    return foto
                except Exception:
                    return None
        return None

    def actualizar_guardia(self, ia_turno):
        """DOCK-GUARDIA-V1 estados de tarjeta segun guardia."""
        self._ia_turno = ia_turno
        self._clave_turno = {"PrimeNodeX": "pnx", "XentinelX": "xnx", "CypherX": "cpx"}[ia_turno]
        datos = _datos_guardia(ia_turno)
        for clave, (tarjeta, img, lbl_estado, lbl_sub, color) in getattr(self, "_tarjetas_guardia", {}).items():
            es_turno = clave == self._clave_turno
            etiqueta, subtexto = datos["tarjetas"][clave]
            try:
                tarjeta.configure(border_width=2 if es_turno else 1,
                                  border_color=color if es_turno else "#222222")
                lbl_estado.configure(text=etiqueta, text_color=color if es_turno else GRIS)
                lbl_sub.configure(text=subtexto, text_color=color if es_turno else GRIS)
                ruta = (f"assets/images/trinityox/{clave}/bnr_{clave}.png" if es_turno
                        else f"assets/images/trinityox/{clave}/main_{clave}.png")
                foto = self._foto(ruta, 128 if es_turno else 100)
                if foto is not None:
                    img.configure(image=foto, text="")
            except Exception:
                pass

    # OPT-P0-V1 visibilidad: oculta duerme, visible despierta.
    def activar_opt(self):
        if getattr(self, "_opt_activa", True):
            self._opt_activa = True
            return
        self._opt_activa = True
        self._opt_gen = getattr(self, "_opt_gen", 0) + 1
        self._actualizar_turno()
        if getattr(self, "_barra_monitoreo", None) is not None:
            self._animar_monitoreo()
        self._animar_pulso()

    def desactivar_opt(self):
        self._opt_activa = False
        self._opt_gen = getattr(self, "_opt_gen", 0) + 1

    def _actualizar_turno(self, _gen=None):
        if _gen is not None and _gen != getattr(self, "_opt_gen", 0):
            return
        if not getattr(self, "_opt_activa", True):
            return
        if not self.winfo_exists():
            return
        try:
            _nombre_turno, ia_turno, _c = _turno_actual()
            if ia_turno != getattr(self, "_ia_turno", None):
                self.actualizar_guardia(ia_turno)
            self.color_turno = _c
            self.lbl_turno.configure(
                text=f"{_datos_guardia(ia_turno)['encabezado']}  ·  {datetime.now().strftime('%H:%M:%S')}",
                text_color=_c)
        except Exception:
            pass
        self.after(1000, lambda g=getattr(self, '_opt_gen', 0): self._actualizar_turno(g))

    def _animar_monitoreo(self, _gen=None):
        if _gen is not None and _gen != getattr(self, "_opt_gen", 0):
            return
        if not getattr(self, "_opt_activa", True):
            return
        if not self.winfo_exists() or self._barra_monitoreo is None:
            return
        try:
            _cpu, _ram_u, _ram_t = _leer_sistema()  # OPT-P2-V1 dato real
            self._valor_monitoreo = max(0.0, min(1.0, _cpu / 100.0))
            self._barra_monitoreo.set(self._valor_monitoreo)
        except Exception:
            pass
        self.after(600, lambda g=getattr(self, '_opt_gen', 0): self._animar_monitoreo(g))


    def _animar_pulso(self, _gen=None):
        if _gen is not None and _gen != getattr(self, "_opt_gen", 0):
            return
        if not getattr(self, "_opt_activa", True):
            return
        try:
            if hasattr(self,"canvas_pulso") and self.canvas_pulso.winfo_exists():
                rx=HIST_RX; tx=HIST_TX
                # Escala logaritmica: un pico de descarga no aplana
                # los siguientes 2 min y el reposo no se amplifica.
                maximo=max(math.log1p(max(rx)),math.log1p(max(tx)),math.log1p(50.0))
                self.canvas_pulso.delete("all")
                for hist,color in ((rx,"#22ff66"),(tx,"#b366ff")):
                    coords=[]
                    for i,v in enumerate(hist):
                        coords += [i*5.6, 68-min(math.log1p(v)/maximo,1.0)*64]
                    self.canvas_pulso.create_line(coords,fill=color,width=1)
        except Exception: pass
        self.after(500, lambda g=getattr(self, '_opt_gen', 0): self._animar_pulso(g))

class _SettingsFrame(ctk.CTkFrame):
    def __init__(self, master, theme=None, volver=None, **kwargs):
        kwargs.pop("theme", None)
        super().__init__(master, fg_color="#0a0a0a", **kwargs)
        self.volver = volver
        ctk.CTkLabel(
            self, text="Configuración",
            font=ctk.CTkFont(size=22, weight="bold"), anchor="w",
        ).pack(anchor="w", padx=16, pady=(16, 4))
        ctk.CTkLabel(
            self, text="Tema de la aplicación",
            text_color="gray", anchor="w",
        ).pack(anchor="w", padx=16, pady=(8, 4))

        self.tema_var = ctk.StringVar(value="Oscuro")
        ctk.CTkOptionMenu(
            self, variable=self.tema_var, values=["Oscuro", "Claro"],
            command=self._on_theme_change,
        ).pack(anchor="w", padx=16, pady=4)

        if volver is not None:
            ctk.CTkButton(
                self, text="← Volver al módulo", fg_color="transparent",
                border_width=1, command=volver,
            ).pack(anchor="w", padx=16, pady=16)

    def _on_theme_change(self, valor):
        ctk.set_appearance_mode("light" if valor == "Claro" else "dark")


class DashboardFrame(ctk.CTkFrame):
    """Dashboard principal. Misma firma que el original."""

    def __init__(self, master, show_frame_callback=None, on_logout=None, on_exit=None, **kwargs):
        super().__init__(master, fg_color="#0a0a0a", **kwargs)
        self.show_frame_callback = show_frame_callback
        self.on_logout = on_logout
        self.on_exit = on_exit
        try:
            self.theme = ThemeManager() if ThemeManager else None
        except Exception:
            self.theme = None
        self.current_frame = None
        self.ai_frames = {}
        self._ultimo_ai = "trinity"

        ancho_sidebar = 180
        try:
            if self.theme is not None:
                ancho_sidebar = int(self.theme.get_layout("sidebar_width") or 180)
        except Exception:
            pass
        if ancho_sidebar < 120:
            ancho_sidebar = 180

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Barra lateral
        self.sidebar = ctk.CTkFrame(self, width=ancho_sidebar, fg_color="#050505", corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="ns")
        self.sidebar.grid_propagate(False)

        # Logo BSL mono, en vez del texto "BSL".
        self._foto_logo = None
        lbl_logo = ctk.CTkLabel(self.sidebar, text="BSL", font=ctk.CTkFont(size=18, weight="bold"), text_color=VERDE)
        lbl_logo.pack(pady=(10, 4))
        if Image is not None:
            for base in [Path(__file__).resolve().parents[2], Path.cwd()]:
                ruta_logo = base / "assets/images/logo_bsl/mono.png"
                if ruta_logo.is_file():
                    try:
                        img_logo = Image.open(ruta_logo).convert("RGBA")
                        img_logo.thumbnail((128, 128))  # OPT-P2-V1
                        self._foto_logo = ctk.CTkImage(light_image=img_logo, dark_image=img_logo, size=(64, 64))
                        lbl_logo.configure(image=self._foto_logo, text="")
                        break
                    except Exception:
                        pass
        _n_turno, ia_turno, color_turno = _turno_actual()
        self._ia_guardia_actual = ia_turno  # DOCK-GUARDIA-V1
        self.lbl_guardia_sidebar = ctk.CTkLabel(
            self.sidebar, text=f"● {ia_turno.upper()} EN GUARDIA",
            font=ctk.CTkFont(family="JetBrains Mono", size=10), text_color=color_turno,
        )
        self.lbl_guardia_sidebar.pack(pady=(0, 4))
        # QUITAR-BOTON-PNX-DOCK-V1 sin boton de presencia.

        # Salir como paro de emergencia rectangular, empaquetado
        # ANTES que el dock y el panel de sistema: así reserva
        # su hueco abajo del todo y no se lo come el resto del
        # sidebar. Mismo ancho que el dock y el panel de
        # Sistema (144px, padx 18), pero más delgado (30px de
        # alto) para que no choque con el LED NET, y con 42px
        # libres abajo. El hexágono se descartó: quedaba muy
        # ancho y descuadraba con el resto del sidebar.
        ctk.CTkButton(
            self.sidebar, text="⏻  SALIR", width=144, height=30,
            fg_color="#b91c1c", hover_color="#dc2626",
            border_width=2, border_color=ROJO, text_color="white",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._salir,
        ).pack(side="bottom", padx=18, pady=(12, 42))  # 42 abajo: hueco para el LED NET

        # Dock lateral: un rectángulo modular, del mismo ancho
        # que el panel de Sistema, con los botones como una
        # terminal de fábrica: cada botón es un pulsador
        # rectangular, con borde en su color y un ■ indicador
        # a la izquierda. GÉNESIS es el botón de inicio.
        # PNX/XNX/CPX empiezan deshabilitados en Génesis: se
        # entra a una IA por su tarjeta Abrir (o por la de
        # guardia, en el dock), y ahí se habilitan, para
        # cambiar entre módulos sin volver al lobby. Al volver
        # a Génesis se vuelven a bloquear, salvo la de guardia.
        dock = ctk.CTkFrame(
            self.sidebar, fg_color="#111111", corner_radius=8,
            border_width=1, border_color=color_turno,
        )
        dock.pack(fill="x", padx=18, pady=(0, 10))
        self.lbl_dock_titulo = ctk.CTkLabel(
            dock, text=_datos_guardia(ia_turno)["dock"],
            font=ctk.CTkFont(family="JetBrains Mono", size=9), text_color=GRIS,
        )
        self.lbl_dock_titulo.pack(anchor="w", padx=8, pady=(8, 4))
        self._botones_sidebar = {}
        self._dock_botones = {}  # DOCK-BOTONES-FLECHA
        for texto, clave, color_btn in [
            ("GÉNESIS", "trinity", color_turno),
            ("PNX", "pnx", VERDE),
            ("XNX", "xnx", MORADO),
            ("CPX", "cpx", ROJO),
            ("KERNEL", "extras", GRIS),
        ]:
            # DOCK-BOTONES-FLECHA-V3 flecha fuera del boton +
            # boton con marco completo y puro texto centrado.
            # GENESIS en el color de la guardia; el resto,
            # color de destino. Ancho total 128, como antes.
            color_dock = color_turno if clave == "trinity" else color_btn
            fila_btn = ctk.CTkFrame(
                dock, width=128, height=30, corner_radius=0,
                fg_color="transparent",
            )
            fila_btn.pack(padx=8, pady=2)
            fila_btn.pack_propagate(False)
            flecha_btn = ctk.CTkLabel(
                fila_btn, text="➤", width=14, height=30,
                fg_color="transparent", text_color=color_dock,
                font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
                anchor="center",
            )
            flecha_btn.place(x=0, y=0)
            flecha_btn.configure(cursor="hand2")
            btn = ctk.CTkButton(
                fila_btn, text=texto, width=110, height=30,
                fg_color="#181818", hover_color="#242424",
                border_width=1, border_color=color_dock,
                corner_radius=6,
                text_color=color_dock,
                font=ctk.CTkFont(family="JetBrains Mono", size=11, weight="bold"),
                anchor="center",
                command=lambda k=clave: self.show_ai_frame(k),
            )
            btn.place(x=18, y=0)

            def _clic_flecha(_e=None, k=clave, b=btn):
                if str(b.cget("state")) != "disabled":
                    self.show_ai_frame(k)

            def _hover_flecha(entrar, b=btn):
                if str(b.cget("state")) != "disabled":
                    b.configure(fg_color="#242424" if entrar else "#181818")

            flecha_btn.bind("<Button-1>", _clic_flecha)
            for _hijo in flecha_btn.winfo_children():
                _hijo.bind("<Button-1>", _clic_flecha)
                _hijo.configure(cursor="hand2")
            for _w in (flecha_btn, *flecha_btn.winfo_children()):
                _w.bind("<Enter>", lambda _e=None, h=_hover_flecha: h(True), add="+")
                _w.bind("<Leave>", lambda _e=None, h=_hover_flecha: h(False), add="+")
            self._botones_sidebar[clave] = btn
            # (boton, boton, flecha): _vigilar_guardia actualiza
            # borde y texto de GENESIS sobre el mismo boton.
            self._dock_botones[clave] = (btn, btn, flecha_btn)
        # Centrada, y parpadeando muy lento (cada 1.2s, entre
        # gris y gris oscuro), para que no canse la vista.
        self.lbl_pantalla = ctk.CTkLabel(
            dock, text="PANTALLA: GÉNESIS",
            font=ctk.CTkFont(family="JetBrains Mono", size=9), text_color=GRIS,
            anchor="center", justify="center",
        )
        self.lbl_pantalla.pack(fill="x", padx=8, pady=(4, 8))
        self._pantalla_encendida = True
        self.after(1200, self._parpadear_pantalla)

        # Sistema en vivo, abajo de Configuración: CPU y RAM
        # reales, leídas de /proc cada 2s, con barritas.
        # Contorno en el color del turno + LED parpadeante,
        # para que se vea que está en vivo y no sea solo un
        # cuadro gris.
        panel_sys = ctk.CTkFrame(
            self.sidebar, fg_color="#111111", corner_radius=8,
            border_width=1, border_color=color_turno,
        )
        # Mismo ancho que el dock (padx 18): antes quedaba
        # pegado a la línea del HUD de la izquierda y se
        # cortaba el cuadro.
        panel_sys.pack(fill="x", padx=18, pady=(0, 4))
        fila_sys = ctk.CTkFrame(panel_sys, fg_color="transparent")
        fila_sys.pack(fill="x", padx=6, pady=(6, 2))
        self.lbl_sys_led = ctk.CTkLabel(
            fila_sys, text="●", font=ctk.CTkFont(size=10, weight="bold"),
            text_color=color_turno,
        )
        self.lbl_sys_led.pack(side="left")
        self.lbl_sys_titulo = ctk.CTkLabel(
            fila_sys, text=_datos_guardia(ia_turno)["sistema"],
            font=ctk.CTkFont(family="JetBrains Mono", size=9), text_color=GRIS,
        )
        self.lbl_sys_titulo.pack(side="left", padx=(4, 0))
        self._sys_led_encendido = True
        self.lbl_cpu = ctk.CTkLabel(
            panel_sys, text="CPU:  --%", font=ctk.CTkFont(family="JetBrains Mono", size=10),
            text_color=color_turno,
        )
        self.lbl_cpu.pack(anchor="w", padx=6)
        self.barra_cpu = ctk.CTkProgressBar(panel_sys, width=120, height=6, fg_color="#1a1a1a", progress_color=color_turno)
        self.barra_cpu.pack(padx=6, pady=(2, 4))
        self.barra_cpu.set(0)
        self.lbl_ram = ctk.CTkLabel(
            panel_sys, text="RAM:  -- / -- GB", font=ctk.CTkFont(family="JetBrains Mono", size=10),
            text_color=color_turno,
        )
        self.lbl_ram.pack(anchor="w", padx=6)
        self.barra_ram = ctk.CTkProgressBar(panel_sys, width=120, height=6, fg_color="#1a1a1a", progress_color=color_turno)
        self.barra_ram.pack(padx=6, pady=(2, 8))
        self.barra_ram.set(0)
        # RED // EN VIVO bajo SISTEMA: entrada/salida + semaforo Tor/VPN
        self._red = RedEnVivo() if RedEnVivo else None
        self._red_rx_hist=[0.0]*114; self._red_tx_hist=[0.0]*114
        panel_red=ctk.CTkFrame(self.sidebar,fg_color="#111111",corner_radius=8,border_width=1,border_color=color_turno)
        panel_red.pack(fill="x",padx=18,pady=(0,4))
        fila_red=ctk.CTkFrame(panel_red,fg_color="transparent"); fila_red.pack(fill="x",padx=6,pady=(6,2))
        self.lbl_red_led=ctk.CTkLabel(fila_red,text="●",font=ctk.CTkFont(size=12,weight="bold"),text_color="#22ff66"); self.lbl_red_led.pack(side="left")
        self.lbl_red_titulo=ctk.CTkLabel(fila_red,text=_datos_guardia(ia_turno)["red"].format(iface=interfaz_fisica()),font=ctk.CTkFont(family="JetBrains Mono",size=9),text_color=GRIS); self.lbl_red_titulo.pack(side="left",padx=(4,0))
        self.lbl_red_estado=ctk.CTkLabel(panel_red,text="SUPERFICIE",font=ctk.CTkFont(family="JetBrains Mono",size=10,weight="bold"),text_color="#22ff66"); self.lbl_red_estado.pack(anchor="w",padx=6)
        self.lbl_red_rx=ctk.CTkLabel(panel_red,text="Rx ↓ -- KiBps",font=ctk.CTkFont(family="JetBrains Mono",size=10),text_color="#22ff66"); self.lbl_red_rx.pack(anchor="w",padx=6)
        self.lbl_red_tx=ctk.CTkLabel(panel_red,text="Tx ↑ -- KiBps",font=ctk.CTkFont(family="JetBrains Mono",size=10),text_color="#b366ff"); self.lbl_red_tx.pack(anchor="w",padx=6,pady=(0,6))
        self.after(1000,self._actualizar_red)
        self.after(30000, self._vigilar_guardia)  # DOCK-GUARDIA-V1
        self.after(500, self._actualizar_sistema)

        # Área principal + pie
        self.main_area = ctk.CTkFrame(self, fg_color="transparent")
        self.main_area.grid(row=0, column=1, sticky="nsew")
        self.main_area.grid_columnconfigure(0, weight=1)
        self.main_area.grid_rowconfigure(0, weight=1)

        # PIE-GENESIS-V1 barra fija: LED + guardia + frase/tip
        # con fundido, marco en color de guardia, sin marquesina
        # y sin repetir sector/turno (ya viven en dock/encabezado).
        _nombre_pie, _ia_pie, _color_pie = _turno_actual()
        self._pie_guardia = _ia_pie
        self._pie_color = _color_pie
        self._pie_tipo = "frase"
        self._pie_pausa = False
        self._pie_after = None
        self._pie_fundido_after = None
        self._pie_hover_after = None
        self._pie_ultimo = ""
        self.footer = ctk.CTkFrame(
            self.main_area, height=34, fg_color="#050505",
            corner_radius=8, border_width=1, border_color=_color_pie,
        )
        # PIE-GENESIS-V2 marco centrado: margenes simetricos
        # para no abarcar el LED PWR de la esquina del HUD.
        self.footer.grid(row=1, column=0, sticky="ew", padx=110, pady=(4, 8))
        self.footer.grid_propagate(False)
        self.footer_inner = ctk.CTkFrame(self.footer, fg_color="transparent")
        self.footer_inner.pack(fill="both", expand=True, padx=10, pady=2)
        self.footer_dot = ctk.CTkLabel(
            self.footer_inner, text="●", width=14,
            font=ctk.CTkFont(family="JetBrains Mono", size=11, weight="bold"),
            text_color=_color_pie, anchor="center",
        )
        self.footer_dot.pack(side="left", padx=(2, 6))
        self.footer_guardia = ctk.CTkLabel(
            self.footer_inner,
            text=f"{self._pie_codigo(_ia_pie)} EN GUARDIA",
            font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
            text_color=_color_pie, anchor="w",
        )
        self.footer_guardia.pack(side="left")
        ctk.CTkLabel(
            self.footer_inner, text="·", width=14,
            font=ctk.CTkFont(family="JetBrains Mono", size=10),
            text_color="#666666", anchor="center",
        ).pack(side="left", padx=(4, 2))
        self.footer_label = ctk.CTkLabel(
            self.footer_inner, text="",
            font=ctk.CTkFont(family="JetBrains Mono", size=10),
            text_color="#aaaaaa", anchor="w",
        )
        self.footer_label.pack(side="left", fill="x", expand=True, padx=(2, 8))
        self.footer_tip_btn = ctk.CTkButton(
            self.footer_inner, text="TIP ›", width=54, height=20,
            fg_color="#050505", hover_color="#161616",
            border_width=1, border_color=_color_pie, corner_radius=6,
            text_color=_color_pie,
            font=ctk.CTkFont(family="JetBrains Mono", size=9, weight="bold"),
            anchor="center", command=self._pie_pedir_tip,
        )
        self.footer_tip_btn.pack(side="right")
        for _w in (self.footer, self.footer_inner, self.footer_dot,
                   self.footer_guardia, self.footer_label,
                   self.footer_tip_btn):
            _w.bind("<Enter>", lambda _e=None: self._pie_hover(True), add="+")
            _w.bind("<Leave>", lambda _e=None: self._pie_hover(False), add="+")

        # Asistente Trinity, Fase 1. Tarjeta abajo a la derecha,
        # sobre main_area. PNX primero, XNX para CPU/RAM.
        self.asistente = None
        self._cpu_alto_consecutivo = 0
        self._ram_alta_avisada = False
        # CHAT-ADAPTATIVO-V1 el chat existe aunque el asistente
        # no cargue: Genesis lo abre desde la tarjeta en guardia.
        self.chat = None
        if ChatOverlay is not None:
            try:
                self.chat = ChatOverlay(self.main_area)
            except Exception:
                self.chat = None
        if AsistenteTrinity is not None:
            try:
                self.asistente = AsistenteTrinity(self.main_area)
                if self.chat is not None:
                    self.asistente.al_preguntar = (
                        lambda clave, texto: self.chat.abrir(clave, texto))
            except Exception:
                self.asistente = None
        # TARJETA-PLAN-PNX-V1 aviso de plan pendiente al iniciar:
        # se programa aqui y se consume solo con Genesis visible
        # y sesion; si todo esta limpio, silencio.
        self._programar_tarjeta_plan_pnx()

        # CPX Fase 1a: primer chequeo a los 10 s, luego cada 5 min.
        # Solo aviso, nunca actúa. Si hay conflicto, se ve ahora.
        try:
            self.after(10000, self._revisar_seguridad)
        except Exception:
            pass

        # Sensor .onion -> tarjeta CPX (solo aviso). Chequeo ligero en hilo cada 5 min,
        # primero a los 15 s. Solo aviso, sin acción automática.
        self._vigilante_onion = None
        self._onion_en_curso = False
        self._onion_resultado = None
        if VigilanteOnion is not None:
            try:
                self._vigilante_onion = VigilanteOnion()
                self.after(15000, self._revisar_onion)
            except Exception:
                self._vigilante_onion = None

        # PIE-GENESIS-V1 pie fijo: primera frase y rotacion.
        self._ip_publica = "consultando…"
        self.after(150, lambda: self.update_footer("trinity"))

        self.show_ai_frame("trinity")

        # HUD de Cerberus, por encima de todo lo demás.
        self._nombre_turno, self._ia_turno, self.color_turno = _turno_actual()
        self._crear_hud()

    # -- HUD heredado de Cerberus -----------------------------------------
    def _crear_hud(self):
        # Marco fino que une las 4 esquinas (1px, color del turno).
        self._marco_hud = []
        for _kw, _place in (
            (dict(width=900, height=1), dict(relx=0.5, y=10, anchor="n")),
            (dict(width=900, height=1), dict(relx=0.5, rely=1.0, y=-10, anchor="s")),
            (dict(width=1, height=540), dict(x=10, rely=0.5, anchor="w")),
            (dict(width=1, height=540), dict(relx=1.0, x=-10, rely=0.5, anchor="e")),
        ):
            _f = ctk.CTkFrame(self, fg_color=self.color_turno, **_kw)
            _f.place(**_place)
            self._marco_hud.append(_f)

        self._leds = []
        self._led_indice = 0
        self._hud_activo = False
        self._hud_color_activo = None
        # Esquinas dibujadas con líneas, simétricas: una L de 28x28.
        esquinas = [
            (0.0, 0.0, 10, 10, "nw", "SYS", VERDE, 44),
            (1.0, 0.0, -10, 10, "ne", "SEC", self.color_turno, -44),
            (0.0, 1.0, 10, -10, "sw", "NET", MORADO, 44),
            (1.0, 1.0, -10, -10, "se", "PWR", self.color_turno, -44),
        ]
        for relx, rely, x, y, anchor, texto, color, x_led in esquinas:
            ctk.CTkFrame(self, fg_color=self.color_turno, width=28, height=2).place(
                relx=relx, rely=rely, x=x, y=y, anchor=anchor)
            ctk.CTkFrame(self, fg_color=self.color_turno, width=2, height=28).place(
                relx=relx, rely=rely, x=x, y=y, anchor=anchor)
            marco = ctk.CTkFrame(self, fg_color=FONDO)
            marco.place(relx=relx, rely=rely, x=x_led, y=y, anchor=anchor)
            led = ctk.CTkLabel(
                marco, text="●", font=ctk.CTkFont(size=13, weight="bold"),
                text_color="#222222",
            )
            led.pack(side="left", padx=(0, 2))
            ctk.CTkLabel(
                marco, text=texto,
                font=ctk.CTkFont(family="JetBrains Mono", size=9), text_color=GRIS,
            ).pack(side="left")
            self._leds.append((led, color))
        self.after(300, self._parpadear_leds)

    def _parpadear_leds(self):
        """Un solo LED encendido a la vez, recorriendo las esquinas."""
        if not self.winfo_exists():
            return
        try:
            for i, (led, color) in enumerate(self._leds):
                if self._hud_activo and self._hud_color_activo:
                    color = self._hud_color_activo
                led.configure(text_color=color if i == self._led_indice else "#222222")
            self._led_indice = (self._led_indice + 1) % len(self._leds)
        except Exception:
            pass
        # Activo = rápido (200ms), reposo = lento (600ms).
        self.after(200 if self._hud_activo else 600, self._parpadear_leds)

    def set_hud_activo(self, activo, color=None):
        """Señal visual de carga: True = LEDs rápidos en `color`.

        Las pantallas de módulo (pnx/xnx/cpx) pueden llamarlo
        cuando empiezan a ejecutar un script, y con False al
        terminar. Así Cerberus sigue en segundo plano.
        """
        self._hud_activo = bool(activo)
        self._hud_color_activo = color

    # -- Cambio de pantalla dentro de la misma ventana ----------------------
    def show_ai_frame(self, ai_name, ejecutar=False):
        # CHAT-ADAPTATIVO-V1 el panel de Genesis no flota sobre
        # los modulos: al entrar a uno, se cierra.
        if ai_name != "trinity":
            # CARGA-EXPLICAR-PNX-V1 navegar cancela la carga de
            # Explicar: nada se muestra a medias en otro sector.
            _cancelar_carga = getattr(
                self, "_cancelar_carga_explicar", None)
            if callable(_cancelar_carga):
                try:
                    _cancelar_carga()
                except Exception:
                    pass
            _chat = getattr(self, "chat", None)
            if _chat is not None:
                try:
                    _chat.cerrar()
                except Exception:
                    pass
        # Al cambiar de módulo, los LEDs se aceleran 2s en el
        # color de ese módulo, como señal visual de carga.
        if hasattr(self, "_leds"):
            color_modulo = {
                "pnx": VERDE, "xnx": MORADO, "cpx": ROJO,
                "trinity": getattr(self, "color_turno", VERDE),
                "extras": GRIS,
                "settings": GRIS,
            }.get(ai_name, VERDE)
            self.set_hud_activo(True, color_modulo)
            self.after(2000, lambda: self.set_hud_activo(False))
        # CARGA-CERBERUS-V1 primera entrada a una IA: overlay
        # Cerberus de la guardia mientras se construye por
        # pasos. Navegar a otro sector cancela la carga.
        _carga = getattr(self, "_carga_cerberus_destino", None)
        if _carga is not None:
            if ai_name == _carga:
                return  # ya cargando ese sector
            self._cancelar_carga_cerberus()
        if ai_name in ("pnx", "xnx", "cpx") and \
                self._carga_cerberus_necesaria(ai_name):
            if self._iniciar_carga_cerberus(ai_name, ejecutar):
                return
        if ai_name == "extras":
            if ExtrasFrame is None or not _permiso("kernel.view"):
                return
            # OPT-P1-V1 KERNEL cacheado: no recrear ni retener
            # un arbol de widgets por cada entrada.
            if "extras" not in self.ai_frames:
                self.ai_frames["extras"] = ExtrasFrame(
                    self.main_area, theme=self.theme,
                    asistente=getattr(self, "asistente", None),
                    volver=lambda: self.show_ai_frame(self._ultimo_ai))
            self._mostrar(self.ai_frames["extras"], ai_name)
            self._actualizar_botones_sidebar(ai_name)
            return
        if ai_name == "settings":
            if not _permiso("kernel.prefs"):
                return
            self._mostrar(self._settings_frame(), ai_name)
            self._actualizar_botones_sidebar(ai_name)
            return
        if ai_name not in self.ai_frames:
            if ai_name == "trinity":
                frame = _TrinityFrame(self.main_area, theme=self.theme, ir_a=self.show_ai_frame, abrir_chat=self._abrir_chat_guardia)  # CHAT-ADAPTATIVO-V1
            elif ai_name == "pnx" and PrimeNodeXFrame is not None:
                frame = PrimeNodeXFrame(self.main_area, theme=self.theme, show_frame_callback=self.show_frame_callback, asistente=getattr(self, "asistente", None))
            elif ai_name == "xnx" and XentinelXFrame is not None:
                frame = XentinelXFrame(self.main_area, theme=self.theme, show_frame_callback=self.show_frame_callback, asistente=getattr(self, "asistente", None))
            elif ai_name == "cpx" and CypherXFrame is not None:
                frame = CypherXFrame(self.main_area, theme=self.theme, show_frame_callback=self.show_frame_callback, asistente=getattr(self, "asistente", None))
            else:
                return
            self.ai_frames[ai_name] = frame
        self._mostrar(self.ai_frames[ai_name], ai_name)
        self._actualizar_botones_sidebar(ai_name)
        if ai_name == "trinity":
            self._avisar_guardia_genesis()
        else:
            self._guardia_avisada = False
        if ejecutar and ai_name in ("pnx", "xnx", "cpx"):
            frame = self.ai_frames[ai_name]
            # Pequeña espera para que la pantalla ya se vea
            # antes de que la terminal empiece a imprimir.
            self.after(400, lambda f=frame: self._auto_ejecutar(f))

    # CARGA-CERBERUS-V1 overlay de primera entrada. El dock y el
    # pie quedan visibles; solo el area de contenido se cubre.
    # Pasos reales, marcados al completarse, sin % falso.
    _CARGA_PASOS = ("Sector asegurado", "Pantalla",
                    "Panel de control", "Historial del Deck")
    _CARGA_NOMBRES = {"pnx": "PrimeNodeX [PNX]",
                      "xnx": "XentinelX [XNX]",
                      "cpx": "CypherX [CPX]"}
    _CARGA_FRASES = {
        "pnx": "PrimeNodeX // preparando el taller",
        "xnx": "XentinelX // sintonizando la red",
        "cpx": "CypherX // preparando el perimetro",
    }

    def _carga_cerberus_necesaria(self, ai_name):
        frame = self.ai_frames.get(ai_name)
        if frame is None:
            return True
        return not getattr(frame, "_carga_cerberus_completa", False)

    def _cancelar_carga_cerberus(self):
        self._carga_cerberus_token = \
            getattr(self, "_carga_cerberus_token", 0) + 1
        self._carga_cerberus_destino = None
        overlay = getattr(self, "_carga_cerberus_overlay", None)
        self._carga_cerberus_overlay = None
        if overlay is not None:
            try:
                overlay.destroy()
            except Exception:
                pass

    def _iniciar_carga_cerberus(self, ai_name, ejecutar=False):
        clases = {"pnx": PrimeNodeXFrame, "xnx": XentinelXFrame,
                  "cpx": CypherXFrame}
        if clases.get(ai_name) is None:
            return False
        _turno, guardia, color = _turno_actual()
        clave_guardia = {"PrimeNodeX": "pnx", "XentinelX": "xnx",
                         "CypherX": "cpx"}[guardia]
        self._carga_cerberus_token = \
            getattr(self, "_carga_cerberus_token", 0) + 1
        token = self._carga_cerberus_token
        self._carga_cerberus_destino = ai_name
        self._carga_cerberus_color = color

        overlay = ctk.CTkFrame(
            self.main_area, fg_color="#050505", corner_radius=0,
            border_width=1, border_color=color)
        overlay.grid(row=0, column=0, sticky="nsew")
        overlay.lift()
        self._carga_cerberus_overlay = overlay
        centro = ctk.CTkFrame(overlay, fg_color="transparent")
        centro.place(relx=0.5, rely=0.5, anchor="center")

        # Lobo de Cerberus de la IA en guardia: su sitio es la
        # carga. Si la imagen falta, el overlay sigue sin ella.
        self._carga_cerberus_foto = None
        if Image is not None:
            for base in (Path(__file__).resolve().parents[2],
                         Path.cwd()):
                ruta = (base / "assets/images/trinityox"
                        / clave_guardia
                        / ("wolf_%s.png" % clave_guardia))
                if ruta.is_file():
                    try:
                        img = Image.open(ruta).convert("RGBA")
                        img.thumbnail((360, 360))
                        self._carga_cerberus_foto = ctk.CTkImage(
                            light_image=img, dark_image=img,
                            size=(180, 180))
                    except Exception:
                        self._carga_cerberus_foto = None
                    break
        if self._carga_cerberus_foto is not None:
            ctk.CTkLabel(
                centro, text="", image=self._carga_cerberus_foto,
            ).pack(pady=(0, 6))
        ctk.CTkLabel(
            centro, text="CERBERUS // %s EN GUARDIA" % guardia.upper(),
            font=ctk.CTkFont(family="JetBrains Mono", size=11,
                             weight="bold"),
            text_color=color).pack()
        ctk.CTkLabel(
            centro, text=self._CARGA_FRASES[ai_name],
            font=ctk.CTkFont(family="JetBrains Mono", size=13,
                             weight="bold"),
            text_color="#e8e8e8").pack(pady=(4, 2))
        ctk.CTkLabel(
            centro,
            text="Sector %s · acceso controlado"
                 % self._CARGA_NOMBRES[ai_name],
            font=ctk.CTkFont(family="JetBrains Mono", size=10),
            text_color=GRIS).pack(pady=(0, 14))
        self._carga_cerberus_segmentos = ctk.CTkLabel(
            centro, text="[ \u25b1\u25b1\u25b1\u25b1 ]",
            font=ctk.CTkFont(family="JetBrains Mono", size=14,
                             weight="bold"),
            text_color=color)
        self._carga_cerberus_segmentos.pack(pady=(0, 10))
        self._carga_cerberus_etiquetas = []
        for paso in self._CARGA_PASOS:
            etiqueta = ctk.CTkLabel(
                centro, text="\u25cb  " + paso, width=240,
                anchor="w",
                font=ctk.CTkFont(family="JetBrains Mono", size=11),
                text_color="#666666")
            etiqueta.pack(pady=1)
            self._carga_cerberus_etiquetas.append(etiqueta)
        self._actualizar_botones_sidebar(ai_name)
        # 30 ms para que el overlay se pinte antes del primer
        # paso pesado; despues, un paso por after().
        self.after(30, lambda: self._carga_cerberus_paso(
            token, ai_name, ejecutar, 0))
        return True

    def _carga_cerberus_marcar(self, completados, actual=None):
        try:
            segmentos = "".join(
                "\u25b0" if i < completados else "\u25b1"
                for i in range(len(self._CARGA_PASOS)))
            self._carga_cerberus_segmentos.configure(
                text="[ %s ]" % segmentos)
            for i, etiqueta in enumerate(
                    self._carga_cerberus_etiquetas):
                if i < completados:
                    etiqueta.configure(
                        text="\u25cf  " + self._CARGA_PASOS[i],
                        text_color=self._carga_cerberus_color)
                elif i == actual:
                    etiqueta.configure(
                        text="\u25b8  " + self._CARGA_PASOS[i],
                        text_color="#e8e8e8")
                else:
                    etiqueta.configure(
                        text="\u25cb  " + self._CARGA_PASOS[i],
                        text_color="#666666")
        except Exception:
            pass

    def _carga_cerberus_paso(self, token, ai_name, ejecutar, paso):
        if token != getattr(self, "_carga_cerberus_token", None):
            return  # cancelada: el operador navego a otro sector
        if paso >= len(self._CARGA_PASOS):
            self._carga_cerberus_terminar(token, ai_name, ejecutar)
            return
        self._carga_cerberus_marcar(paso, actual=paso)
        self.update_idletasks()
        try:
            if paso == 1 and ai_name not in self.ai_frames:
                clases = {"pnx": PrimeNodeXFrame,
                          "xnx": XentinelXFrame,
                          "cpx": CypherXFrame}
                self.ai_frames[ai_name] = clases[ai_name](
                    self.main_area, theme=self.theme,
                    show_frame_callback=self.show_frame_callback,
                    asistente=getattr(self, "asistente", None))
            elif paso == 2:
                panel = getattr(self.ai_frames[ai_name],
                                "_panel_control_personalidad", None)
                if panel is not None:
                    panel()  # idempotente si ya se aplico
            elif paso == 3:
                frame = self.ai_frames[ai_name]
                deck = (getattr(frame, "chat_amplio", None)
                        or getattr(frame, "chat_deck", None))
                ya_abierto = (
                    deck is not None
                    and getattr(deck, "expediente", None) is not None)
                if not ya_abierto:
                    abrir = (getattr(frame, "abrir_chat_pnx", None)
                             or getattr(frame, "abrir_chat_deck",
                                        None))
                    if abrir is not None:
                        abrir()
                # El after(300) de XNX/CPX ya no repinta: el
                # historial quedo pintado bajo el overlay.
                frame._deck_carga_cerberus = True
        except Exception:
            self._cancelar_carga_cerberus()
            raise
        self._carga_cerberus_marcar(paso + 1)
        self.after(10, lambda: self._carga_cerberus_paso(
            token, ai_name, ejecutar, paso + 1))

    def _carga_cerberus_terminar(self, token, ai_name, ejecutar):
        if token != getattr(self, "_carga_cerberus_token", None):
            return
        frame = self.ai_frames[ai_name]
        frame._carga_cerberus_completa = True
        self._carga_cerberus_destino = None
        self._mostrar(frame, ai_name)
        self._actualizar_botones_sidebar(ai_name)
        self._guardia_avisada = False
        overlay = getattr(self, "_carga_cerberus_overlay", None)
        self._carga_cerberus_overlay = None
        if overlay is not None:
            overlay.destroy()
        if ejecutar:
            self.after(400, lambda f=frame: self._auto_ejecutar(f))

    # TARJETA-PLAN-PNX-V1 PrimeNodeX avisa al iniciar solo si
    # quedo un plan pendiente en el expediente del usuario.
    def _programar_tarjeta_plan_pnx(self):
        if getattr(self, "_tarjeta_plan_pnx_programada", False):
            return
        self._tarjeta_plan_pnx_programada = True
        try:
            self.after(1100, self._avisar_plan_pnx_pendiente)
        except Exception:
            self._tarjeta_plan_pnx_programada = False

    def _avisar_plan_pnx_pendiente(self):
        self._tarjeta_plan_pnx_programada = False
        if not self.winfo_exists():
            return
        # Solo en Genesis visible: si el operador ya entro a otro
        # sector, no aparece encima; _mostrar lo reprograma al
        # volver. Sin sesion tampoco se consume el aviso.
        genesis = None
        if isinstance(getattr(self, "ai_frames", None), dict):
            genesis = self.ai_frames.get("trinity")
        if genesis is not None and \
                getattr(self, "current_frame", None) is not genesis:
            return
        try:
            if not self.winfo_viewable():
                return
        except Exception:
            pass
        try:
            from core.ia.plan_pnx_pendiente import (
                mensaje_tarjeta, plan_pendiente, usuario_sesion)
            usuario = usuario_sesion()
        except Exception:
            return
        if not usuario:
            return
        if getattr(self, "_tarjeta_plan_pnx_usuario", None) == usuario:
            return  # ya se aviso (o hubo silencio) en esta sesion
        self._tarjeta_plan_pnx_usuario = usuario
        asistente = getattr(self, "asistente", None)
        if asistente is None:
            return
        try:
            plan = plan_pendiente(usuario)
        except Exception:
            plan = None
        if not plan:
            return  # completo, limpio o sin plan: silencio
        def _ver_plan():
            # Entra a la zona PNX (Cerberus la primera vez) y el
            # Plan Guiado se reanuda en el paso guardado. No
            # ejecuta ningun script.
            self.show_ai_frame("pnx")
        try:
            # Preguntar lo pone el asistente con este aviso como
            # contexto; Ver plan es la accion de la tarjeta.
            asistente.avisar(
                "plan_pnx_pendiente", mensaje_tarjeta(plan),
                ia="pnx", accion=("Ver plan", _ver_plan),
                sin_cooldown=True)
        except Exception:
            pass


    # en el único timer del gestor, caché por mtime (sin leer disco
    # cada segundo), pila oculta fuera de Génesis.


    def _auto_ejecutar(self, frame):
        if not _permiso("modules.run"):
            return
        try:
            if frame.winfo_exists() and hasattr(frame, "ejecutar"):
                frame.ejecutar()
        except Exception:
            pass

    def _abrir_chat_pnx(self):
        """Chat por defecto con PNX, sin cambiar la guardia."""
        chat=getattr(self,"chat",None)
        if chat is not None:
            chat.abrir("pnx", getattr(self,"_briefing_pnx",""))  # IA-COLECTIVA-V2 briefing Genesis
        else:
            self.show_ai_frame("pnx")

    def _abrir_chat_guardia(self, clave=None):
        """CHAT-ADAPTATIVO-V1 Genesis: abre el chat de la IA en
        guardia desde su tarjeta. No fijo, misma ventana, con
        su identidad y su expediente chat_libre."""
        if clave not in ("pnx", "xnx", "cpx"):
            _n, ia_turno, _c = _turno_actual()
            clave = {"PrimeNodeX": "pnx", "XentinelX": "xnx",
                     "CypherX": "cpx"}[ia_turno]
        chat = getattr(self, "chat", None)
        if chat is not None:
            chat.abrir(clave, origen="genesis")
        else:
            self.show_ai_frame(clave)

    # CARGA-EXPLICAR-PNX-V1 carga Cerberus al Explicar en chat
    # desde XNX/CPX: panel a la izquierda, mismo sitio/tamano
    # que el flotante, Plan Guiado visible a la derecha.
    _EXPLICAR_NOMBRES = {"xnx": ("XentinelX", MORADO),
                         "cpx": ("CypherX", ROJO)}
    _EXPLICAR_BARRAS = ("[ \u25b0\u25b1\u25b1\u25b1 ]",
                        "[ \u25b0\u25b0\u25b1\u25b1 ]",
                        "[ \u25b0\u25b0\u25b0\u25b1 ]",
                        "[ \u25b0\u25b0\u25b0\u25b0 ]",
                        "[ \u25b1\u25b0\u25b0\u25b1 ]",
                        "[ \u25b1\u25b1\u25b0\u25b0 ]",
                        "[ \u25b1\u25b1\u25b1\u25b0 ]")

    def _explicar_pasos(self, origen):
        nombre = self._EXPLICAR_NOMBRES[origen][0]
        return ("Enlace con %s" % nombre,
                "Deck de PrimeNodeX",
                "Expediente de PrimeNodeX",
                "Historial y contexto del paso")

    def _cancelar_carga_explicar(self):
        self._carga_explicar_token = \
            getattr(self, "_carga_explicar_token", 0) + 1
        overlay = getattr(self, "_carga_explicar_overlay", None)
        self._carga_explicar_overlay = None
        if overlay is not None:
            try:
                overlay.destroy()
            except Exception:
                pass

    def _carga_explicar_marcar(self, completados, actual=None,
                               detalle=""):
        pasos = getattr(self, "_carga_explicar_pasos", ())
        try:
            segmentos = "".join(
                "\u25b0" if i < completados else "\u25b1"
                for i in range(len(pasos)))
            self._carga_explicar_segmentos.configure(
                text="[ %s ]" % segmentos)
            for i, etiqueta in enumerate(
                    self._carga_explicar_etiquetas):
                if i < completados:
                    etiqueta.configure(
                        text="\u25cf  " + pasos[i],
                        text_color=VERDE)
                elif i == actual:
                    texto = "\u25b8  " + pasos[i]
                    if detalle:
                        texto += " · " + detalle
                    etiqueta.configure(text=texto,
                                       text_color="#e8e8e8")
                else:
                    etiqueta.configure(
                        text="\u25cb  " + pasos[i],
                        text_color="#666666")
        except Exception:
            pass

    def _carga_explicar_animar(self, token):
        # Barras del prototipo de Adamska mientras un paso
        # trabaja; se detienen al terminar o cancelar. El
        # avance real lo marcan los pasos, no las barras.
        if token != getattr(self, "_carga_explicar_token", None):
            return
        overlay = getattr(self, "_carga_explicar_overlay", None)
        if overlay is None or not overlay.winfo_exists():
            return
        indice = getattr(self, "_carga_explicar_barra", 0)
        try:
            self._carga_explicar_barras.configure(
                text=self._EXPLICAR_BARRAS[
                    indice % len(self._EXPLICAR_BARRAS)])
        except Exception:
            return
        self._carga_explicar_barra = indice + 1
        self.after(140, lambda: self._carga_explicar_animar(token))

    def _iniciar_carga_explicar(self, contexto, origen):
        chat = getattr(self, "chat", None)
        if chat is None or origen not in self._EXPLICAR_NOMBRES:
            return False
        if getattr(self, "_carga_explicar_overlay", None) \
                is not None:
            return True  # ya cargando: doble clic no duplica
        nombre, color_ia = self._EXPLICAR_NOMBRES[origen]
        self._carga_explicar_token = \
            getattr(self, "_carga_explicar_token", 0) + 1
        token = self._carga_explicar_token
        self._carga_explicar_pasos = self._explicar_pasos(origen)
        self._carga_explicar_barra = 0

        overlay = ctk.CTkFrame(
            self.main_area, width=400, height=500,
            fg_color="#050505", corner_radius=10,
            border_width=1, border_color=VERDE)
        overlay.pack_propagate(False)
        overlay.place(relx=0.0, rely=1.0, x=12, y=-48,
                      anchor="sw")
        overlay.lift()
        self._carga_explicar_overlay = overlay
        centro = ctk.CTkFrame(overlay, fg_color="transparent")
        centro.place(relx=0.5, rely=0.5, anchor="center")

        # Lobo Cerberus de PrimeNodeX: su sitio es la carga.
        if getattr(self, "_carga_explicar_foto", None) is None \
                and Image is not None:
            for base in (Path(__file__).resolve().parents[2],
                         Path.cwd()):
                ruta = (base / "assets/images/trinityox/pnx"
                        / "wolf_pnx.png")
                if ruta.is_file():
                    try:
                        img = Image.open(ruta).convert("RGBA")
                        img.thumbnail((220, 220))
                        self._carga_explicar_foto = ctk.CTkImage(
                            light_image=img, dark_image=img,
                            size=(110, 110))
                    except Exception:
                        self._carga_explicar_foto = None
                    break
        foto = getattr(self, "_carga_explicar_foto", None)
        if foto is not None:
            ctk.CTkLabel(centro, text="", image=foto).pack(
                pady=(0, 6))
        ctk.CTkLabel(
            centro, text="CERBERUS // PRIMENODEX",
            font=ctk.CTkFont(family="JetBrains Mono", size=11,
                             weight="bold"),
            text_color=VERDE).pack()
        ctk.CTkLabel(
            centro,
            text="PrimeNodeX está checando los datos",
            font=ctk.CTkFont(family="JetBrains Mono", size=13,
                             weight="bold"),
            text_color="#e8e8e8").pack(pady=(4, 0))
        ctk.CTkLabel(
            centro, text="con %s" % nombre,
            font=ctk.CTkFont(family="JetBrains Mono", size=13,
                             weight="bold"),
            text_color=color_ia).pack(pady=(0, 2))
        ctk.CTkLabel(
            centro,
            text="Un momento, Enseguida te explico este paso.",
            font=ctk.CTkFont(family="JetBrains Mono", size=10),
            text_color=GRIS).pack(pady=(0, 12))
        self._carga_explicar_barras = ctk.CTkLabel(
            centro, text=self._EXPLICAR_BARRAS[0],
            font=ctk.CTkFont(family="JetBrains Mono", size=14,
                             weight="bold"),
            text_color=VERDE)
        self._carga_explicar_barras.pack(pady=(0, 4))
        self._carga_explicar_segmentos = ctk.CTkLabel(
            centro, text="[ \u25b1\u25b1\u25b1\u25b1 ]",
            font=ctk.CTkFont(family="JetBrains Mono", size=14,
                             weight="bold"),
            text_color=VERDE)
        self._carga_explicar_segmentos.pack(pady=(0, 10))
        self._carga_explicar_etiquetas = []
        for paso in self._carga_explicar_pasos:
            etiqueta = ctk.CTkLabel(
                centro, text="\u25cb  " + paso, width=300,
                anchor="w",
                font=ctk.CTkFont(family="JetBrains Mono",
                                 size=11),
                text_color="#666666")
            etiqueta.pack(pady=1)
            self._carga_explicar_etiquetas.append(etiqueta)
        self._carga_explicar_marcar(0, actual=0)
        self.update_idletasks()
        self._carga_explicar_animar(token)

        _frame = self.ai_frames.get(origen)
        _deck_fijo = getattr(_frame, "chat_deck", None)

        def _al_paso(paso, fase, detalle=""):
            if token != getattr(self, "_carga_explicar_token",
                                None):
                return
            if fase == "actual":
                self._carga_explicar_marcar(paso - 1,
                                            actual=paso - 1)
            elif fase == "progreso":
                self._carga_explicar_marcar(
                    paso - 1, actual=paso - 1,
                    detalle=detalle)
            elif fase == "hecho":
                self._carga_explicar_marcar(paso)

        def _al_terminar(ok):
            if token != getattr(self, "_carga_explicar_token",
                                None):
                return
            self._cancelar_carga_explicar()
            if not ok:
                try:
                    _frame.estado.configure(
                        text="PrimeNodeX no pudo abrir su Deck; "
                             "tu Deck no se tocó",
                        text_color="orange")
                except Exception:
                    pass

        try:
            chat.abrir_por_pasos(
                "pnx", contexto or "", origen=origen,
                posicion="izquierda", minimizable=True,
                deck_fijo=_deck_fijo, al_paso=_al_paso,
                al_terminar=_al_terminar)
        except Exception:
            self._cancelar_carga_explicar()
            return False
        return True

    def abrir_chat_pnx_plan(self, contexto="", origen="plan",
                            con_carga=True):
        """PLAN-FLOTANTE-PNX-V1 Deck flotante de PrimeNodeX con
        contexto del Plan Guiado, desde XNX/CPX. Mismo overlay
        de Genesis, misma ventana, identidad y expediente de
        PNX; el Deck fijo de la IA visitada no se toca. Al
        navegar a otro sector show_ai_frame lo cierra.
        CARGA-EXPLICAR-PNX-V1 Explicar abre con carga Cerberus
        por pasos reales a la izquierda; el acuse de Confirmar
        hecho sigue sincrono como en la v3."""
        chat = getattr(self, "chat", None)
        if chat is None:
            return False
        if con_carga and origen in ("xnx", "cpx"):
            return self._iniciar_carga_explicar(contexto, origen)
        try:
            # PLAN-FLOTANTE-PNX-V2 a la izquierda, sin tapar el
            # Plan Guiado de la derecha, y minimizable al
            # boton con el lobo PNX.
            # PLAN-POR-PANTALLA-V3 al minimizar, el logo va a
            # la fila de escritura del Deck fijo de XNX/CPX
            # (grafico de Adamska), no flotando sobre el input.
            _frame = self.ai_frames.get(origen)
            _deck_fijo = (getattr(_frame, "chat_deck", None)
                          if origen in ("xnx", "cpx") else None)
            chat.abrir("pnx", contexto or "", origen=origen,
                       posicion="izquierda", minimizable=True,
                       deck_fijo=_deck_fijo)
        except Exception:
            return False
        return True

    def acuse_chat_pnx_plan(self, texto, contexto="",
                            origen="plan"):
        """PLAN-FLOTANTE-PNX-V2 acuse de Confirmar hecho desde
        XNX/CPX en el flotante de PrimeNodeX, como en su
        pantalla. Reabre/restaura a la izquierda con el
        contexto del paso siguiente o del cierre y escribe el
        acuse en su expediente; el Deck fijo no se toca."""
        chat = getattr(self, "chat", None)
        if chat is None or not texto:
            return False
        # CARGA-EXPLICAR-PNX-V1 confirmar durante la carga la
        # cancela y el acuse sale sincrono, como en la v3.
        self._cancelar_carga_explicar()
        if not self.abrir_chat_pnx_plan(contexto, origen=origen,
                                        con_carga=False):
            return False
        try:
            return bool(chat.acuse(texto))
        except Exception:
            return False

    def _abrir_plan_pnx(self):
        # PNX-PLAN-VISIBLE-V1 tarjeta abre el plan, sin re-ejecutar.
        self.show_ai_frame("pnx")
        frame=self.ai_frames.get("pnx")
        if frame is not None and hasattr(frame,"mostrar_plan_pnx"):
            self.after(200, frame.mostrar_plan_pnx)


    def _avisar_guardia_genesis(self):
        """Una vez por entrada a Génesis: la IA en guardia
        invita a ejecutar su análisis. Sin botón en su tarjeta,
        para no saturar Génesis de botones."""
        if getattr(self, "_guardia_avisada", False):
            return
        self._guardia_avisada = True
        if getattr(self, "asistente", None) is None:
            return
        _n, ia_turno, _c = _turno_actual()
        clave = {"PrimeNodeX": "pnx", "XentinelX": "xnx", "CypherX": "cpx"}[ia_turno]
        mensajes = {
            "pnx": "Estoy en guardia. ¿Analizamos la tostadora ahora?",
            "xnx": "Estoy en guardia, cariño. ¿Vemos qué secretos ocultas?",
            "cpx": "En guardia. ¿Activamos el Protocolo BSL ahora?",
        }
        self.after(900, lambda: self.asistente.avisar(
            "guardia_genesis", mensajes[clave], ia=clave,
            accion=(("Ejecutar",
                     lambda k=clave: self.show_ai_frame(k, ejecutar=True))
                    if _permiso("modules.run") else None),
            sin_cooldown=True))
        self._revisar_salud_manada()  # SALUD-MANADA-PNX-V1

    def _revisar_salud_manada(self):
        # salud genesis
        if getattr(self, "_salud_manada_hecha", False):
            return
        self._salud_manada_hecha = True
        if not _permiso("modules.run"):
            return
        self._salud_manada_resultado = None
        def _hilo():
            try:
                from core.ia import pnx_health as _salud
                from core.registro import registro_eventos as _reg
                _reg.script("scs_pnx_plan_builder.py", "inicio", ia="pnx")
                data = _salud.run_plan()
                _reg.script("scs_pnx_plan_builder.py",
                            "atencion" if data.get("atencion") else "fin",
                            ia="pnx")
                self._salud_manada_resultado = data
            except Exception:
                self._salud_manada_resultado = {"atencion": False}
        threading.Thread(target=_hilo, daemon=True).start()
        self.after(700, self._poll_salud_manada)

    def _poll_salud_manada(self):
        if not self.winfo_exists():
            return
        data = getattr(self, "_salud_manada_resultado", None)
        if data is None:
            self.after(700, self._poll_salud_manada)
            return
        try:
            from core.ia import pnx_health as _salud
            mensaje = _salud.card_message(data)
            # IA-COLECTIVA-V2 briefing PNX 3 lineas, sin tarjeta si limpio.
            try:
                from core.ia import pnx_bridge as _bus
                # PLAN-POR-PANTALLA-V3 briefing de salud PNX:
                # solo su zona en esta fase.
                self._briefing_pnx="\n".join(
                    _bus.briefing(ia="pnx"))
                def _fondo():
                    try:
                        r=_bus.fondo_diario_si_toca()
                        if r.get("estado")=="atencion" and getattr(self,"asistente",None) is not None:
                            self.after(0,lambda: self.asistente.avisar(
                                "fondo_diario","\n".join(r.get("briefing",[])),ia="pnx",
                                accion=("Pedir Plan a PrimeNodeX",self._abrir_plan_pnx)))
                    except Exception: pass
                threading.Thread(target=_fondo,daemon=True).start()
            except Exception: pass
        except Exception:
            mensaje = None
        if mensaje and getattr(self, "asistente", None) is not None:
            def _ver_plan():
                # PNX-PLAN-VISIBLE-V1
                self.show_ai_frame("pnx")
                frame = self.ai_frames.get("pnx")
                if frame is not None and hasattr(frame, "mostrar_plan_pnx"):
                    self.after(200, frame.mostrar_plan_pnx)
            self.asistente.avisar("salud_manada", mensaje, ia="pnx",
                                  accion=("Ver plan", _ver_plan))

    def _actualizar_botones_sidebar(self, ai_name):
        """PNX/XNX/CPX deshabilitados en Génesis, habilitados
        al seleccionar una IA (por su tarjeta Abrir).
        Excepción: la IA en turno sí queda habilitada en
        Génesis, porque ya está de guardia."""
        if not hasattr(self, "_botones_sidebar"):
            return
        _n, ia_turno, _c = _turno_actual()
        clave_turno = {"PrimeNodeX": "pnx", "XentinelX": "xnx", "CypherX": "cpx"}[ia_turno]
        # Dock siempre habilitado: entra al módulo sin ejecutar,
        # para elegir scripts individuales. Los botones de
        # Génesis entran Y ejecutan el análisis completo.
        for clave in ("pnx", "xnx", "cpx"):
            btn = self._botones_sidebar.get(clave)
            if btn is not None:
                try:
                    btn.configure(state="normal")
                except Exception:
                    pass
        try:
            self.lbl_pantalla.configure(
                text=f"[SECTOR: {dict(trinity='GÉNESIS', extras='KERNEL', settings='CONFIGURACIÓN').get(ai_name, ai_name.upper())}]")
        except Exception:
            pass

    def _parpadear_pantalla(self):
        """SECTOR: parpadeo muy lento, gris ↔ gris oscuro."""
        if not self.winfo_exists():
            return
        try:
            self._pantalla_encendida = not getattr(self, "_pantalla_encendida", True)
            self.lbl_pantalla.configure(
                text_color=GRIS if self._pantalla_encendida else "#555555")
        except Exception:
            pass
        self.after(1200, self._parpadear_pantalla)

    def _vigilar_guardia(self):
        """DOCK-GUARDIA-V1 al cambiar el turno, el marco
        toma los nombres de la nueva guardia. Destinos del
        dock y pie/ticker no se tocan."""
        if not self.winfo_exists():
            return
        try:
            nombre_turno, ia_turno, color_turno = _turno_actual()
            if ia_turno != getattr(self, "_ia_guardia_actual", None):
                self._ia_guardia_actual = ia_turno
                self._nombre_turno, self._ia_turno = nombre_turno, ia_turno
                self.color_turno = color_turno
                for _f in getattr(self, "_marco_hud", []):
                    _f.configure(fg_color=color_turno)
                datos = _datos_guardia(ia_turno)
                self.lbl_guardia_sidebar.configure(
                    text=f"● {ia_turno.upper()} EN GUARDIA", text_color=color_turno)
                # DOCK-BOTONES-FLECHA GENESIS sigue a la guardia
                _gen = getattr(self, "_dock_botones", {}).get("trinity")
                if _gen is not None:
                    _gen[0].configure(border_color=color_turno)
                    _gen[1].configure(text_color=color_turno)
                    _gen[2].configure(text_color=color_turno)
                self.lbl_dock_titulo.configure(text=datos["dock"])
                self.lbl_sys_titulo.configure(text=datos["sistema"])
                self.lbl_red_titulo.configure(
                    text=datos["red"].format(iface=interfaz_fisica()))
                frame = self.ai_frames.get("trinity")
                if frame is not None and hasattr(frame, "actualizar_guardia"):
                    frame.actualizar_guardia(ia_turno)
                self.update_footer(getattr(self, "_current_footer_ai", "trinity"))
        except Exception:
            pass
        self.after(30000, self._vigilar_guardia)

    def _actualizar_red(self):
        if not self.winfo_exists() or getattr(self,"_red",None) is None: return
        try:
            vrx,vtx,iface=self._red.velocidades()
            self._red_rx_hist.append(vrx); self._red_rx_hist.pop(0)
            self._red_tx_hist.append(vtx); self._red_tx_hist.pop(0)
            registrar(vrx,vtx)
            _iface = interfaz_fisica()
            self.lbl_red_titulo.configure(text=_datos_guardia(getattr(self, "_ia_guardia_actual", "PrimeNodeX"))["red"].format(iface=_iface))
            self.lbl_red_rx.configure(text=f"Rx↓ {formato(vrx)}")
            self.lbl_red_tx.configure(text=f"Tx↑ {formato(vtx)}")
            # Tor/VPN cada 4 s (lanza subprocesos); velocidades cada 1 s.
            self._red_tick=getattr(self,"_red_tick",3)+1
            if self._red_tick>=4:
                self._red_tick=0
                if not getattr(self, '_tor_en_curso', False):
                    self._tor_en_curso = True
                    def _hilo_tor():
                        try:
                            _res = estado_tor_vpn()
                        except Exception:
                            _res = ('superficie', '#22ff66', 'SUPERFICIE')
                        self._tor_en_curso = False
                        try:
                            self.after(0, lambda r=_res: self._aplicar_tor_vpn(*r))
                        except Exception:
                            pass
                    threading.Thread(target=_hilo_tor, daemon=True).start()
        except Exception: pass
        self.after(1000,self._actualizar_red)

    def _aplicar_tor_vpn(self, clave, color, texto):
        # OPT-P0-V1 pinta el semaforo; el calculo va en hilo.
        try:
            # TRINITY-SCRIPTS-V1: dos lecturas confirman; inicial silencioso.
            try:
                if getattr(self,"_detector_red",None) is None:
                    from core.red.red_transiciones import DetectorRed
                    self._detector_red=DetectorRed(confirmaciones=2,cooldown=300)
                _guardia={"PrimeNodeX":"pnx","XentinelX":"xnx","CypherX":"cpx"}.get(getattr(self,"_ia_turno","PrimeNodeX"),"pnx")
                for _ev in self._detector_red.alimentar(clave,guardia=_guardia):
                    _sonido_evento(_ev["sonido"])  # sonido_ia respeta toggle
                    try:
                        from core.registro import registro_eventos as _reg_red
                        _reg_red.seguridad(_ev["evento"],"ok",f"{_ev['desde']}->{_ev['hacia']} via {_ev['ia']}")
                    except Exception: pass
                    if getattr(self,"asistente",None) is not None:
                        self.asistente.avisar(_ev["tipo"],_ev["mensaje"],ia=_ev["ia"])
            except Exception: pass
            self._red_clave_previa=clave
            texto={"superficie":"SUPERFICIE [VPN DESACTIVADA]","vpn":"SUPERFICIE [VPN ACTIVA]","tor":"TOR [VPN DESACTIVADA]","tor_vpn":"TOR [VPN ACTIVA]"}.get(clave,texto)
            self.lbl_red_led.configure(text_color=color)
            self.lbl_red_estado.configure(text=texto,text_color=color)
        except Exception:
            pass

    def _actualizar_sistema(self):
        if not self.winfo_exists():
            return
        try:
            cpu, ram_usada, ram_total = _leer_sistema()
            self.lbl_cpu.configure(text=f"CPU:  {cpu:4.0f}%")
            self.barra_cpu.set(max(0.0, min(1.0, cpu / 100.0)))
            if ram_total > 0:
                self.lbl_ram.configure(text=f"RAM:  {ram_usada:.1f} / {ram_total:.1f} GB")
                self.barra_ram.set(max(0.0, min(1.0, ram_usada / ram_total)))
            # Asistente Fase 1: CPU >80% sostenido 10 s = 5 lecturas
            # de 2 s. RAM >85% una vez, hasta que baje de 80%.
            try:
                if getattr(self, "asistente", None) is not None:
                    if cpu > 80:
                        self._cpu_alto_consecutivo = getattr(self, "_cpu_alto_consecutivo", 0) + 1
                    else:
                        self._cpu_alto_consecutivo = 0
                    if self._cpu_alto_consecutivo >= 5:
                        self._cpu_alto_consecutivo = 0
                        self.asistente.avisar(
                            "cpu_alto",
                            f"CPU en {cpu:.0f}% desde hace 10 s. ¿Cerramos algo que pese?")
                    if ram_total > 0:
                        pct_ram = ram_usada / ram_total * 100.0
                        if pct_ram > 85 and not getattr(self, "_ram_alta_avisada", False):
                            self._ram_alta_avisada = True
                            self.asistente.avisar(
                                "ram_alta",
                                f"RAM en {pct_ram:.0f}% ({ram_usada:.1f} / {ram_total:.1f} GB). Te vigilo.")
                        elif pct_ram < 80:
                            self._ram_alta_avisada = False
            except Exception:
                pass
            # LED parpadeante del panel, en el color del turno.
            self._sys_led_encendido = not getattr(self, "_sys_led_encendido", True)
            self.lbl_sys_led.configure(
                text_color=getattr(self, "color_turno", VERDE) if self._sys_led_encendido else "#222222")
        except Exception:
            pass
        self.after(2000, self._actualizar_sistema)

    def _consultar_ip(self):
        try:
            with urllib.request.urlopen("https://api.ipify.org", timeout=4) as r:
                ip = r.read().decode("utf-8").strip()
            if ip:
                self._ip_publica = ip
                # Reconstruir el ticker con la IP ya conocida.
                self.after(0, lambda: self.update_footer(self._ultimo_ai))
        except Exception:
            self._ip_publica = "sin conexión"

    def _settings_frame(self):
        if "settings" not in self.ai_frames:
            self.ai_frames["settings"] = _SettingsFrame(
                self.main_area, theme=self.theme,
                volver=lambda: self.show_ai_frame(self._ultimo_ai),
            )
        return self.ai_frames["settings"]

    # TARJETA-XNX-BASE-ESTABLE-V1 tarjeta XNX 3-4 sin pila ni poll:
    # consulta única al entrar a Génesis (sync tras
    # current_frame); cola simple con +N y fade.
    def _sincronizar_tarjeta_genesis(self, ai_name=None):
        asistente = getattr(self, "asistente", None)
        if asistente is None:
            return
        fn = getattr(asistente, "establecer_visible", None)
        if callable(fn):
            try:
                fn(ai_name == "trinity")
            except Exception:
                pass
        if ai_name == "trinity":
            self._consultar_tarjeta_xnx()

    def _consultar_tarjeta_xnx(self):
        """Una consulta por ingreso a Génesis. Sin poll:
        fuera de Génesis no se lee el estado."""
        asistente = getattr(self, "asistente", None)
        if asistente is None:
            return
        try:
            try:
                from brain.escalera_xnx import (
                    estado_genesis_xnx)
            except ImportError:
                from escalera_xnx import estado_genesis_xnx
            estado = estado_genesis_xnx()
        except Exception:
            return
        if not estado:
            # Expiró o bajó de nivel: fuera de cola/visible
            # y Entendido limpio para una futura restricción.
            self._xnx_tarjeta_oculta = None
            self._xnx_tarjeta_estado = None
            try:
                asistente.retirar(dedupe="restriccion_xnx")
            except Exception:
                pass
            return
        nivel = estado.get("nivel_max", 3)
        caps = tuple(sorted(
            (c.get("capacidad"), c.get("nivel"))
            for c in estado.get("capacidades", [])))
        restante = max(
            [c.get("restante_s", 0)
             for c in estado.get("capacidades", [])] or [0])
        firma = (nivel, caps)
        self._xnx_tarjeta_estado = (firma, restante)
        oculta = getattr(self, "_xnx_tarjeta_oculta", None)
        if oculta is not None:
            firma_oculta, restante_oculto = oculta
            # Re-escalada: otro nivel/capacidad o pausa
            # extendida rompe el Entendido de la sesión.
            if firma == firma_oculta and \
                    restante <= restante_oculto + 2:
                return
            self._xnx_tarjeta_oculta = None
        if nivel >= 4:
            detalle = "Nivel 4 · hasta revisión."
        elif restante >= 3600:
            detalle = ("Nivel %d · restante %d h %d min."
                       % (nivel, restante // 3600,
                          (restante % 3600) // 60))
        elif restante >= 60:
            detalle = ("Nivel %d · restante %d min %d s."
                       % (nivel, restante // 60,
                          restante % 60))
        else:
            detalle = ("Nivel %d · restante %d s."
                       % (nivel, restante))
        texto = ("XentinelX pausó una capacidad riesgosa. "
                 + detalle
                 + " Detalle y apelación en la zona XNX.")
        try:
            asistente.avisar(
                "restriccion_xnx", texto, ia="xnx",
                dedupe="restriccion_xnx", sin_cooldown=True,
                duracion_ms=10000,
                botones=[("Ver en XNX",
                          self._xnx_ver_en_zona, "primario"),
                         ("Entendido",
                          self._xnx_entendido,
                          "secundario")])
        except Exception:
            pass

    def _xnx_ver_en_zona(self, *_args):
        # TARJETA-VER-XNX-V1 ya la vio: como Entendido, no se
        # repinta al volver a Génesis (repintar tras destruir
        # el frame segfaulteaba). Re-escalada sí reaparece.
        estado = getattr(self, "_xnx_tarjeta_estado", None)
        if estado is not None:
            self._xnx_tarjeta_oculta = estado
        fn = getattr(self, "show_ai_frame", None)
        if callable(fn):
            fn("xnx")

    def _xnx_entendido(self, *_args):
        """Oculta en esta sesión; no levanta nada."""
        estado = getattr(self, "_xnx_tarjeta_estado", None)
        if estado is not None:
            self._xnx_tarjeta_oculta = estado


    def _mostrar(self, frame, ai_name):
        # TARJETA-PLAN-PNX-V1 al llegar a Genesis (arranque o
        # regreso), una sola vez por usuario y sesion.
        if ai_name == "trinity":
            self._programar_tarjeta_plan_pnx()
        if self.current_frame is not None:
            _saliente = getattr(self.current_frame, 'desactivar_opt', None)
            if _saliente is not None:
                _saliente()  # OPT-P0-V1 timers duermen
            self.current_frame.grid_forget()
        self.current_frame = frame
        self._sincronizar_tarjeta_genesis(ai_name)  # RECUPERACION-TARJETAS-GENESIS-V2
        _entrante = getattr(frame, 'activar_opt', None)
        if _entrante is not None:
            _entrante()
        if ai_name not in ("settings", "extras"):
            self._ultimo_ai = ai_name
        frame.grid(row=0, column=0, sticky="nsew")
        self.update_footer(ai_name)

    # PIE-GENESIS-V1 pie fijo frase/tip con fundido. La guardia
    # manda en LED/marco/etiqueta; el mensaje alterna frase de
    # la guardia y tip. Sin sector ni turno: ya estan en el dock.
    @staticmethod
    def _pie_codigo(ia):
        return {"PrimeNodeX": "PNX", "XentinelX": "XNX",
                "CypherX": "CPX"}.get(ia, "PNX")

    def _pie_aplicar_guardia(self):
        """LED/marco/etiqueta al color de la guardia actual.
        Devuelve True si la guardia cambio."""
        _nombre, ia, color = _turno_actual()
        cambio = ia != getattr(self, "_pie_guardia", None)
        self._pie_guardia = ia
        self._pie_color = color
        self._nombre_turno, self._ia_turno = _nombre, ia
        try:
            self.footer.configure(border_color=color)
            self.footer_dot.configure(text_color=color)
            self.footer_guardia.configure(
                text=f"{self._pie_codigo(ia)} EN GUARDIA",
                text_color=color)
            self.footer_tip_btn.configure(
                border_color=color, text_color=color)
        except Exception:
            pass
        return cambio

    def _pie_texto(self, tipo):
        guardia = getattr(self, "_pie_guardia", "PrimeNodeX")
        texto = ""
        for _intento in range(3):
            try:
                if tipo == "tip":
                    texto = str(get_random_tip() or "").strip()
                elif PhraseManager is not None:
                    frase = PhraseManager.get_random_phrase(guardia)
                    texto = str(frase or "").strip()
                    if texto == "...":
                        texto = ""
            except Exception:
                texto = ""
            if texto and texto != getattr(self, "_pie_ultimo", ""):
                break
        if not texto:
            texto = ("Protegiendo la manada con garras digitales."
                     if tipo == "frase" else
                     "El acceso root es un privilegio de emergencia, "
                     "no una rutina de trabajo.")
        self._pie_ultimo = texto
        texto = re.sub(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", "", texto).strip()
        if tipo == "tip":
            texto = "TIP · " + texto
        # Una linea: recorte segun ancho real de la barra.
        try:
            ancho = self.footer.winfo_width()
        except Exception:
            ancho = 0
        max_chars = max(60, (ancho - 250) // 6) if ancho > 400 else 120
        if len(texto) > max_chars:
            texto = texto[:max_chars - 1].rstrip() + "…"
        return texto

    def _pie_fundir(self, texto, paso=0):
        colores = ("#aaaaaa", "#888888", "#555555", "#2a2a2a",
                   "#050505", "#2a2a2a", "#555555", "#888888",
                   "#aaaaaa")
        if not self.winfo_exists():
            return
        if paso == 4:
            try:
                self.footer_label.configure(text=texto)
            except Exception:
                pass
        if paso >= len(colores):
            self._pie_fundido_after = None
            try:
                self.footer_label.configure(text_color="#aaaaaa")
            except Exception:
                pass
            return
        try:
            self.footer_label.configure(text_color=colores[paso])
        except Exception:
            pass
        self._pie_fundido_after = self.after(
            45, lambda: self._pie_fundir(texto, paso + 1))

    def _pie_mostrar(self, tipo, fundido=True):
        self._pie_tipo = tipo
        texto = self._pie_texto(tipo)
        if getattr(self, "_pie_fundido_after", None) is not None:
            try:
                self.after_cancel(self._pie_fundido_after)
            except Exception:
                pass
            self._pie_fundido_after = None
        if fundido:
            self._pie_fundir(texto)
        else:
            try:
                self.footer_label.configure(
                    text=texto, text_color="#aaaaaa")
            except Exception:
                pass

    def _pie_programar(self, ms=9000):
        if getattr(self, "_pie_after", None) is not None:
            try:
                self.after_cancel(self._pie_after)
            except Exception:
                pass
        self._pie_after = self.after(ms, self._pie_rotar)

    def _pie_rotar(self):
        self._pie_after = None
        if not self.winfo_exists():
            return
        if getattr(self, "_pie_pausa", False):
            self._pie_programar(1500)
            return
        cambio = self._pie_aplicar_guardia()
        if cambio:
            tipo = "frase"
        else:
            tipo = "tip" if getattr(self, "_pie_tipo", "frase") == "frase" else "frase"
        self._pie_mostrar(tipo, fundido=True)
        self._pie_programar(9000)

    def _pie_pedir_tip(self):
        self._pie_aplicar_guardia()
        self._pie_mostrar("tip", fundido=True)
        self._pie_programar(9000)

    def _pie_hover(self, entrar):
        if entrar:
            if getattr(self, "_pie_hover_after", None) is not None:
                try:
                    self.after_cancel(self._pie_hover_after)
                except Exception:
                    pass
                self._pie_hover_after = None
            self._pie_pausa = True
        else:
            # Margen al cruzar entre hijos de la barra.
            self._pie_hover_after = self.after(
                250, lambda: setattr(self, "_pie_pausa", False))

    def update_footer(self, ai_name):
        """PIE-GENESIS-V1: la guardia manda, no la pantalla.
        Cambiar de sector no reinicia el mensaje; cambiar de
        guardia si (LED/marco/etiqueta/frase nuevos)."""
        self._current_footer_ai = ai_name
        if not hasattr(self, "footer_label"):
            return
        cambio = self._pie_aplicar_guardia()
        try:
            vacio = not str(self.footer_label.cget("text")).strip()
        except Exception:
            vacio = True
        if cambio or vacio:
            self._pie_mostrar("frase", fundido=not vacio)
        if getattr(self, "_pie_after", None) is None:
            self._pie_programar(9000)

    def _revisar_seguridad(self):
        if getattr(self, "_salida_confirmada", False):
            return
        """CPX Fase 1a: revisa TOR / Privoxy / UFW, solo avisa."""
        if not self.winfo_exists():
            return
        try:
            if revisar_seguridad_basica is not None and getattr(self, "asistente", None) is not None:
                for tipo, mensaje in revisar_seguridad_basica():
                    self.asistente.avisar(tipo, mensaje)
        except Exception:
            pass
        try:
            self.after(5 * 60 * 1000, self._revisar_seguridad)
        except Exception:
            pass

    def _revisar_onion(self):
        if getattr(self, "_salida_confirmada", False):
            return
        """Sensor .onion ligero en hilo; tarjeta CPX si dictamina."""
        if not self.winfo_exists():
            return
        try:
            self.after(5 * 60 * 1000, self._revisar_onion)
        except Exception:
            pass
        if getattr(self, "_vigilante_onion", None) is None:
            return
        if getattr(self, "_onion_en_curso", False):
            return
        self._onion_en_curso = True
        self._onion_resultado = None
        threading.Thread(target=self._hilo_onion, daemon=True).start()
        self.after(500, self._poll_onion)

    def _hilo_onion(self):
        try:
            self._onion_resultado = self._vigilante_onion.revisar()
        except Exception:
            self._onion_resultado = {"accion": "nada"}

    def _poll_onion(self):
        if not self.winfo_exists():
            return
        decision = getattr(self, "_onion_resultado", None)
        if decision is None:
            self.after(500, self._poll_onion)
            return
        self._onion_en_curso = False
        self._onion_resultado = None
        if decision.get("accion") == "tarjeta" and getattr(self, "asistente", None) is not None:
            # Cooldown y cambio de estado ya los decide el vigilante;
            # sin_cooldown para que una escalada no quede tapada.
            self.asistente.avisar(decision["tipo"], decision["mensaje"],
                                  ia="cpx", sin_cooldown=True)

    def probar_asistente_pnx(self):
        """Prueba manual de Fase 1: aviso de PNX, error de script.
        Llámalo desde la consola o desde un módulo cuando un script falle.
        En Fase 2, 'Preguntar' abrirá el chat con este contexto."""
        if getattr(self, "asistente", None) is not None:
            self.asistente.avisar(
                "script_error",
                "Eso falló, pero no es el fin del mundo. Te armo el plan.")

    # -- Salida con confirmación (KERNEL v3.5) ---------------------------
    # SALIR ya no sale automático: confirma dentro de la misma ventana,
    # avisa si hay análisis/proceso activo y al confirmar limpia solo
    # los procesos hijos propios registrados antes de cerrar sesión.
    def _procesos_activos_salida(self):
        nombres = []
        try:
            from core.sistema import procesos_scs as _procesos
            nombres += [d["nombre"] for d in _procesos.activos()]
        except Exception:
            _procesos = None
        # Procesos visibles en frames (p. ej. lanzados antes de v3.5):
        # se registran para que la limpieza los trate como propios.
        frames = [getattr(self, "current_frame", None)]
        frames += list(getattr(self, "ai_frames", {}).values())
        for frame in frames:
            if frame is None:
                continue
            for atributo in ("_proc_herramienta", "_proc", "proceso",
                             "_proceso"):
                proc = getattr(frame, atributo, None)
                try:
                    if proc is not None and proc.poll() is None:
                        nombre = getattr(frame, "_script_actual",
                                         "proceso de SCS")
                        if nombre not in nombres:
                            nombres.append(nombre)
                        if _procesos:
                            _procesos.registrar(proc, nombre, "frame")
                except Exception:
                    pass
        return nombres

    def _salir(self):
        if getattr(self, "_confirmacion_salida", None) is not None:
            return
        activos = self._procesos_activos_salida()
        if activos:
            detalle = (
                "Hay procesos activos de SCS: " + ", ".join(activos[:6])
                + (f" y {len(activos) - 6} más" if len(activos) > 6 else "")
                + ".\nSi sales ahora, el análisis o proceso en curso "
                  "se interrumpirá y SCS cerrará sus procesos hijos.")
        else:
            detalle = (
                "No se detectan procesos activos de SCS. Si hay un "
                "análisis en curso no registrado, también se "
                "interrumpirá al cerrar.")
        fondo = ctk.CTkFrame(self, fg_color="#000000")
        fondo.place(relx=0, rely=0, relwidth=1, relheight=1)
        tarjeta = ctk.CTkFrame(fondo, fg_color="#111111", corner_radius=10,
                               border_width=2, border_color=ROJO)
        tarjeta.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(tarjeta, text="¿Salir de SCS?",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color=ROJO).pack(padx=28, pady=(20, 6))
        self._lbl_confirmacion_salida = ctk.CTkLabel(
            tarjeta, text=detalle, justify="left", wraplength=520,
            text_color="#dddddd")
        self._lbl_confirmacion_salida.pack(padx=28, pady=(0, 16))
        fila = ctk.CTkFrame(tarjeta, fg_color="transparent")
        fila.pack(padx=28, pady=(0, 20))
        self._btn_cancelar_salida = ctk.CTkButton(
            fila, text="Cancelar", width=180, fg_color="transparent",
            border_width=1, border_color="gray",
            command=self._cancelar_salida)
        self._btn_cancelar_salida.pack(side="left", padx=(0, 12))
        self._btn_confirmar_salida = ctk.CTkButton(
            fila, text="Salir y limpiar", width=180,
            fg_color="#b91c1c", hover_color="#dc2626", text_color="white",
            font=ctk.CTkFont(weight="bold"),
            command=self._confirmar_salida)
        self._btn_confirmar_salida.pack(side="left")
        self._confirmacion_salida = fondo
        fondo.lift()
        try:
            self._btn_cancelar_salida.focus_set()
            fondo.bind("<Escape>", lambda _e=None: self._cancelar_salida())
        except Exception:
            pass

    def _cancelar_salida(self):
        fondo = getattr(self, "_confirmacion_salida", None)
        self._confirmacion_salida = None
        try:
            from core.registro import registro_eventos as _reg
            _reg.sistema("salida_cancelada", resultado="cancelado",
                         detalle="confirmación de salida cancelada")
        except Exception:
            pass
        try:
            if fondo is not None:
                fondo.destroy()
        except Exception:
            pass

    def _confirmar_salida(self):
        if getattr(self, "_saliendo", False):
            return
        self._saliendo = True
        self._salida_confirmada = True
        self._vigilante_onion = None
        try:
            self._btn_cancelar_salida.configure(state="disabled")
            self._btn_confirmar_salida.configure(state="disabled")
            self._lbl_confirmacion_salida.configure(
                text="Limpiando procesos hijos de SCS…")
        except Exception:
            pass
        def hilo():
            reporte = {}
            try:
                from core.sistema import procesos_scs as _procesos
                reporte = _procesos.limpiar(timeout=3.0)
            except Exception:
                reporte = {"error": "limpieza no validada"}
            try:
                self.after(0, lambda: self._cerrar_tras_limpieza(reporte))
            except Exception:
                pass
        threading.Thread(target=hilo, daemon=True).start()

    def _cerrar_tras_limpieza(self, reporte):
        _sonido_evento("salir")
        detalle = "; ".join(
            f"{clave}={len(valor)}" if isinstance(valor, list)
            else f"{clave}={valor}"
            for clave, valor in (reporte or {}).items()) or "sin procesos"
        try:
            from core.registro import registro_eventos as _reg
            _reg.sistema("cierre_scs", detalle=detalle)
        except Exception:
            pass
        try:
            from core import sesion as _sesion
            _sesion.cerrar()  # registra accesos/logout con el usuario
        except Exception:
            pass
        self._ejecutar_salida_original()

    def _ejecutar_salida_original(self):
        # Vuelve al login si la app lo permite, si no cierra la ventana.
        try:
            if getattr(self, "asistente", None) is not None:
                self.asistente.detener()
        except Exception:
            pass
        if callable(self.on_logout):
            try:
                self.on_logout()
                return
            except Exception:
                pass
        if callable(self.on_exit):
            try:
                self.on_exit()
                return
            except Exception:
                pass
        app = self.winfo_toplevel()
        for nombre in ("on_logout", "show_login"):
            metodo = getattr(app, nombre, None)
            if callable(metodo):
                try:
                    metodo()
                    return
                except Exception:
                    pass
        if callable(self.show_frame_callback):
            try:
                self.show_frame_callback("login")
                return
            except Exception:
                pass
        try:
            app.destroy()
        except Exception:
            pass
