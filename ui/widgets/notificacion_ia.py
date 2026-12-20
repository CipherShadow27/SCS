# ui/widgets/notificacion_ia.py — Asistente Trinity, notificación PNX primero
#
# Copia este archivo a ui/widgets/notificacion_ia.py en el repo SCS.
# No abre popup ni ventana nueva: es una tarjeta dentro de la misma
# ventana, abajo a la derecha, sobre el área principal, nunca sobre
# el sidebar ni el dock.
#
# Fase 1, como acordó el usuario el 2026-12-06:
#   1. Extras (ya armado en extras.py)
#   2. Asistente empezando por PrimeNodeX (PNX) — la más presente,
#      quien educa y está en contacto directo con el usuario final
#   3. Luego XentinelX (CPU/RAM) y CypherX (seguridad)
#   4. Ya con el esqueleto bien definido, los scripts reales
#
# Reglas de la estructura (asistente_trinity_estructura.md):
#   - Tarjeta ~320x90, imagen de la IA (48px, la misma del login),
#     nombre en su color + una línea corta
#   - Botones "Preguntar" (abre el chat, Fase 2) y "✕" (descartar)
#   - Se va sola a los ~8 s si no la tocas, nunca roba el foco
#   - Una a la vez, las demás esperan en cola; cooldown 5 min
#     por tipo de aviso, para no spamear
#   - Sin sonido. Sin LLM todavía: los mensajes de Fase 1 son
#     plantillas en el tono de cada IA, para no cargar el Core2Quad
#     ni mandar nada a la nube. El chat con LLM es Fase 2.
#
# Uso rápido (en dashboard_frame.py, después de crear Génesis):
#
#   from ui.widgets.notificacion_ia import AsistenteTrinity
#
#   self.asistente = AsistenteTrinity(self.main_area)
#   self.asistente.avisar("script_error",
#       "El script terminó con error. Reviso qué pasó y te digo el plan.")
#
# Y al salir de la pantalla:
#   self.asistente.detener()

import random
import time
from pathlib import Path

import customtkinter as ctk
try:
    from core.sonido_ia import sonar as _sonar_ia
except Exception:
    _sonar_ia = None

# Colores y tonos acordados 2026-12-05.
# PNX ~0.8: rebelde, directo, irónico, siempre deja un plan.
# XNX ~0.7: coqueta/geek, datos primero.
# CPX ~0.2: fría, militar, corta, casi un reporte.
# Nota: los arquetipos de referencia son solo internos, no se muestran en la UI ni en los prompts, para evitar derechos de autor.
IAS = {
    "pnx": {"nombre": "PrimeNodeX", "color": "#00ff00",
            "imagen": "main_pnx.png", "tono": "pnx"},
    "xnx": {"nombre": "XentinelX", "color": "#c86bff",
            "imagen": "main_xnx.png", "tono": "xnx"},
    "cpx": {"nombre": "CypherX", "color": "#ff3b30",
            "imagen": "main_cpx.png", "tono": "cpx"},
}

# Quién responde, según la acción (estructura §4).
# PNX primero: error de script, duda general, educación, guía.
# XNX: CPU/RAM, red. CPX: firewall/TOR, riesgo alto.
EVENTO_IA = {
    "script_error": "pnx",
    "guia": "pnx",
    "duda": "pnx",
    "turno": "pnx",  # se cambia por la IA de guardia en el dashboard
    "cpu_alto": "xnx",
    "ram_alta": "xnx",
    "red": "xnx",
    "seguridad": "cpx",
}

# Plantillas de Fase 1, sin LLM. Una línea corta, en el tono de cada IA.
MENSAJES = {
    "pnx": [
        "Eso falló, pero no es el fin del mundo. Te armo el plan.",
        "Tranquilo, ya vi qué pasó. Te explico y seguimos.",
        "No te dejo sin plan. Mira esto y lo arreglamos.",
    ],
    "xnx": [
        "Ojo, la RAM está subiendo. Te vigilo, no te preocupes~",
        "CPU alto desde hace rato. ¿Cerramos algo que pese?",
        "Veo algo raro en la red. Lo reviso por ti.",
    ],
    "cpx": [
        "RIESGO DETECTADO. Contención iniciada. Reporte en camino.",
        "Puerto no autorizado. Acción inmediata, sin esperar.",
        "Fuga de información. Corto la salida y te aviso.",
    ],
}

COOLDOWN_SEG = 5 * 60  # 5 min por tipo de aviso
DURACION_MS = 8000     # se va sola a los 8 s


def _raiz():
    for base in [Path(__file__).resolve().parents[2], Path.cwd()]:
        if (base / "main.py").is_file():
            return base
    return Path.cwd()


def _foto_ia(clave, tam=48):
    """Imagen 48px de la IA, la misma del login. Si falta, None."""
    try:
        from PIL import Image
        raiz = _raiz()
        for ruta in [
            raiz / "assets" / "images" / "trinityox" / clave / IAS[clave]["imagen"],
            raiz / "assets" / "images" / "trinityox" / clave / f"wolf_{clave}.png",
        ]:
            if ruta.is_file():
                img = Image.open(ruta).resize((tam, tam), Image.LANCZOS)
                return ctk.CTkImage(light_image=img, dark_image=img, size=(tam, tam))
    except Exception:
        pass
    return None


