# CONTADOR-TARJETAS-GENESIS-V1 sobre DESVANECIDO-TARJETAS-GENESIS-V1: +N de cola.
"""Asistente Trinity: UNA tarjeta en Génesis con desvanecido.

Sobre la recuperación v2 estable, restaura el fade in/out de
4 pasos interpolando los colores existentes (marco, textos y
botones) hacia el fondo. El frame se coloca una sola vez por
tarjeta; durante el fade solo se reconfiguran colores, sin
place()/lift() repetidos. Un solo timer total para fade y
vencimiento (estados entrando/visible/saliendo), sin feeder,
sin poll, sin sonido nativo y sin caché de imágenes: la foto
se carga al pintar y solo vive la de la tarjeta actual.

Contador +N junto a la ✕, visible solo con cola en
espera; se actualiza sin timers ni recolocar y forma
parte del fade.

API compatible con los llamadores del dashboard:
avisar(tipo, mensaje, ia=..., accion=("Ejecutar", callback),
sin_cooldown=True), al_preguntar(clave, texto), detener(),
establecer_visible(en_genesis), retirar/visible_de/en_cola y
programar_tarea/cancelar_tarea como no-op seguro (sin pila).
"""
import time
from pathlib import Path

import customtkinter as ctk

MARCA = "CONTADOR-TARJETAS-GENESIS-V1"

IAS = {
    "pnx": ("PrimeNodeX", "#00ff41"),
    "xnx": ("XentinelX", "#c86bff"),
    "cpx": ("CypherX", "#ff3131"),
}
EVENTO_IA = {
    "guardia": None, "guardia_genesis": None, "turno": None,
    "plan": "pnx", "plan_pnx_pendiente": "pnx",
    "salud": "pnx", "salud_manada": "pnx",
    "script_error": "pnx", "guia": "pnx", "duda": "pnx",
    "cpu_alto": "xnx", "ram_alta": "xnx", "red": "xnx",
    "red_vpn_on": "xnx", "red_vpn_off": "xnx",
    "restriccion_xnx": "xnx",
    "red_tor_on": "cpx", "red_tor_off": "pnx",
    "seguridad": "cpx",
}
MENSAJES = {
    "red_vpn_on": "VPN conectada. El túnel está cerrado; "
                  "nadie lee el tráfico en claro.",
    "red_vpn_off": "VPN desconectada. Superficie abierta: "
                   "cuidado con lo que transmites.",
    "red_tor_on": "Tor activado. Ruta onion bajo vigilancia.",
    "red_tor_off": "Tor desactivado. Volvemos a superficie.",
}
PLANTILLAS = {
    "pnx": "Estoy en guardia. Reviso el equipo y te dejo el plan.",
    "xnx": "Estoy en guardia. Vigilo la superficie y la red.",
    "cpx": "GUARDIA ACTIVA. Defensa en posición.",
}
COOLDOWN_SEG = 5 * 60
DURACION_MS = 8000
ANCHO = 348
ALTO = 118
FONDO = "#050505"
PASOS_ENTRADA = (0.25, 0.5, 0.75, 1.0)
PASOS_SALIDA = (0.75, 0.5, 0.25, 0.0)
PASO_MS = 45


def _raiz():
    for base in (Path(__file__).resolve().parents[2], Path.cwd()):
        if (base / "main.py").is_file():
            return base
    return Path.cwd()


def _rgb(color):
    if color == "white":
        color = "#ffffff"
    elif color == "black":
        color = "#000000"
    color = color.lstrip("#")
    return tuple(int(color[i:i + 2], 16) for i in (0, 2, 4))


def _mezclar(color, alfa):
    """Color existente atenuado hacia el fondo según alfa."""
    fondo = _rgb(FONDO)
    base = _rgb(color)
    salida = tuple(
        round(f + (b - f) * alfa) for f, b in zip(fondo, base))
    return "#%02x%02x%02x" % salida


