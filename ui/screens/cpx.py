# CORRECCIONES-PERSONALIDAD-IA-V5 pantalla con personalidad
# XNX-CPX-4-SECCIONES-V1 pantalla CypherX 4 secciones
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

import os
import queue
import subprocess
import threading
import tkinter as tk
from datetime import datetime
from pathlib import Path

try:
    from core.registro.scripts_fase1 import scripts_para as _scripts_fase1
    from core.registro.scripts_fase1 import TIMEOUT_SEG as _TIMEOUT_SEG
    _FALLA_REGISTRO = None
except Exception as _err_registro:  # sin core/ en el path, o archivo ausente
    _scripts_fase1 = None
    _TIMEOUT_SEG = 120
    _FALLA_REGISTRO = _err_registro

try:
    from core.sistema.ejecutar_root import comando_pkexec as _comando_pkexec
    from core.sistema.ejecutar_root import mensaje_codigo_pkexec as _mensaje_pkexec
    from core.sistema.ejecutar_root import pkexec_disponible as _pkexec_disponible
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

        # XNX-CPX-4-SECCIONES-V1 rejilla fija, ninguna zona desaparece.
        for _c, _w in enumerate((29, 15, 21, 35)):
            self.grid_columnconfigure(_c, weight=_w, uniform='ia4')
        self.grid_rowconfigure(2, weight=46, uniform='ia4r')
        self.grid_rowconfigure(4, weight=38, uniform='ia4r')

        # Encabezado centrado, como en Génesis: imagen, nombre,
        # rol, y chips de script / canal / estado.
        encabezado = ctk.CTkFrame(self, fg_color="transparent")
        encabezado.grid(row=0, column=0, columnspan=4, sticky="ew", padx=16, pady=(6, 0))
        self._foto_main = None
        lbl_img = ctk.CTkLabel(encabezado, text="●", font=ctk.CTkFont(size=32, weight="bold"), text_color="#ff6b60")
        lbl_img.pack()
        if Image is not None:
            for base in [Path(__file__).resolve().parents[2], Path.cwd()]:
                ruta_img = base / "assets/images/trinityox/cpx/main_cpx.png"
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
            encabezado, text="CypherX  [CPX]",
            font=ctk.CTkFont(size=22, weight="bold"), text_color="#ff6b60",
        ).pack()
        ctk.CTkLabel(
            encabezado, text="Defensa / seguridad  ·  Protegiendo la manada con garras digitales",
            font=ctk.CTkFont(size=13), text_color="gray",
        ).pack()
        fila_chips = ctk.CTkFrame(encabezado, fg_color="transparent")
        fila_chips.pack(pady=(6, 2))
        ctk.CTkLabel(
            fila_chips, text="MODO: Lectura + root",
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
        barra_term.grid(row=1, column=0, columnspan=2, sticky="ew", padx=(16, 6), pady=(2, 4))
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
        self.lbl_reloj.place(relx=0.5, rely=0.5, anchor="center")
        self.after(200, self._actualizar_reloj)

        self.terminal = ctk.CTkTextbox(
            self, font=("JetBrains Mono", 13),
            fg_color="black", text_color="#ff6b60",
            border_width=1, border_color="#ff0000",
        )
        self.terminal.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=(16, 6))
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
        self.canvas_pulso.grid(row=3, column=0, columnspan=2, sticky="ew", padx=(16, 6), pady=(4, 0))
        self.after(200, self._animar_pulso)

        # XNX-CPX-4-SECCIONES-V1 zona 4 acciones, pestana Root separada.
        self.zona_acciones = ctk.CTkFrame(self, fg_color="transparent")
        self.zona_acciones.grid(row=4, column=3, sticky="nsew", padx=(6, 16), pady=(8, 10))
        ctk.CTkLabel(self.zona_acciones, text="⬢ PANEL // CONTROL ⬢",
            font=ctk.CTkFont(size=13, weight="bold"), text_color="#ff6b60").pack(anchor="w", pady=(0, 4))
        self._tabs_acciones = ctk.CTkTabview(self.zona_acciones, fg_color="transparent")
        self._tabs_acciones.pack(fill="both", expand=True)
        self._tab_acciones = self._tabs_acciones.add("Acciones")
        self._tab_revisiones = self._tabs_acciones.add("Revisiones")
        self._tab_root = self._tabs_acciones.add("Root")
        self._tab_root_scroll = ctk.CTkScrollableFrame(self._tab_root, fg_color="transparent")
        self._tab_root_scroll.pack(fill="both", expand=True)
        # CPX-ACCIONES-SCROLL-V1 Acciones con desplazamiento: ningun boton cortado.
        self._tab_acciones_scroll = ctk.CTkScrollableFrame(
            self._tab_acciones, fg_color="transparent")
        self._tab_acciones_scroll.pack(fill="both", expand=True)
        fila = ctk.CTkFrame(self._tab_acciones_scroll, fg_color="transparent")
        fila.pack(fill="x", expand=True)

        self.boton = ctk.CTkButton(
            fila,
            text="▶  Inicializar ECM" if _permiso("modules.run")
            else "Requiere RUNNER",
            fg_color=self.color, text_color="black",
            font=ctk.CTkFont(size=13, weight="bold"),
            state="normal" if _permiso("modules.run") else "disabled",
            command=self.ejecutar,
        )
        self.boton.pack(fill="x", pady=3)

        ctk.CTkButton(
            fila, text="Limpiar terminal", fg_color="transparent",
            border_width=1, border_color=self.color, command=self.limpiar,
        ).pack(fill="x", pady=3)

        # Modos de lectura del único script de CypherX.
        # Inicializar corre estado, como "Activar Protocolo BSL".
        self.botones_modo = []
        for etiqueta, modo in [("Análisis", "analyze")]:
            b = ctk.CTkButton(
                fila, text=etiqueta, fg_color="transparent",
                border_width=1, border_color=self.color,
                state="normal" if _permiso("modules.run") else "disabled",
                command=lambda m=modo: self.ejecutar(modo=m),
            )
            b.pack(fill="x", pady=3)
            self.botones_modo.append(b)

        self.botones_trinity = []
        for _etiqueta, _bundle in [("Auditoría CPX", "cpx_audit"), ("Malware", "cpx_malware")]:
            _b = ctk.CTkButton(
                fila, text=_etiqueta if _permiso("modules.run") else _etiqueta + " · Requiere RUNNER",
                fg_color="transparent", border_width=1, border_color=self.color,
                state="normal" if _permiso("modules.run") else "disabled",
                command=lambda b=_bundle: self.ejecutar_auditoria_trinity(b))
            _b.pack(fill="x", pady=3); self.botones_trinity.append(_b)
        self.estado = ctk.CTkLabel(fila, text="En espera", text_color="gray")
        self.estado.pack(fill="x", pady=(6, 2))

        # Acciones con root: primero confirmación en esta misma
        # pantalla, luego pkexec pide la contraseña en su ventana.
        fila_acc = ctk.CTkFrame(self._tab_root_scroll, fg_color="transparent")
        fila_acc.pack(fill="x")
        ctk.CTkLabel(
            fila_acc, text="Root · solo FIXER · confirmacion + pkexec",
            font=ctk.CTkFont(family="JetBrains Mono", size=11),
            text_color="#ff6b60",
        ).pack(anchor="w", pady=(0, 6))
        self.botones_accion = []
        for modo, (etiqueta, _desc) in self.MODOS_ACCION.items():
            b = ctk.CTkButton(
                fila_acc, text=etiqueta, width=240, fg_color="transparent",
                border_width=1, border_color=self.color,
                state="normal" if _permiso("scripts.root") else "disabled",
                command=lambda m=modo: self.pedir_confirmacion(m),
            )
            b.pack(fill="x", pady=3)
            self.botones_accion.append(b)

        # Panel de confirmación dentro de la misma ventana.
        self._modo_pendiente = None
        self.panel_confirm = ctk.CTkFrame(
            self._tab_root_scroll, fg_color="#1a0505", border_width=1, border_color="#ff0000")
        self.panel_confirm.pack(fill="x", pady=(8, 0))
        self.lbl_confirm = ctk.CTkLabel(
            self.panel_confirm, text="", justify="left", wraplength=260,
            text_color="#ffb3ab")
        self.lbl_confirm.pack(anchor="w", padx=12, pady=10)
        ctk.CTkButton(
            self.panel_confirm, text="Cancelar", fg_color="transparent",
            border_width=1, border_color="gray", command=self.cancelar_accion,
        ).pack(fill="x", padx=8, pady=4)
        ctk.CTkButton(
            self.panel_confirm, text="Confirmar y pedir root",
            fg_color=self.color, text_color="black",
            font=ctk.CTkFont(weight="bold"), command=self.confirmar_accion,
        ).pack(fill="x", padx=8, pady=4)
        self.panel_confirm.pack_forget()
        if not _permiso("scripts.root"):
            ctk.CTkLabel(
                self._tab_root_scroll, text="Acciones root: Requiere FIXER",
                font=ctk.CTkFont(family="JetBrains Mono", size=11),
                text_color="gray", wraplength=260, justify="left").pack(anchor="w", pady=(6, 0))


        # XNX-CPX-4-SECCIONES-V1 plan zona 2, chat Deck zona 3, catalogo sin duplicados.
        self.botones_catalogo=[]; self._ultimo_evento_colectivo=None
        from ui.widgets.ia.ia_4_secciones import IAPlanPanel, IADeckChat
        self.panel_plan=IAPlanPanel(self,nombre="CypherX",color="#ff6b60",
            on_plan=self.pedir_plan_pnx,
            on_explicar=lambda paso=None: self._explicar_plan_pnx(paso),
            on_accion=lambda accion: self._accion_plan_pnx_flotante(accion))
        self.panel_plan.grid(row=2,column=2,columnspan=2,rowspan=2,sticky="nsew",padx=(6,16))
        self.boton_plan_pnx=self.panel_plan.boton_plan
        self.chat_deck=IADeckChat(self,ia="cpx",nombre="CypherX",
            deck="CypherX-Deck",color="#ff6b60")
        self.chat_deck.grid(row=4,column=0,columnspan=3,sticky="nsew",padx=(16,6),pady=(8,10))
        ctk.CTkButton(fila,text="Historial",fg_color="transparent",
            border_width=1,border_color=self.color,
            command=self.abrir_chat_deck).pack(fill="x",pady=3)
        _rev=ctk.CTkScrollableFrame(self._tab_revisiones,fg_color="transparent")
        _rev.pack(fill="both",expand=True)
        ctk.CTkLabel(self._tab_root_scroll,text="Root solo FIXER: confirmacion en pantalla y pkexec pide la contrasena. SCS nunca la ve.",
            font=ctk.CTkFont(size=11),text_color="gray",wraplength=260,
            justify="left").pack(anchor="w",pady=(0,6))
        try:
            from TrinityOX.pnx.core.pnx_bridge import catalogo as _catalogo_colectivo
            _entradas=_catalogo_colectivo("cpx")
        except Exception:
            _entradas=[]
        for _e in _entradas:
            if _e[0] in ('cpx_estado', 'cpx_malware'): continue
            _perm=_e[6]; _ok=_permiso(_perm)
            _req="FIXER" if _perm=="scripts.root" else "GHOST" if _perm=="lab.execute" else "RUNNER"
            _padre=self._tab_root_scroll if _perm in ("lab.execute","scripts.root") else _rev
            _b=ctk.CTkButton(_padre,text=(_e[2]+"\n"+_e[3]) if _ok else (_e[2]+"\nRequiere "+_req),
                width=240,height=42,fg_color="transparent",border_width=1,
                border_color=self.color,font=ctk.CTkFont(size=10),
                state="normal" if _ok else "disabled",
                command=lambda k=_e[0]: self.ejecutar_catalogo(k))
            _b.pack(fill="x",pady=2); self.botones_catalogo.append(_b)
        # CARGA-CERBERUS-V1 si el overlay ya pinto el
        # historial, no repintar al mostrar la pantalla.
        self.after(300, lambda: None if getattr(
            self, "_deck_carga_cerberus", False)
            else self.abrir_chat_deck())
        # DIAG-PANEL-CHAT-V1 panel antes de mostrar la
        # pantalla: after(700) quedaba detras del pintado
        # del historial (after 300) y se veia a medias
        # varios segundos. Directo = sin destello.
        try:
            self._panel_control_personalidad()
        except Exception:
            self.after(700, self._panel_control_personalidad)
        self.after(100, self._revisar_cola)

    def _accion_plan_pnx_flotante(self, accion):
        # PLAN-FLOTANTE-PNX-V2 Confirmar hecho en CypherX: PrimeNodeX
        # acusa recibo en su flotante, como en su pantalla. El
        # Deck fijo de CypherX no se abre ni se mezcla.
        if accion != "paso_hecho":
            return
        panel = getattr(self, "panel_plan", None)
        chk = getattr(panel, "checklist", None)
        if chk is None or not getattr(chk, "pasos", None):
            return
        indice = getattr(chk, "indice", 0)
        if indice < 1:
            return
        hecho = chk.pasos[indice - 1]
        num = hecho.get("paso", indice) \
            if isinstance(hecho, dict) else indice
        siguiente = chk.actual()
        if siguiente is None:
            texto = ("Recibido. Paso %s confirmado. "
                     "Todo en orden: plan completado." % num)
            contexto = ("Plan Guiado PrimeNodeX completado: "
                        "todo en orden, no repitas ningun paso "
                        "ya hecho (desde la pantalla de CypherX).")
        else:
            num_sig = siguiente.get("paso", indice + 1) \
                if isinstance(siguiente, dict) else indice + 1
            titulo = ""
            cuerpo = ""
            if isinstance(siguiente, dict):
                titulo = str(siguiente.get("titulo", "")).strip()
                cuerpo = str(siguiente.get("texto", "")).strip()
            texto = ("Recibido. Paso %s confirmado. "
                     "Seguimos con el paso %s%s." % (
                         num, num_sig,
                         (": " + titulo.rstrip(".")) if titulo else ""))
            contexto = ("Plan Guiado PrimeNodeX · Paso %s%s. %s "
                        "(desde la pantalla de CypherX)" % (
                            num_sig,
                            (": " + titulo) if titulo else "",
                            cuerpo))
        contexto = contexto.strip()[:800]
        clave_acuse = (id(chk.pasos), indice, texto)
        if getattr(self, "_ultimo_acuse_flotante", None) == clave_acuse:
            return
        padre = getattr(self, "master", None)
        for _ in range(5):
            if padre is None:
                break
            acuse = getattr(padre, "acuse_chat_pnx_plan", None)
            if callable(acuse):
                try:
                    if acuse(texto, contexto, origen="cpx"):
                        self._ultimo_acuse_flotante = clave_acuse
                        return
                except Exception:
                    break
            padre = getattr(padre, "master", None)
        try:
            self.estado.configure(
                text="PrimeNodeX flotante no disponible; "
                     "tu Deck no se tocó",
                text_color="orange")
        except Exception:
            pass

    def _explicar_plan_pnx(self, paso=None):
        # PLAN-FLOTANTE-PNX-V1 Explicar en chat del Plan Guiado
        # abre el Deck flotante de PrimeNodeX con el contexto
        # del paso, como en Genesis. El Deck fijo de esta
        # pantalla es solo de CypherX: no se abre ni se mezcla.
        if not isinstance(paso, dict):
            panel = getattr(self, "panel_plan", None)
            chk = getattr(panel, "checklist", None)
            paso = chk.actual() if chk is not None else None
        if isinstance(paso, dict) and paso:
            numero = paso.get("paso", "?")
            titulo = str(paso.get("titulo", "")).strip()
            texto = str(paso.get("texto", "")).strip()
            contexto = "Plan Guiado PrimeNodeX · Paso %s%s. %s" % (
                numero, (": " + titulo) if titulo else "", texto)
        else:
            contexto = ("Plan Guiado PrimeNodeX: explica el paso "
                        "actual del plan.")
        contexto = (contexto.strip() +
                    " (desde la pantalla de CypherX)")[:800]
        # El flotante vive en el dashboard (main_area -> padre).
        padre = getattr(self, "master", None)
        for _ in range(5):
            if padre is None:
                break
            abrir = getattr(padre, "abrir_chat_pnx_plan", None)
            if callable(abrir):
                try:
                    if abrir(contexto, origen="cpx"):
                        return
                except Exception:
                    break
            padre = getattr(padre, "master", None)
        # Sin flotante no se abre el Deck fijo: mezclar el plan
        # de PNX en el historial de CypherX es justo lo que se evita.
        try:
            self.estado.configure(
                text="PrimeNodeX flotante no disponible; "
                     "tu Deck no se tocó",
                text_color="orange")
        except Exception:
            pass

    def abrir_chat_deck(self, contexto=""):
        # XNX-CPX-4-SECCIONES-V1 chat Deck con expediente redactado por IA.
        exp = None
        try:
            from core import sesion as _s
            usuario = None
            for fn in ("usuario", "usuario_actual", "username"):
                f = getattr(_s, fn, None)
                if callable(f) and f():
                    usuario = str(f()); break
            if usuario:
                from core.registro.expediente import Expediente
                exp = Expediente(usuario, "cpx", "chat_libre", "general")
        except Exception:
            exp = None
        if getattr(self, "chat_deck", None) is not None:
            self.chat_deck.abrir(exp, contexto)
            if exp is None:
                self.estado.configure(text="Sin sesion: chat sin expediente", text_color="orange")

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
        # XNX-CPX-4-SECCIONES-V1 pulso = CPU/RAM reales del script o sistema.
        if not self.winfo_exists():
            return
        try:
            from ui.widgets.ia.ia_4_secciones import recursos
            cpu_h, ram_h, cpu_s, ram_s = recursos()
            ejecutando = bool(getattr(self, "ejecutando", False)) or ram_h > 0
            cpu = cpu_h if ejecutando else cpu_s
            ram = min(ram_h / 4.0, 100.0) if ejecutando else ram_s
            if not hasattr(self, "_pulso_cpu"):
                self._pulso_cpu = [0.0] * 90
                self._pulso_ram = [0.0] * 90
            self._pulso_cpu.append(cpu); self._pulso_cpu.pop(0)
            self._pulso_ram.append(ram); self._pulso_ram.pop(0)
            w = max(self.canvas_pulso.winfo_width(), 200)
            h = max(self.canvas_pulso.winfo_height(), 24)
            self.canvas_pulso.delete("all")
            for serie, col in ((self._pulso_ram, "#ffb020"),
                               (self._pulso_cpu, self._pulso_color)):
                coords = []
                for i, valor in enumerate(serie):
                    coords.extend([i * w / (len(serie) - 1),
                                   h - 2 - (h - 18) * min(valor, 100.0) / 100.0])
                self.canvas_pulso.create_line(coords, fill=col, width=1)
            texto = ("CPU script %.0f%% · RAM %.0f MiB" % (cpu_h, ram_h)
                     if ejecutando else
                     "CPU %.0f%% · RAM %.0f%%" % (cpu_s, ram_s))
            _tid = self.canvas_pulso.create_text(
                w - 6, 1, anchor="ne", text=texto, fill="#e8e8e8",
                font=("JetBrains Mono", 9, "bold"))
            _bb = self.canvas_pulso.bbox(_tid)
            if _bb:
                _fondo = self.canvas_pulso.create_rectangle(
                    _bb[0] - 4, _bb[1] - 1, _bb[2] + 4, _bb[3] + 1,
                    fill="#0a0a0a", outline="#444444")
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
        for b in getattr(self, "botones_modo", []) + getattr(self, "botones_accion", []):
            b.configure(state="disabled")
        self.estado.configure(text="Ejecutando...", text_color="orange")
        self.lbl_chip_estado.configure(text="● EJECUTANDO…", text_color="orange")
        self._escribir("\n> Inicializando CypherX...\n")
        threading.Thread(target=self._hilo, args=(modo,), daemon=True).start()

    def pedir_confirmacion(self, modo):
        """Muestra el panel de confirmación. No ejecuta nada todavía."""
        if (self.ejecutando or _coord_ocupado(self) or modo not in self.MODOS_ACCION
                or not _permiso("scripts.root")):
            return
        etiqueta, descripcion = self.MODOS_ACCION[modo]
        self._modo_pendiente = modo
        self.lbl_confirm.configure(
            text=f"CypherX va a ejecutar: {etiqueta}.\n{descripcion}\n"
                 "Al confirmar, pkexec abrirá la ventana de contraseña.")
        self.panel_confirm.pack(fill="x", pady=(8, 0))
        self._escribir(f"\n> Acción pendiente de confirmación: {etiqueta}\n")

    def cancelar_accion(self):
        self._modo_pendiente = None
        self.panel_confirm.pack_forget()
        self._escribir("> Acción cancelada. No se ejecutó nada.\n")
        self.estado.configure(text="En espera", text_color="gray")

    def confirmar_accion(self):
        modo = self._modo_pendiente
        self._modo_pendiente = None
        self.panel_confirm.pack_forget()
        if modo is None or self.ejecutando or not _permiso("scripts.root"):
            return
        if not _pkexec_disponible():
            self._escribir("> [!!] pkexec no está instalado. Instala policykit-1.\n")
            self.estado.configure(text="Falta pkexec", text_color="red")
            return
        self.ejecutando = _coord_tomar(self)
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

    def pedir_plan_pnx(self):
        # PLAN-POR-PANTALLA-V3 solo hallazgos de CypherX en esta
        # pantalla, checklist estructurado y renumerado. La
        # herencia de otras IA llega en su fase, no ahora.
        # El Deck fijo sigue siendo solo de CypherX.
        datos = None
        try:
            from TrinityOX.pnx.core import pnx_bridge as _bus
            datos = _bus.plan_datos(ia="cpx")
        except Exception:
            datos = None
        if getattr(self, "panel_plan", None) is not None:
            if datos is not None:
                pasos = datos.get("checklist") or []
                self.panel_plan.mostrar_plan(
                    pasos, _bus.ultimos("cpx"),
                    ("Plan listo: solo hallazgos de CypherX, "
                     "paso a paso.") if pasos else
                    "Sin hallazgos de CypherX en esta sesion.",
                    datos=datos)
            else:
                self.panel_plan.mostrar_plan(
                    [{"texto": "PrimeNodeX contigo. Repite la "
                               "revision para armar el plan."}],
                    [], "NO VALIDADO: plan no disponible.")
        self.estado.configure(text="Plan PNX listo",
                              text_color="green")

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
        orden = ['Inicializar ECM', 'Análisis', 'Malware', 'Auditoría']
        inicializar = 'Inicializar ECM'
        alias = {'Inicializar CypherX': 'Inicializar ECM'}
        color = '#ff6b60'
        oscuro = '#3d1210'
        nombre = 'CypherX'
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
CPXFrame = CypherXFrame


def main():
    ctk.set_appearance_mode("dark")
    app = ctk.CTk()
    app.geometry("900x560")
    app.title("CypherX · SCS")
    CypherXFrame(app).pack(fill="both", expand=True)
    app.mainloop()


if __name__ == "__main__":
    main()