class AsistenteTrinity:
    """Cola de notificaciones no invasivas, una a la vez."""

    def __init__(self, master):
        self.master = master
        self._cola = []
        self._activa = None
        self._ultimo_aviso = {}  # tipo -> timestamp
        self._vivo = True
        self._after_id = None
        # Callback para Fase 2 (chat). Por ahora None: "Preguntar"
        # solo deja un mensaje en la tarjeta, no abre nada todavía.
        self.al_preguntar = None

    # -- API pública -----------------------------------------------------
    def avisar(self, tipo, mensaje=None, ia=None, accion=None, sin_cooldown=False):
        """Encola un aviso. `tipo` es la clave de cooldown
        (script_error, cpu_alto, ram_alta, turno, guia...).
        Si no das `mensaje`, usa una plantilla en el tono de la IA.
        Devuelve False si está en cooldown y no se muestra."""
        if not self._vivo:
            return False
        ahora = time.time()
        if not sin_cooldown and ahora - self._ultimo_aviso.get(tipo, 0) < COOLDOWN_SEG:
            return False
        self._ultimo_aviso[tipo] = ahora
        clave = ia or EVENTO_IA.get(tipo, "pnx")
        texto = mensaje or random.choice(MENSAJES[clave])
        self._cola.append((clave, texto, tipo, accion))
        if self._activa is None:
            self._mostrar_siguiente()
        return True

    def detener(self):
        """Para la cola. Llamarlo al salir de la pantalla."""
        self._vivo = False
        if self._after_id is not None:
            try:
                self.master.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None
        if self._activa is not None:
            try:
                self._activa.destroy()
            except Exception:
                pass
            self._activa = None
        self._cola.clear()

    # -- Internos --------------------------------------------------------
    @staticmethod
    def _altura_tarjeta(texto, con_accion=False):
        """Altura dinamica segun lineas envueltas; logica pura probada."""
        import textwrap
        lineas=[]
        for parrafo in str(texto or "").splitlines() or [""]:
            lineas.extend(textwrap.wrap(parrafo, width=34) or [""])
        alto_texto=max(1,len(lineas))*15
        return max(96, 34+alto_texto+38)

    def _mostrar_siguiente(self):
        if not self._vivo or not self._cola:
            self._activa = None
            return
        clave, texto, _tipo, accion = self._cola.pop(0)
        info = IAS[clave]
        ancho = 348
        alto = self._altura_tarjeta(texto, accion is not None)
        tarjeta = ctk.CTkFrame(
            self.master, width=ancho, height=alto, fg_color="#111111",
            corner_radius=8, border_width=1, border_color=info["color"],
        )
        tarjeta.place(relx=1.0, rely=1.0, x=-12, y=-48, anchor="se")
        tarjeta.pack_propagate(False)
        try: tarjeta.lift()
        except Exception: pass
        if _sonar_ia is not None:
            try: _sonar_ia("alerta_cpx" if _tipo == "seguridad" else clave)
            except Exception: pass
        foto = _foto_ia(clave)
        if foto is not None:
            ctk.CTkLabel(tarjeta, text="", image=foto).place(x=8, y=max(8,(alto-48)//2))
        else:
            ctk.CTkLabel(tarjeta, text="●", font=ctk.CTkFont(size=28),
                         text_color=info["color"]).place(x=16, y=max(8,(alto-36)//2))
        ctk.CTkLabel(tarjeta, text=info["nombre"],
                     font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=info["color"]).place(x=64, y=8)
        ctk.CTkLabel(tarjeta, text=texto, font=ctk.CTkFont(size=11),
                     text_color="white", wraplength=252, justify="left",
                     anchor="nw").place(x=64, y=28)
        y_botones = alto - 34
        if accion is not None:
            etiqueta, callback = accion
            ctk.CTkButton(tarjeta, text=etiqueta, width=112, height=24,
                fg_color=info["color"], text_color="black",
                font=ctk.CTkFont(size=11, weight="bold"),
                command=lambda: self._ejecutar_accion(tarjeta, callback)).place(x=64, y=y_botones)
            ctk.CTkButton(tarjeta, text="Preguntar", width=96, height=24,
                fg_color="transparent", border_width=1,
                border_color=info["color"], text_color=info["color"],
                font=ctk.CTkFont(size=11, weight="bold"),
                command=lambda: self._preguntar(tarjeta, clave, texto)).place(x=184, y=y_botones)
        else:
            ctk.CTkButton(tarjeta, text="Preguntar", width=96, height=24,
                fg_color=info["color"], text_color="black",
                font=ctk.CTkFont(size=11, weight="bold"),
                command=lambda: self._preguntar(tarjeta, clave, texto)).place(x=64, y=y_botones)
        ctk.CTkButton(tarjeta, text="✕", width=28, height=24,
            fg_color="transparent", border_width=1,
            border_color=info["color"], text_color=info["color"],
            command=lambda: self._cerrar(tarjeta)).place(x=ancho-36, y=6)
        self._activa = tarjeta
        duracion = DURACION_MS + max(0, alto-96)*35
        self._after_id = self.master.after(duracion, lambda: self._cerrar(tarjeta))

    def _cerrar(self, tarjeta):
        if self._activa is tarjeta:
            self._activa = None
        try:
            tarjeta.destroy()
        except Exception:
            pass
        if self._vivo:
            # La siguiente, si hay cola, sin apilar.
            self.master.after(300, self._mostrar_siguiente)

    def _ejecutar_accion(self, tarjeta, callback):
        self._cerrar(tarjeta)
        try:
            callback()
        except Exception:
            pass

    def _preguntar(self, tarjeta, clave, texto):
        # Fase 2: aquí se abrirá el chat con el contexto pre-cargado.
        # Fase 1: deja constancia y cierra, sin abrir nada todavía.
        if callable(self.al_preguntar):
            self.al_preguntar(clave, texto)
        self._cerrar(tarjeta)