class AsistenteTrinity:
    """Una tarjeta a la vez; las demás esperan en cola simple."""

    def __init__(self, master):
        self.master = master
        self.al_preguntar = None
        self._cola = []
        self._visible = None
        self._frame = None
        self._activa = None
        self._timer = None
        self._fase = None  # None | entrando | visible | saliendo
        self._paso = 0
        self._pintables = []  # (widget, {opcion: color pleno})
        self._contador = None
        self._contador_color = "#ffffff"
        self._alfa_actual = 1.0
        self._foto_actual = None
        self._ultimo = {}
        self._detenido = False
        self._en_genesis = True
        self._error_pintado = None

    # -- API pública -------------------------------------------------
    def avisar(self, tipo, mensaje=None, ia=None, accion=None,
               sin_cooldown=False, botones=None, duracion_ms=None,
               dedupe=None, grave=False, sonido=True,
               al_descartar=None):
        if self._detenido:
            return False
        clave = ia or EVENTO_IA.get(tipo) or "pnx"
        if clave not in IAS:
            clave = "pnx"
        texto = mensaje or MENSAJES.get(tipo) or PLANTILLAS[clave]
        ahora = time.monotonic()
        sello = dedupe or tipo
        if not sin_cooldown and not grave:
            if ahora - self._ultimo.get(sello, -1e9) < COOLDOWN_SEG:
                return False
        self._ultimo[sello] = ahora
        evento = {
            "tipo": tipo, "ia": clave, "texto": str(texto),
            "accion": accion, "botones": botones,
            "duracion_ms": DURACION_MS if duracion_ms is None
            else duracion_ms,
            "dedupe": sello, "al_descartar": al_descartar,
        }
        if self._visible and self._visible["dedupe"] == sello:
            # Actualización atómica de la visible, también si
            # estaba saliendo: se cancela la salida y entra el
            # contenido nuevo completo (texto, icono, botones).
            self._visible = evento
            if self._en_genesis:
                self._pintar_y_entrar()
            else:
                self._fase = None
            return True
        for i, e in enumerate(self._cola):
            if e["dedupe"] == sello:
                self._cola[i] = evento
                self._actualizar_contador()
                return True
        if grave:
            self._cola.insert(0, evento)
        else:
            self._cola.append(evento)
        self._actualizar_contador()
        if self._visible is None and self._en_genesis:
            self._mostrar_siguiente()
        return True

    def retirar(self, tipo=None, ia=None, dedupe=None):
        def coincide(e):
            return ((tipo is None or e["tipo"] == tipo)
                    and (ia is None or e["ia"] == ia)
                    and (dedupe is None or e["dedupe"] == dedupe))
        self._cola = [e for e in self._cola if not coincide(e)]
        self._actualizar_contador()
        if self._visible and coincide(self._visible):
            if self._en_genesis and self._frame is not None:
                self._iniciar_salida()
            else:
                self._visible = None
                self._fase = None
        return True

    def visible_de(self, ia):
        if self._visible and self._visible["ia"] == ia:
            return self._visible
        return None

    def en_cola(self, ia):
        return sum(1 for e in self._cola if e["ia"] == ia)

    def establecer_visible(self, en_genesis):
        """Fuera de Génesis: sin frame y sin timer, aunque la
        interrupción caiga en pleno fade. Al volver, la visible
        re-entra con fade o avanza la cola."""
        self._en_genesis = bool(en_genesis)
        if self._detenido:
            return
        if not self._en_genesis:
            self._cancelar_timer()
            self._destruir_frame()
            if self._fase == "saliendo":
                # El descarte ya estaba decidido: se finaliza
                # y no resucita al volver.
                self._visible = None
            self._fase = None
        elif self._visible is not None:
            self._pintar_y_entrar()
        elif self._cola:
            self._mostrar_siguiente()

    # Compatibilidad sin pila: nada se programa en segundo plano.
    def programar_tarea(self, clave, callback, demora_ms,
                        firma=None):
        return False

    def cancelar_tarea(self, clave=None):
        return False

    def detener(self, *_args):
        """SALIR/cierre: sin frame, sin cola, sin timer."""
        self._detenido = True
        self._cancelar_timer()
        self._cola = []
        self._visible = None
        self._fase = None
        self._destruir_frame()

    # -- máquina de estados: un solo timer ---------------------------
    def _programar(self, demora_ms, callback):
        self._cancelar_timer()
        try:
            self._timer = self.master.after(int(demora_ms), callback)
        except Exception:
            self._timer = None

    def _cancelar_timer(self):
        if self._timer is not None:
            try:
                self.master.after_cancel(self._timer)
            except Exception:
                pass
            self._timer = None

    def _pintar_y_entrar(self):
        """Pinta la visible y arranca el fade-in; si el pintado
        falla, descarta el evento y avanza sin dejar caja."""
        while self._visible is not None:
            if self._pintar_seguro():
                self._fase = "entrando"
                self._paso = 0
                self._aplicar_alfa(PASOS_ENTRADA[0])
                self._programar(PASO_MS, self._tick_entrada)
                return
            self._visible = self._cola.pop(0) if self._cola else None
        self._fase = None
        self._destruir_frame()

    def _tick_entrada(self):
        self._timer = None
        if self._detenido or not self._en_genesis \
                or self._frame is None or self._fase != "entrando":
            return
        self._paso += 1
        if self._paso < len(PASOS_ENTRADA):
            self._aplicar_alfa(PASOS_ENTRADA[self._paso])
            self._programar(PASO_MS, self._tick_entrada)
            return
        self._aplicar_alfa(1.0)
        self._fase = "visible"
        duracion = self._visible["duracion_ms"] if self._visible \
            else 0
        if duracion and duracion > 0:
            self._programar(duracion, self._vencer)

    def _vencer(self):
        self._timer = None
        self._iniciar_salida()

    def _iniciar_salida(self):
        if self._visible is None:
            return
        if self._detenido or not self._en_genesis \
                or self._frame is None:
            # Sin pantalla donde desvanecer: descarte directo.
            self._cancelar_timer()
            self._visible = None
            self._fase = None
            self._destruir_frame()
            if self._en_genesis and not self._detenido:
                self._mostrar_siguiente()
            return
        if self._fase == "saliendo":
            return
        self._fase = "saliendo"
        self._paso = 0
        self._programar(PASO_MS, self._tick_salida)

    def _tick_salida(self):
        self._timer = None
        if self._detenido or not self._en_genesis \
                or self._frame is None or self._fase != "saliendo":
            return
        alfa = PASOS_SALIDA[self._paso]
        self._paso += 1
        if alfa > 0:
            self._aplicar_alfa(alfa)
            self._programar(PASO_MS, self._tick_salida)
            return
        self._visible = None
        self._fase = None
        self._destruir_frame()
        self._mostrar_siguiente()

    def _mostrar_siguiente(self):
        if self._detenido or not self._en_genesis:
            return
        if self._visible is None and self._cola:
            self._visible = self._cola.pop(0)
        if self._visible is not None:
            self._pintar_y_entrar()

    def _aplicar_alfa(self, alfa):
        self._alfa_actual = alfa
        # Solo colores: sin place()/lift() durante el fade.
        for widget, colores in self._pintables:
            try:
                widget.configure(**{
                    opcion: _mezclar(color, alfa)
                    for opcion, color in colores.items()})
            except Exception:
                pass

    # -- pintado ------------------------------------------------------
    def _foto(self, clave):
        # Sin caché: se carga al pintar y solo vive la actual.
        try:
            from PIL import Image
            raiz = _raiz()
            rutas = [
                raiz / "assets" / "images" / "trinityox" / clave
                / ("main_%s.png" % clave),
                raiz / "assets" / "images" / "trinityox" / clave
                / ("wolf_%s.png" % clave),
                raiz / "assets" / ("main_%s.png" % clave),
            ]
            for ruta in rutas:
                if ruta.is_file():
                    with Image.open(ruta) as img:
                        copia = img.copy().resize((48, 48))
                    return ctk.CTkImage(light_image=copia,
                                        dark_image=copia,
                                        size=(48, 48))
        except Exception:
            pass
        return None

    def _pintar_seguro(self):
        """Pinta o no deja nada: nunca una caja vacía."""
        try:
            self._pintar()
            return True
        except Exception as exc:
            self._destruir_frame()
            firma = type(exc).__name__
            if self._error_pintado != firma:
                self._error_pintado = firma
                print("[SCS] Tarjeta Génesis no se pudo pintar "
                      "(%s); se omite sin dejar contenedor."
                      % firma)
            return False

    def _pintar(self):
        evento = self._visible
        if evento is None or not self._en_genesis:
            self._destruir_frame()
            return
        nombre, color = IAS[evento["ia"]]
        self._destruir_frame()
        pintables = []
        frame = ctk.CTkFrame(self.master, width=ANCHO, height=ALTO,
                             fg_color="#111111", border_color=color,
                             border_width=1, corner_radius=10)
        pintables.append((frame, {"fg_color": "#111111",
                                  "border_color": color}))
        try:
            foto = self._foto(evento["ia"])
            self._foto_actual = foto
            if foto is not None:
                ctk.CTkLabel(frame, image=foto, text="").place(
                    x=10, y=12)
            else:
                punto = ctk.CTkLabel(
                    frame, text="●", text_color=color,
                    font=ctk.CTkFont(size=28))
                punto.place(x=22, y=14)
                pintables.append((punto, {"text_color": color}))
            titulo = ctk.CTkLabel(
                frame, text=nombre, text_color=color,
                font=ctk.CTkFont(size=13, weight="bold"), anchor="w")
            titulo.place(x=66, y=8)
            pintables.append((titulo, {"text_color": color}))
            cuerpo = ctk.CTkLabel(
                frame, text=evento["texto"], anchor="w",
                justify="left", text_color="white",
                wraplength=ANCHO - 78, font=ctk.CTkFont(size=11))
            cuerpo.place(x=66, y=32)
            pintables.append((cuerpo, {"text_color": "white"}))
            botones = self._normalizar_botones(evento)
            x = ANCHO - 12
            for texto_b, callback, estilo in reversed(botones[:2]):
                fondo_b = color if estilo == "primario" else "#1c1c1c"
                texto_c = "#000000" if estilo == "primario" else color
                b = ctk.CTkButton(
                    frame, text=texto_b, width=104, height=28,
                    fg_color=fondo_b, text_color=texto_c,
                    border_color=color, border_width=1,
                    command=lambda cb=callback: self._click(cb))
                x -= 112
                b.place(x=x, y=ALTO - 38)
                pintables.append((b, {"fg_color": fondo_b,
                                      "text_color": texto_c,
                                      "border_color": color}))
            en_espera = len(self._cola)
            contador = ctk.CTkLabel(
                frame,
                text=("+%d" % en_espera if en_espera else ""),
                width=34, height=24,
                fg_color="transparent",
                text_color=color, anchor="e",
                font=ctk.CTkFont(size=11, weight="bold"))
            contador.place(x=ANCHO - 70, y=6)
            pintables.append((contador, {"text_color": color}))
            cerrar = ctk.CTkButton(
                frame, text="✕", width=24, height=24,
                fg_color="#1c1c1c", text_color=color,
                border_color=color, border_width=1,
                command=self._descartar)
            cerrar.place(x=ANCHO - 32, y=6)
            pintables.append((cerrar, {"fg_color": "#1c1c1c",
                                       "text_color": color,
                                       "border_color": color}))
        except Exception:
            try:
                frame.destroy()
            except Exception:
                pass
            raise
        # Atómico: completa fuera de pantalla, se coloca una vez.
        self._frame = frame
        self._activa = frame
        self._pintables = pintables
        self._contador = contador
        self._contador_color = color
        frame.place(relx=1.0, rely=1.0, x=-12, y=-48, anchor="se")
        try:
            frame.lift()
        except Exception:
            pass

    def _actualizar_contador(self):
        """Solo texto/color: sin timer ni recolocar.
        Vacío si no hay cola; alfa actual si el fade
        va a mitad de camino."""
        if self._contador is None:
            return
        en_espera = len(self._cola)
        try:
            self._contador.configure(
                text=("+%d" % en_espera if en_espera else ""),
                text_color=_mezclar(
                    self._contador_color,
                    self._alfa_actual))
        except Exception:
            pass

    def _normalizar_botones(self, evento):
        if evento["botones"]:
            salida = []
            for item in evento["botones"]:
                if len(item) >= 3:
                    salida.append((item[0], item[1], item[2]))
                elif len(item) == 2:
                    salida.append((item[0], item[1], "primario"))
            return salida
        botones = []
        accion = evento["accion"]
        if accion is not None:
            # Formato real del dashboard: ("Ejecutar", callback)
            # o ("Ver plan", callback). Callable suelto también.
            if isinstance(accion, (tuple, list)) and len(accion) == 2:
                botones.append((str(accion[0]), accion[1],
                                "primario"))
            elif callable(accion):
                botones.append(("Ejecutar", accion, "primario"))
        botones.append(("Preguntar",
                        lambda e=evento: self._preguntar(e),
                        "secundario" if botones else "primario"))
        return botones

    def _preguntar(self, evento):
        if self.al_preguntar is not None:
            self.al_preguntar(evento["ia"], evento["texto"])

    def _click(self, callback, *_args):
        if self._detenido or self._fase == "saliendo":
            return
        try:
            if callback is not None:
                callback()
        except Exception:
            pass
        finally:
            self._iniciar_salida()

    def _descartar(self, *_args):
        if self._detenido or self._fase == "saliendo":
            return
        evento = self._visible
        if evento and evento["al_descartar"] is not None:
            try:
                evento["al_descartar"]()
            except Exception:
                pass
        self._iniciar_salida()

    def _destruir_frame(self):
        if self._frame is not None:
            try:
                self._frame.destroy()
            except Exception:
                pass
            self._frame = None
            self._activa = None
        self._pintables = []
        self._contador = None
        self._foto_actual = None
