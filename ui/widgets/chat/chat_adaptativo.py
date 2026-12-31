# CHAT-ADAPTATIVO-V1
# CHAT-ADAPTATIVO-V2 Deck IA compacto; Genesis conserva tamano.
# CHAT-ADAPTATIVO-V3 autoscroll y prueba sin animaciones.
# CHAT-ADAPTATIVO-V4 Genesis sin boton en tarjeta, cierre
# visible y letra IA un punto menor.
# CHAT-ADAPTATIVO-V5 barras de carga en cabecera al
# responder; burbujas sin typing, como en la v3.
# ATAJOS-CHAT-V1 /clear /ayuda /historial /cerrar sin
# CHAT-AMPLIADO-V1 /ampliar /reducir Esc en todos
# CHAT-AMPLIADO-V2 CTk: tamano por configure(),
# nunca width/height en place(); rollback si falla.
# CHAT-AMPLIADO-V3 Deck fijo con relwidth/relheight:
# configure(width) no vence el ancho solicitado por
# los internos en grid; sin relwidth solo se subia.
# los chats: Deck fijo y flotantes, sin botones.
# botones; solo vista, expediente intacto.
"""Chat adaptativo del Deck SCS, desde el prototipo de Adamska.

Regla central: la identidad la manda la IA (pantalla activa, o la IA
en guardia en Genesis); la hora solo pone el ambiente (etiqueta de
turno, saludo y frases de carga). PrimeNodeX es verde a cualquier
hora, XentinelX morada y CypherX roja: el color es identidad.

Burbujas tacticas con corte chamfer, indicador de decodificacion y
revelado por bloques, ligeros para el Core2Quad: la burbuja nace con
su tamano final, el poligono se dibuja una vez y el texto se revela
en bloques con tope de duracion. Una sola respuesta a la vez, en
cola y en orden. Expediente redactado existente, sin tocar plan,
panel ni scripts. En Genesis el chat no vive fijo: se abre desde la
tarjeta de la IA en guardia como panel en la misma ventana.
"""
import os
import queue
import random
import threading
import tkinter as tk
from collections import deque
from datetime import datetime

try:
    import customtkinter as ctk
except Exception:
    ctk = None

# Tres identidades fijas x tres ambientes. Una sola tabla: el
# prototipo duplicaba temas horario/sistema y la hora elegia IA.
IDENTIDADES = {
    "pnx": dict(
        deck="PrimeNodeX-Deck", nombre="PrimeNodeX",
        color="#4dff88", acento="#ffb020", fondo="#0d1c14",
        hover="#123d1e", estado="ONLINE",
        micro="NODO LOCAL // ENLACE SEGURO",
        placeholder="¿Qué vamos a romper hoy?",
        envio="[ EJECUTAR ]", escribiendo="Preparando algo solo para ti...",
        marca="Seguimiento guardado", tag="PNX_MENTOR // GUÍA ACTIVA",
        frases=["TRADUCIENDO LOGS A LENGUAJE HUMANO",
                "ANALIZANDO TELEMETRÍA DE DISCO Y ARRANQUE",
                "BUSCANDO BRECHAS EN CONFIGURACIÓN BASE"],
        saludos={
            "diurno": "Buenos días, operador. PrimeNodeX en guardia: "
                      "dime qué revisamos primero.",
            "vespertino": "PrimeNodeX contigo. ¿Qué anomalía detectó "
                          "el escaneo? La parchamos de raíz.",
            "nocturno": "PrimeNodeX en guardia nocturna. Baja la voz, "
                        "sube la precisión: dime el objetivo.",
        }),
    "xnx": dict(
        deck="XentinelX-Deck", nombre="XentinelX",
        color="#c86bff", acento="#ff4fd8", fondo="#190f24",
        hover="#2d1242", estado="EN GUARDIA",
        micro="RECIBIDO // PULSO ELEVADO",
        placeholder="Deja tu rastro en la red...",
        envio="[ TRANSMITE ]", escribiendo="Decodificando tus intenciones...",
        marca="RECIBIDO // PULSO ELEVADO", tag="XNX_NODO // PULSO EN RED",
        frases=["DECODIFICANDO TUS INTENCIONES",
                "RASTREANDO HUELLAS EN EL TRÁFICO",
                "ANALIZANDO PULSO... INTERESANTE"],
        saludos={
            "diurno": "Frecuencia XentinelX abierta. Qué interesante "
                      "verte tan temprano... dime qué nodo vigilamos.",
            "vespertino": "Estaba esperando a que volvieras a mi red, "
                          "cariño. ¿Qué conexión investigamos?",
            "nocturno": "XentinelX en guardia. De noche todo pulso se "
                        "nota más... dime qué viste.",
        }),
    "cpx": dict(
        deck="CypherX-Deck", nombre="CypherX",
        color="#ff6b60", acento="#ff2a2a", fondo="#1f0d10",
        hover="#381016", estado="FRECUENCIA ABIERTA",
        micro="SEC-09 // ENLACE CIFRADO · LAT 19.30° // PING 12ms",
        placeholder="Transmite antes de que rastreen el nodo...",
        envio="[ INYECTAR ]", escribiendo="Analizando pulso... interesante.",
        marca="Enlace cifrado", tag="CPX_COMANDO // GUARDIA ALTA",
        frases=["EVALUANDO VECTOR DE ATAQUE",
                "ESCANEANDO PERÍMETRO",
                "ASEGURANDO PERÍMETRO DEL SISTEMA"],
        saludos={
            "diurno": "CypherX en guardia. Indica el incidente y "
                      "ejecutamos defensa.",
            "vespertino": "CypherX en guardia. Perímetro estable. "
                          "Transmite tu orden.",
            "nocturno": "Modo nocturno activado. Silencio de radio... "
                        "dime cuál es nuestro objetivo esta noche.",
        }),
}

TURNOS = {
    "diurno": "TURNO DIURNO",
    "vespertino": "TURNO VESPERTINO",
    "nocturno": "TURNO NOCTURNO",
}


def turno_de_hora(hora):
    if 6 <= hora < 12:
        return "diurno"
    if 12 <= hora < 19:
        return "vespertino"
    return "nocturno"


def tema_para(ia, hora=None):
    """Identidad de la IA + ambiente del turno. La hora nunca
    cambia color, nombre, placeholder ni boton de envio."""
    clave = ia if ia in IDENTIDADES else "pnx"
    if hora is None:
        hora = datetime.now().hour
    turno = turno_de_hora(hora)
    tema = dict(IDENTIDADES[clave])
    tema.update(ia=clave, turno=turno, etiqueta_turno=TURNOS[turno],
                saludo=IDENTIDADES[clave]["saludos"][turno])
    return tema


class ColaRespuestas:
    """Una respuesta a la vez, en orden de envio. Logica pura."""
    def __init__(self):
        self._cola = deque()
        self.activa = None

    def encolar(self, item):
        self._cola.append(item)
        return len(self._cola)

    def siguiente(self):
        if self.activa is not None or not self._cola:
            return None
        self.activa = self._cola.popleft()
        return self.activa

    def terminar(self):
        hecho, self.activa = self.activa, None
        return hecho

    def pendientes(self):
        return len(self._cola)


def envolver(texto, ancho_px, medir):
    """Parte el texto en lineas de <= ancho_px segun medir(str)->px.
    Palabras o rutas muy largas se parten sin desbordar."""
    lineas = []
    for parrafo in str(texto).split("\n"):
        if not parrafo:
            lineas.append("")
            continue
        actual = ""
        for palabra in parrafo.split(" "):
            while medir(palabra) > ancho_px and len(palabra) > 1:
                corte = max(1, int(len(palabra) * ancho_px /
                                   max(medir(palabra), 1)))
                while corte > 1 and medir(palabra[:corte]) > ancho_px:
                    corte -= 1
                if actual:
                    lineas.append(actual)
                    actual = ""
                lineas.append(palabra[:corte])
                palabra = palabra[corte:]
            candidata = palabra if not actual else actual + " " + palabra
            if medir(candidata) <= ancho_px or not actual:
                actual = candidata
            else:
                lineas.append(actual)
                actual = palabra
        lineas.append(actual)
    return lineas


def _movimiento_reducido():
    return os.environ.get("SCS_MOVIMIENTO_REDUCIDO", "") == "1"


if ctk is not None:
    import tkinter.font as tkfont

    class BurbujaTactica(tk.Canvas):
        """Burbuja chamfer del prototipo, tamano final desde que
        nace: poligono una vez, revelado por bloques saltable."""
        def __init__(self, master, texto, tema, autor="ia",
                     ancho=420, animar=True, bg="#0d0d14",
                     tamano_texto=11, densa=False, **kw):
            self.tema = tema
            self.autor = autor
            self.texto = str(texto)
            if autor == "usuario":
                self.fill = "#11161d"
                self.borde = "#64748b"
                tag = "OPERADOR // %s // ENVIADO" % \
                    datetime.now().strftime("%H:%M:%S")
            else:
                self.fill = tema["fondo"]
                self.borde = tema["color"]
                tag = "%s // %s" % (tema["tag"],
                                    datetime.now().strftime("%H:%M:%S"))
            fuente = tkfont.Font(family="Consolas",
                                 size=tamano_texto)
            margen = 36 if densa else 40
            self._lineas = envolver(self.texto,
                                    max(120, ancho - margen),
                                    fuente.measure)
            self._envuelto = "\n".join(self._lineas)
            alto_linea = fuente.metrics("linespace")
            cabecera = 19 if densa else 22
            alto = (cabecera + alto_linea *
                    max(1, len(self._lineas)) +
                    (8 if densa else 12))
            super().__init__(master, width=ancho, height=alto, bg=bg,
                             highlightthickness=0, **kw)
            self._ancho, self._alto = ancho, alto
            self._dibujar()
            x_texto = 14 if densa else 16
            self.create_text(x_texto, 5 if densa else 6,
                             anchor="nw", text=tag,
                             fill=self.borde,
                             font=("Consolas",
                                   7 if densa else 8, "bold"))
            self._id_texto = self.create_text(
                x_texto, cabecera, anchor="nw",
                text=self._envuelto, fill="#e2e8f0",
                font=("Consolas", tamano_texto))
            self._after_id = None
            self._revelado = len(self._envuelto)
            if animar and autor == "ia" and len(self._envuelto) > 24:
                self._revelado = 0
                # Bloques con tope ~1.6 s: respuestas largas aceleran.
                pasos = max(1, min(40, len(self._envuelto) // 4))
                self._bloque = max(3, -(-len(self._envuelto) // pasos))
                self._paso_ms = max(35, min(50, 1600 // pasos))
                self.bind("<Button-1>", lambda _e: self.completar())
                self._revelar()
            self.bind("<Destroy>", self._al_destruir)

        def _dibujar(self):
            w, h, cut = self._ancho, self._alto, 12
            if self.autor == "usuario":  # corte espejo
                puntos = [1, 1, w - cut, 1, w - 1, cut, w - 1, h - 1,
                          cut, h - 1, 1, h - cut]
                barra_x = w - 5
            else:
                puntos = [cut, 1, w - 1, 1, w - 1, h - cut,
                          w - cut, h - 1, 1, h - 1, 1, cut]
                barra_x = 4
            self.create_polygon(puntos, fill=self.fill,
                                outline=self.borde, width=1.5)
            self.create_line(barra_x, cut + 2, barra_x, h - 6,
                             fill=self.borde, width=3)

        def _revelar(self):
            self._after_id = None
            if not self.winfo_exists():
                return
            if not self.winfo_viewable():
                self.completar()
                return
            self._revelado = min(len(self._envuelto),
                                 self._revelado + self._bloque)
            cursor = " █" if self._revelado < len(self._envuelto) else ""
            self.itemconfigure(
                self._id_texto,
                text=self._envuelto[:self._revelado] + cursor)
            if self._revelado < len(self._envuelto):
                self._after_id = self.after(self._paso_ms, self._revelar)

        def completar(self):
            if self._after_id is not None:
                try:
                    self.after_cancel(self._after_id)
                except Exception:
                    pass
                self._after_id = None
            self._revelado = len(self._envuelto)
            if self.winfo_exists():
                self.itemconfigure(self._id_texto, text=self._envuelto)

        def _al_destruir(self, _e=None):
            if self._after_id is not None:
                try:
                    self.after_cancel(self._after_id)
                except Exception:
                    pass
                self._after_id = None

    class IndicadorDecodificacion(ctk.CTkFrame):
        """[ ##-- ] + frase de la IA, cada ~220 ms, cancelable."""
        BARRAS = ["[ #--- ]", "[ ##-- ]", "[ ###- ]", "[ #### ]",
                  "[ -### ]", "[ --## ]", "[ ---# ]"]

        def __init__(self, master, tema, animar=True,
                     tamano_texto=10, densa=False, **kw):
            super().__init__(master, fg_color=tema["fondo"],
                             border_width=1, border_color=tema["color"],
                             corner_radius=2, **kw)
            self.tema = tema
            self._paso = 0
            self._after_id = None
            self._frase = random.choice(tema["frases"])
            barra = ctk.CTkFrame(self, width=3, fg_color=tema["color"],
                                 corner_radius=0)
            barra.pack(side="left", fill="y", padx=(2, 6), pady=2)
            self.label = ctk.CTkLabel(
                self, text="",
                font=("Consolas", tamano_texto, "bold"),
                text_color=tema["color"])
            self.label.pack(side="left", padx=(2, 12),
                            pady=4 if densa else 6)
            self._pintar()
            if animar:
                self._after_id = self.after(220, self._animar)
            self.bind("<Destroy>", self._al_destruir)

        def _pintar(self):
            barra = self.BARRAS[self._paso % len(self.BARRAS)]
            # Ruido hex mas lento que la barra: cambia cada 3 pasos.
            hex_noise = "0x%02X" % ((self._paso // 3 * 37 + 0x4A) % 256)
            self.label.configure(
                text="%s %s // %s" % (barra, self._frase, hex_noise))

        def _animar(self):
            self._after_id = None
            if not self.winfo_exists() or not self.winfo_viewable():
                return
            self._paso += 1
            self._pintar()
            self._after_id = self.after(220, self._animar)

        def detener(self):
            self._al_destruir()
            if self.winfo_exists():
                self.destroy()

        def _al_destruir(self, _e=None):
            if self._after_id is not None:
                try:
                    self.after_cancel(self._after_id)
                except Exception:
                    pass
                self._after_id = None

    class DeckAdaptativo(ctk.CTkFrame):
        """Deck fijo en su zona en PNX/XNX/CPX; en Genesis vive en
        el panel que abre la tarjeta de la IA en guardia."""
        MAX_BURBUJAS = 60

        def __init__(self, master, ia="pnx", nombre=None, deck=None,
                     color=None, on_volver=None, usuario=None,
                     on_cerrar=None, compacto=False, on_ampliar=None, saludar=False,
                     permitir_cambio_ia=False, responder=None,
                     movimiento_reducido=None, **kw):
            super().__init__(master, fg_color="transparent", **kw)
            self.tema = tema_para(ia)
            self.ia = self.tema["ia"]
            self.p = self.tema  # compatibilidad con el Deck anterior
            self.nombre = nombre or self.tema["nombre"]
            self.deck = deck or self.tema["deck"]
            self.color = color or self.tema["color"]
            self.on_volver = on_volver
            self.on_cerrar = on_cerrar
            self.usuario = usuario
            self.compacto = compacto
            self.on_ampliar = on_ampliar
            self._ampliado = False
            self._grid_guardado = None
            self._reposicionando = False
            self.saludar = saludar
            self.permitir_cambio_ia = permitir_cambio_ia
            self._responder = responder
            # V3 prueba: sin typing, indicador ni glitch. El
            # codigo de animacion queda en el modulo; revertir
            # este parche lo reactiva tal cual estaba en v2.
            self.reducido = True
            self.expediente = None
            self.contexto = ""
            self.origen = ""
            self._cola = ColaRespuestas()
            self._indicador = None
            self._burbujas = []
            self._after_turno = None
            self._after_glitch = None
            self._resultados = queue.Queue()
            self._after_poll = None
            # Carga en cabecera (v5): barras del prototipo
            # de Adamska mientras la IA responde.
            self._after_carga = None
            self._frase_carga = ""
            self._paso_carga = 0
            # CARGA-EXPLICAR-PNX-V1 pintado del historial por
            # lotes al abrir el flotante desde XNX/CPX: la
            # interfaz no se congela repintando 60 burbujas.
            self._pintado_token = 0
            self._bajar_token = 0
            self.grid_columnconfigure(0, weight=1)
            self.grid_rowconfigure(1, weight=1)
            cab = ctk.CTkFrame(self, fg_color="transparent")
            cab.grid(row=0, column=0, sticky="ew")
            self.lbl = ctk.CTkLabel(
                cab, text=self.deck,
                font=ctk.CTkFont(size=13 if compacto else 12,
                                 weight="bold"),
                text_color=self.color)
            self.lbl.pack(side="left")
            self.lbl_estado = ctk.CTkLabel(
                cab, text="", font=ctk.CTkFont(family="JetBrains Mono",
                                               size=9),
                text_color=self.tema["acento"])
            self.lbl_estado.pack(side="left", padx=10)
            if on_cerrar is not None and not compacto:
                # En Genesis el cierre lo pone el panel, fijo
                # arriba a la derecha: aqui la cabecera larga
                # lo empujaba fuera y no se veia.
                ctk.CTkButton(cab, text="✕", width=28, height=24,
                              fg_color="transparent", border_width=1,
                              border_color=self.color,
                              text_color=self.color,
                              command=on_cerrar).pack(side="right")
            self.lbl_turno = ctk.CTkLabel(
                cab, text="", font=ctk.CTkFont(family="JetBrains Mono",
                                               size=9),
                text_color="gray")
            if not compacto:
                # Genesis ya muestra turno y guardia arriba;
                # repetirlo aqui encimaba el boton de cierre.
                self.lbl_turno.pack(side="right", padx=6)
            self.historial = ctk.CTkScrollableFrame(
                self, height=120, fg_color="#0d0d14",
                border_width=1, border_color=self.color,
                corner_radius=6)
            self.historial.grid(
                row=1, column=0, sticky="nsew",
                pady=(6, 6) if compacto else (4, 3))
            self.historial.grid_columnconfigure(0, weight=1)
            # Compatibilidad: codigo viejo puede tocar .salida.
            self.salida = self.historial
            self.lbl_marca = ctk.CTkLabel(
                self, text="", height=14 if compacto else 11,
                font=ctk.CTkFont(family="JetBrains Mono",
                                 size=9 if compacto else 8),
                text_color="gray")
            self.lbl_marca.grid(row=2, column=0, sticky="w")
            self.lbl_marca.bind("<Button-1>",
                                lambda _e: self._bajar())
            fila = ctk.CTkFrame(self, fg_color="transparent")
            fila.grid(row=3, column=0, sticky="ew")
            # PLAN-POR-PANTALLA-V3 fila como el grafico de
            # Adamska: circulo logo PNX + input recortado +
            # enviar. El circulo solo existe en el Deck fijo
            # de XNX/CPX y nace oculto: aparece al minimizar
            # el flotante de PrimeNodeX, sin tapar el input.
            fila.grid_columnconfigure(1, weight=1)
            self._slot_pnx = None
            self._slot_pnx_etiqueta = None
            self._slot_pnx_comando = None
            if not compacto and self.ia in ("xnx", "cpx"):
                self._slot_pnx = ctk.CTkFrame(
                    fila, width=42, height=42, corner_radius=21,
                    fg_color="#0d1c14", border_width=2,
                    border_color="#4dff88", cursor="hand2")
                self._slot_pnx.pack_propagate(False)
                self._slot_pnx_etiqueta = ctk.CTkLabel(
                    self._slot_pnx, text="PNX",
                    text_color="#4dff88",
                    font=ctk.CTkFont(family="JetBrains Mono",
                                     size=10, weight="bold"),
                    cursor="hand2")
                self._slot_pnx_etiqueta.pack(expand=True)
                def _enlazar_logo(_w):
                    # CTkFrame/CTkLabel tienen widgets internos
                    # que interceptan el clic: enlazar todos.
                    try:
                        _w.bind("<Button-1>", lambda _e: (
                            self._slot_pnx_comando
                            and self._slot_pnx_comando()))
                    except Exception:
                        pass
                    for _h in _w.winfo_children():
                        _enlazar_logo(_h)
                _enlazar_logo(self._slot_pnx)
                self._slot_pnx.grid(row=0, column=0,
                                    padx=(0, 6), sticky="w")
                self._slot_pnx.grid_remove()
            self.entrada = ctk.CTkTextbox(
                fila, height=48 if compacto else 42,
                fg_color="#111111", text_color="gray",
                font=ctk.CTkFont(size=12 if compacto else 10),
                wrap="word", border_width=1,
                border_color=self.color)
            self.entrada.grid(row=0, column=1, sticky="nsew",
                              padx=(0, 6 if compacto else 5))
            self.btn = ctk.CTkButton(
                fila, text=self.tema["envio"],
                width=130 if compacto else 104,
                height=48 if compacto else 42,
                fg_color=self.color, text_color="black",
                hover_color=self.tema["hover"],
                font=ctk.CTkFont(family="JetBrains Mono",
                                 size=12 if compacto else 10,
                                 weight="bold"),
                command=self._enviar)
            self.btn.grid(row=0, column=2, sticky="ns")
            self.entrada.bind("<FocusIn>", self._foco)
            self.entrada.bind("<FocusOut>", self._sin_foco)
            self.entrada.bind("<Return>", self._enter)
            self.entrada.bind("<Shift-Return>", lambda e: None)
            self.entrada.bind("<Escape>", self._escape_chat)
            self.bind("<Escape>", self._escape_chat)
            self.bind("<Unmap>", self._al_ocultar_chat)
            self._aplicar_identidad()
            self._poner_placeholder()
            self._after_turno = self.after(60000, self._revisar_turno)
            self.bind("<Destroy>", self._al_destruir)


        # CHAT-AMPLIADO-V1 /ampliar /reducir Esc: el mismo
        # widget se reposiciona con place() sobre terminal y
        # Plan; dock y Panel//Control quedan visibles. Sin
        # recrear historial: input, foco y scroll se conservan.
        def _fraccion_scroll(self):
            try:
                lienzo = self.historial._parent_canvas
                return lienzo.yview()[0]
            except Exception:
                return None

        def _restaurar_scroll(self, fraccion):
            def _aplicar():
                try:
                    if fraccion is not None:
                        self.historial._parent_canvas.yview_moveto(
                            fraccion)
                except Exception:
                    pass
                try:
                    if self.winfo_ismapped():
                        self.entrada.focus_set()
                except Exception:
                    pass
            self.after_idle(_aplicar)

        # CHAT-AMPLIADO-V3 internos del Deck fijo: historial
        # e input se estiran con el marco y las burbujas ya
        # pintadas reenvuelven sin recrear el historial. Al
        # reducir se restaura el wraplength original exacto.
        def _estirar_internos(self, ancho):
            if not hasattr(self, "_envolturas_guardadas"):
                self._envolturas_guardadas = {}
            for widget in (getattr(self, "historial", None),
                           getattr(self, "entrada", None)):
                if widget is None:
                    continue
                try:
                    info = widget.grid_info()
                    padre = widget.master
                    padre.grid_columnconfigure(
                        int(info.get("column", 0)), weight=1)
                    padre.grid_rowconfigure(
                        int(info.get("row", 0)), weight=1)
                except Exception:
                    pass
            try:
                self.grid_columnconfigure(0, weight=1)
            except Exception:
                pass
            objetivo = max(240, min(ancho - 90,
                                    int(ancho * 0.78)))
            pila = list(self.winfo_children())
            while pila:
                widget = pila.pop()
                try:
                    pila.extend(widget.winfo_children())
                except Exception:
                    pass
                try:
                    actual = int(widget.cget("wraplength"))
                except Exception:
                    continue
                if actual <= 0:
                    continue
                clave = id(widget)
                if clave not in self._envolturas_guardadas:
                    self._envolturas_guardadas[clave] = (
                        widget, actual)
                if objetivo > actual:
                    try:
                        widget.configure(wraplength=objetivo)
                    except Exception:
                        pass

        def _restaurar_envolturas(self):
            guardadas = getattr(
                self, "_envolturas_guardadas", None)
            if not guardadas:
                return
            for widget, actual in list(guardadas.values()):
                try:
                    if widget.winfo_exists():
                        widget.configure(wraplength=actual)
                except Exception:
                    pass
            guardadas.clear()

        def _ampliar_chat(self):
            if getattr(self, "_ampliado", False):
                self._separador(
                    "Chat ya ampliado · /reducir o Esc "
                    "para volver")
                return True
            if self.compacto:
                # Flotante Genesis/guardia o PNX en XNX/CPX:
                # el panel decide su geometria; si no puede,
                # aviso claro y no se fuerza.
                ampliar = getattr(self, "on_ampliar", None)
                try:
                    ok = callable(ampliar) and ampliar(True)
                except Exception:
                    ok = False
                if ok:
                    self._ampliado = True
                    self._restaurar_scroll(
                        self._fraccion_scroll())
                    return True
                self._separador(
                    "Este chat no puede ampliarse aqui · "
                    "sigue en su tamano normal")
                return False
            try:
                maestro = self.master
                maestro.update_idletasks()
                info = dict(self.grid_info())
                if not info:
                    raise ValueError("sin grid")
                x = self.winfo_x()
                y_deck = self.winfo_y()
                ancho = self.winfo_width()
                alto_deck = self.winfo_height()
                maestro_w = max(1, maestro.winfo_width())
                maestro_h = max(1, maestro.winfo_height())
                caja = None
                try:
                    caja = maestro.grid_bbox(0, 2, 2, 2)
                except Exception:
                    caja = None
                if caja and int(caja[2]) > ancho:
                    x = int(caja[0])
                    ancho = int(caja[2])
                    y = int(caja[1])
                else:
                    try:
                        caja = maestro.grid_bbox(
                            column=0, row=2)
                    except Exception:
                        caja = None
                    y = int(caja[1]) if caja else max(
                        90, y_deck - 320)
                ancho = max(ancho,
                            min(ancho, maestro_w - x - 8))
                alto = (y_deck + alto_deck) - y
                if ancho < 200 or alto < 200:
                    raise ValueError("geometria corta")
                fraccion = self._fraccion_scroll()
                info.pop("in", None)
                self._grid_guardado = info
                try:
                    self._tamano_guardado = (
                        self.cget("width"), self.cget("height"))
                except Exception:
                    self._tamano_guardado = None
                self._reposicionando = True
                self.grid_propagate(False)
                self.configure(width=ancho, height=alto,
                               fg_color="#0d0d14",
                               border_width=1,
                               border_color=self.color)
                self.grid_forget()
                self.place(x=x, y=y,
                           relwidth=ancho / maestro_w,
                           relheight=alto / maestro_h)
                self.update_idletasks()
                if self.winfo_width() < ancho * 0.85:
                    self.place_configure(
                        relwidth=ancho / maestro_w,
                        relheight=alto / maestro_h)
                    self.update_idletasks()
                if self.winfo_width() < ancho * 0.85 or \
                        self.winfo_height() < alto * 0.85:
                    raise ValueError(
                        "el Deck no alcanzo el tamano "
                        "ampliado")
                self._estirar_internos(ancho)
                self.update_idletasks()
                self.lift()
                self._ampliado = True
                self.after_idle(
                    lambda: setattr(self, "_reposicionando",
                                    False))
                self._restaurar_scroll(fraccion)
                return True
            except Exception:
                self._reposicionando = False
                self._ampliado = False
                self._restaurar_envolturas()
                info = getattr(self, "_grid_guardado", None)
                if info:
                    try:
                        self.place_forget()
                    except Exception:
                        pass
                    try:
                        self.grid_propagate(True)
                        tamano = getattr(
                            self, "_tamano_guardado", None)
                        if tamano:
                            self.configure(width=tamano[0],
                                           height=tamano[1])
                        self.configure(fg_color="transparent",
                                       border_width=0)
                        self.grid(**info)
                    except Exception:
                        pass
                    self._grid_guardado = None
                self._separador(
                    "No pude ampliar el chat · sigue en "
                    "su zona normal")
                return False

        def _reducir_chat(self):
            if not getattr(self, "_ampliado", False):
                return False
            fraccion = self._fraccion_scroll()
            if self.compacto:
                ampliar = getattr(self, "on_ampliar", None)
                if callable(ampliar):
                    ampliar(False)
                self._ampliado = False
                self._restaurar_scroll(fraccion)
                return True
            info = getattr(self, "_grid_guardado", None)
            if not info:
                self._ampliado = False
                return False
            self._reposicionando = True
            self._restaurar_envolturas()
            try:
                self.place_forget()
            except Exception:
                pass
            try:
                self.grid_propagate(True)
                tamano = getattr(self, "_tamano_guardado", None)
                if tamano:
                    self.configure(width=tamano[0],
                                   height=tamano[1])
                self.configure(fg_color="transparent",
                               border_width=0)
            except Exception:
                pass
            self.grid(**info)
            self.lift()
            self._ampliado = False
            self._grid_guardado = None
            self._tamano_guardado = None
            self.after_idle(
                lambda: setattr(self, "_reposicionando", False))
            self._restaurar_scroll(fraccion)
            return True

        def _escape_chat(self, _e=None):
            if getattr(self, "_ampliado", False):
                self._reducir_chat()
                return "break"
            return None

        def _al_ocultar_chat(self, _e=None):
            # Navegar a otro sector oculta la pantalla: el
            # Deck vuelve a su zona sin dejar overlay. El
            # reposicionado propio no cuenta como navegacion.
            if getattr(self, "_reposicionando", False):
                return
            try:
                if self.master.winfo_ismapped():
                    return
            except Exception:
                pass
            if getattr(self, "_ampliado", False):
                self._reducir_chat()

        def mostrar_logo_pnx(self, imagen, comando):
            # PLAN-POR-PANTALLA-V3 PrimeNodeX minimizado vive
            # en la fila de escritura de este Deck (XNX/CPX):
            # el input se recorta y sigue visible, el enviar
            # de la IA visitada no se mueve de sitio.
            if getattr(self, "_slot_pnx", None) is None:
                return False
            self._slot_pnx_comando = comando
            try:
                self._slot_pnx_etiqueta.configure(
                    text="" if imagen is not None else "PNX",
                    image=imagen)
                self._slot_pnx.grid()
                self._slot_pnx.lift()
            except Exception:
                return False
            return True

        def ocultar_logo_pnx(self):
            if getattr(self, "_slot_pnx", None) is None:
                return
            self._slot_pnx_comando = None
            try:
                self._slot_pnx.grid_remove()
            except Exception:
                pass

        # ------------------------------------------------ identidad
        def _aplicar_identidad(self):
            t = self.tema
            self.lbl.configure(text=self.deck, text_color=self.color)
            # En Genesis solo el estado: el microtexto largo
            # empujaba el cierre fuera del panel. Si la IA
            # esta respondiendo, la cabecera sigue con las
            # barras de carga y frase de la nueva identidad.
            if getattr(self, "_after_carga", None) is not None:
                self._frase_carga = random.choice(t["frases"])
            else:
                self._estado_en_espera()
            self.lbl_turno.configure(text=t["etiqueta_turno"])
            self.historial.configure(border_color=self.color)
            self.entrada.configure(border_color=self.color)
            self.btn.configure(text=t["envio"], fg_color=self.color,
                               hover_color=t["hover"])

        # Barras exactas del prototipo (cyber_widgets.py).
        _BARRAS_CARGA = ("[ \u25b0\u25b1\u25b1\u25b1 ]",
                         "[ \u25b0\u25b0\u25b1\u25b1 ]",
                         "[ \u25b0\u25b0\u25b0\u25b1 ]",
                         "[ \u25b0\u25b0\u25b0\u25b0 ]",
                         "[ \u25b1\u25b0\u25b0\u25b0 ]",
                         "[ \u25b1\u25b1\u25b0\u25b0 ]",
                         "[ \u25b1\u25b1\u25b1\u25b0 ]")

        def _estado_en_espera(self):
            t = self.tema
            self.lbl_estado.configure(
                text=("\u25cf " + t["estado"] if self.compacto else
                      "\u25cf %s  \u00b7  %s"
                      % (t["estado"], t["micro"])),
                text_color=t["acento"])

        def _iniciar_carga(self):
            # Frase de la IA activa, como en el prototipo:
            # random.choice(tema["frases_carga"]).
            self._frase_carga = random.choice(
                self.tema["frases"])
            self._paso_carga = 0
            if self._after_carga is None:
                self._animar_carga()

        def _animar_carga(self):
            self._after_carga = None
            if not self.winfo_exists():
                return
            barra = self._BARRAS_CARGA[
                self._paso_carga % len(self._BARRAS_CARGA)]
            if self.compacto:
                # Genesis: panel angosto con ✕ Cerrar encima;
                # frase recortada y sin ruido hex para que
                # las barras se vean completas.
                frase = self._frase_carga
                if len(frase) > 24:
                    frase = frase[:24].rstrip() + "\u2026"
                texto = "%s %s" % (barra, frase)
            else:
                ruido = "0x%02X" % random.randint(16, 255)
                texto = "%s %s // %s" % (
                    barra, self._frase_carga, ruido)
            self.lbl_estado.configure(
                text=texto, text_color=self.tema["acento"])
            self._paso_carga += 1
            self._after_carga = self.after(140,
                                           self._animar_carga)

        def _detener_carga(self):
            if self._after_carga is not None:
                try:
                    self.after_cancel(self._after_carga)
                except Exception:
                    pass
                self._after_carga = None
            if self.winfo_exists():
                self._estado_en_espera()

        def _revisar_turno(self):
            # El ambiente entra sin recolorear identidad ni historial
            # y sin interrumpir lo que se escribe o responde.
            self._after_turno = None
            if not self.winfo_exists():
                return
            nuevo = tema_para(self.ia)
            if nuevo["turno"] != self.tema["turno"]:
                self.tema = nuevo
                self.p = nuevo
                self.lbl_turno.configure(text=nuevo["etiqueta_turno"])
            self._after_turno = self.after(60000, self._revisar_turno)

        def cambiar_ia(self, ia, expediente=None, contexto="",
                       origen="", al_terminar=None,
                       al_progreso=None):
            """Adopta otra IA (Genesis/guardia o delegacion). La
            conversacion es la de su expediente, no una paralela.
            CARGA-EXPLICAR-PNX-V1 con al_terminar, el historial
            se pinta por lotes y avisa al completar."""
            if ia not in IDENTIDADES:
                ia = "pnx"
            cambio = ia != self.ia
            self.ia = ia
            self.tema = tema_para(ia)
            self.p = self.tema
            self.nombre = self.tema["nombre"]
            self.deck = self.tema["deck"]
            self.color = self.tema["color"]
            self._aplicar_identidad()
            self._poner_placeholder(forzar=True)

            def _listo():
                if cambio and origen == "genesis":
                    self._separador("Guardia: %s" % self.nombre)
                if al_terminar is not None:
                    al_terminar()

            self.abrir(expediente, contexto, origen=origen,
                       al_terminar=_listo if al_terminar else None,
                       al_progreso=al_progreso)
            if al_terminar is None and cambio and \
                    origen == "genesis":
                self._separador("Guardia: %s" % self.nombre)

        # ------------------------------------------------ apertura
        def abrir(self, expediente, contexto="", titulo="",
                  origen="", al_terminar=None, al_progreso=None):
            self.expediente = expediente
            self.origen = origen or self.origen
            # PLAN-CIERRE-V1 contexto siempre el de esta apertura:
            # vacio limpia el anterior (antes el Deck conservaba el
            # paso 1 ya confirmado y PNX lo seguia respondiendo).
            self.contexto = contexto or ""
            if titulo:
                self.lbl.configure(text=titulo)
            else:
                self.lbl.configure(text=self.deck)
            # CHAT-PRIVADO-AYUDA-V1: al abrir no se pinta el
            # historial. El expediente queda intacto y solo se
            # muestra si el operador escribe /historial.
            self.cancelar_pintado()
            for w in list(self.historial.winfo_children()):
                w.destroy()
            self._burbujas = []
            self._indicador = None
            self._mostrar_ayuda_apertura()
            self._terminar_apertura(contexto)
            if al_terminar is not None:
                al_terminar()

        def _texto_ayuda_apertura(self):
            # CHAT-PRIVADO-AYUDA-V1: comandos de esta IA al abrir.
            base = (
                "Atajos del Deck: /clear limpia la vista · "
                "/historial muestra la conversación guardada · "
                "/ampliar agranda el chat y /reducir o Esc lo vuelve · "
                "/ayuda esta lista · /cerrar cierra el chat en Génesis. ")
            if self.ia == "xnx":
                return base + (
                    "/engaño <mensaje> analiza en local · "
                    "/comando <comando> lo audita sin ejecutarlo · "
                    "/metadatos <ruta> revisa · /metadatos limpiar <ruta> copia limpia · "
                    "/payload <ruta> inspecciona HTML/EML local · "
           "/enlace <url> audita con confirmación · "
                    "/revisar · /apelar <motivo>.")
            if self.ia == "cpx":
                return base + (
                    "Comandos delegantes: /malware /estado, según tu rol. "
                    "Root nunca por chat.")
            return base + (
                "Comandos delegantes: /salud /plan /estado, según tu rol.")

        def _mostrar_ayuda_apertura(self):
            self._escribir(
                self.nombre, self._texto_ayuda_apertura(),
                guardar=False, autor="ia", animar=False)

        def _terminar_apertura(self, contexto):
            if contexto:
                # Chip de contexto, no mensaje falso de la IA.
                self._separador("Contexto · " + contexto[:120])
            elif self.saludar and not self._burbujas:
                self._escribir(self.nombre, self.tema["saludo"],
                               guardar=False, autor="ia")
            self.entrada.configure(state="normal")
            self.btn.configure(state="normal", text=self.tema["envio"])
            self.entrada.focus_set()

        def cancelar_pintado(self):
            # CARGA-EXPLICAR-PNX-V1 un pintado por lotes en
            # curso deja de tocar el Deck (cierre, navegacion
            # o apertura sincrona del acuse).
            self._pintado_token = \
                getattr(self, "_pintado_token", 0) + 1

        def _pintar_mensaje(self, m):
            autor = m.get("autor")
            if autor == "usuario":
                self._burbuja(m.get("texto", ""), "usuario",
                              animar=False)
            elif autor == "sistema":
                self._separador(m.get("texto", ""))
            else:
                self._burbuja(m.get("texto", ""), "ia",
                              animar=False)

        def _pintar_historial(self, al_terminar=None,
                              al_progreso=None):
            self.cancelar_pintado()
            token = self._pintado_token
            for w in list(self.historial.winfo_children()):
                w.destroy()
            self._burbujas = []
            self._indicador = None
            hist = []
            if self.expediente:
                try:
                    hist = self.expediente.historial() or []
                except Exception:
                    hist = []
            mensajes = hist[-self.MAX_BURBUJAS:]
            if al_terminar is None:
                for m in mensajes:
                    self._pintar_mensaje(m)
                if hist:
                    self._separador("— reanudado —")
                self._bajar()
                return
            # CARGA-EXPLICAR-PNX-V1 lotes cortos entre
            # repintados: la carga Cerberus se mueve, el dock
            # responde y el conteo es real, sin % falso.
            estado = {"i": 0, "total": len(mensajes)}

            def _lote():
                if token != self._pintado_token or \
                        not self.winfo_exists():
                    return
                fin = min(estado["i"] + 6, estado["total"])
                while estado["i"] < fin:
                    self._pintar_mensaje(
                        mensajes[estado["i"]])
                    estado["i"] += 1
                if al_progreso is not None:
                    try:
                        al_progreso(estado["i"],
                                    estado["total"])
                    except Exception:
                        pass
                if estado["i"] < estado["total"]:
                    self.after(10, _lote)
                    return
                if hist:
                    self._separador("— reanudado —")
                self._bajar()
                al_terminar()

            if al_progreso is not None:
                try:
                    al_progreso(0, estado["total"])
                except Exception:
                    pass
            self.after(10, _lote)

        # ------------------------------------------------ burbujas
        def _ancho_burbuja(self):
            try:
                ancho = self.historial.winfo_width()
            except Exception:
                ancho = 0
            if ancho < 200:
                ancho = 380 if self.compacto else 640
            return max(220, min(560, int(ancho * 0.72)))

        def _abajo(self):
            lienzo = getattr(self.historial, "_parent_canvas", None)
            if lienzo is None:
                return True
            try:
                return lienzo.yview()[1] >= 0.92
            except Exception:
                return True

        def _bajar(self):
            # El historial recalcula su altura despues de pintar
            # la burbuja; pedir el fondo en el mismo instante
            # dejaba la vista a media altura. Reintentos cortos
            # tras el layout, solo el ultimo vale (token).
            self._bajar_token += 1
            token = self._bajar_token
            for demora in (0, 40, 110):
                try:
                    self.after(demora, self._bajar_ahora, token)
                except Exception:
                    pass
            self.lbl_marca.configure(text=self.tema["marca"]
                                     if self._burbujas else "")

        def _bajar_ahora(self, token):
            if token != self._bajar_token:
                return
            try:
                if not self.winfo_exists():
                    return
                self.historial.update_idletasks()
                lienzo = getattr(self.historial,
                                 "_parent_canvas", None)
                if lienzo is None or not lienzo.winfo_exists():
                    return
                caja = lienzo.bbox("all")
                if caja:
                    lienzo.configure(scrollregion=caja)
                    alto = caja[3] - caja[1]
                    if alto <= lienzo.winfo_height():
                        # Cabe todo: arriba, sin hueco vacio.
                        lienzo.yview_moveto(0.0)
                        return
                lienzo.yview_moveto(1.0)
            except Exception:
                pass

        def _registrar(self, widget, propio=False):
            self._burbujas.append(widget)
            while len(self._burbujas) > self.MAX_BURBUJAS:
                viejo = self._burbujas.pop(0)
                try:
                    viejo.destroy()
                except Exception:
                    pass
            # Enviar o recibir respuesta siempre baja al fondo:
            # el ultimo mensaje queda a la vista sin tocar la
            # rueda, en Deck IA y en el panel de Genesis.
            self._bajar()

        def _burbuja(self, texto, autor, animar=True):
            envoltura = ctk.CTkFrame(self.historial,
                                     fg_color="transparent")
            envoltura.pack(fill="x",
                           pady=4 if self.compacto else 3, padx=4)
            burbuja = BurbujaTactica(
                envoltura, texto, self.tema, autor=autor,
                ancho=self._ancho_burbuja(),
                tamano_texto=11 if self.compacto else 9,
                densa=not self.compacto,
                animar=animar and not self.reducido)
            burbuja.pack(side="right" if autor == "usuario" else "left")
            self._registrar(envoltura, propio=(autor == "usuario"))
            return burbuja

        def _separador(self, texto):
            lbl = ctk.CTkLabel(
                self.historial, text=str(texto),
                font=ctk.CTkFont(family="JetBrains Mono", size=9),
                text_color="gray", wraplength=self._ancho_burbuja(),
                justify="center")
            lbl.pack(fill="x", pady=4, padx=8)
            self._registrar(lbl)

        def _escribir(self, quien, texto, guardar=True, autor=None,
                      animar=True):
            texto = str(texto).replace("**", "")
            autor = autor or ("usuario" if quien == "Tú" else "ia")
            if guardar and self.expediente:
                try:
                    self.expediente.guardar_mensaje(
                        "usuario" if autor == "usuario" else self.ia,
                        texto)
                except Exception:
                    pass
            if autor == "sistema":
                self._separador(texto)
            else:
                # Dictamen de alerta: completo, sin animacion.
                if texto.lstrip().upper().startswith(
                        ("[ALERTA]", "ALERTA", "FIN: ATENCION",
                         "FIN: ATENCIÓN")):
                    animar = False
                self._burbuja(texto, autor, animar=animar)

        # ------------------------------------------------ entrada
        def _poner_placeholder(self, forzar=False):
            actual = self.entrada.get("0.0", "end-1c").strip()
            placeholders = {t["placeholder"]
                            for t in IDENTIDADES.values()}
            if forzar or not actual or actual in placeholders:
                self.entrada.delete("0.0", "end")
                self.entrada.insert("0.0", self.tema["placeholder"])
                self.entrada.configure(text_color="gray")

        def _foco(self, _e=None):
            if self.entrada.get("0.0", "end-1c").strip() == \
                    self.tema["placeholder"]:
                self.entrada.delete("0.0", "end")
                self.entrada.configure(text_color="white")
            if self.reducido:
                self.entrada.configure(border_color=self.color)
                return
            # Micro-glitch de borde, una vez por foco, ~120 ms.
            self.entrada.configure(border_color=self.tema["acento"])
            if self._after_glitch is not None:
                try:
                    self.after_cancel(self._after_glitch)
                except Exception:
                    pass
            self._after_glitch = self.after(
                120, self._fin_glitch)

        def _fin_glitch(self):
            self._after_glitch = None
            if self.winfo_exists():
                self.entrada.configure(border_color=self.color)

        def _sin_foco(self, _e=None):
            if not self.entrada.get("0.0", "end-1c").strip():
                self._poner_placeholder()

        def _enter(self, _e=None):
            self._enviar()
            return "break"

        # ------------------------------------------------ envio/cola
        def _enviar(self):
            mensaje = self.entrada.get("0.0", "end-1c").strip()
            if not mensaje or mensaje == self.tema["placeholder"]:
                return
            self.entrada.delete("0.0", "end")
            # Atajos locales primero: no se guardan en el
            # expediente ni llegan al cerebro/delegacion.
            if self._atajo_local(mensaje):
                return
            # ENGANO-TRANSMIT-DECK-V1 + COMANDO-TRANSMIT-DECK-V1:
            # contenido de terceros y comandos no entran crudos al
            # expediente; solo se muestra el comando usado.
            _minusculas = mensaje.lower()
            if _minusculas.startswith(("/engaño", "/engano")):
                self._escribir(
                    "Tú", "/engaño [contenido redactado localmente]",
                    guardar=False, autor="usuario")
            elif _minusculas.startswith("/comando"):
                self._escribir(
                    "Tú", "/comando [contenido redactado localmente]",
                    guardar=False, autor="usuario")
            elif _minusculas.startswith("/metadatos"):
                self._escribir(
                    "Tú", "/metadatos [ruta redactada localmente]",
                    guardar=False, autor="usuario")
            elif _minusculas.startswith("/payload"):
                self._escribir(
                    "Tú", "/payload [ruta redactada localmente]",
                    guardar=False, autor="usuario")
            elif _minusculas.startswith("/enlace"):
                self._escribir(
                    "Tú", "/enlace [contenido redactado localmente]",
                    guardar=False, autor="usuario")
            else:
                self._escribir("Tú", mensaje, autor="usuario")
            self.lbl_marca.configure(text=self.tema["marca"])
            # Roles: chat.use para todos; comandos segun matriz.
            if mensaje.startswith("/"):
                respuesta = self._respuesta_rol(mensaje)
                if respuesta is not None:
                    self._escribir(self.nombre, respuesta, autor="ia")
                    return
            self._cola.encolar({
                "mensaje": mensaje, "ia": self.ia,
                "contexto": self.contexto,
                "expediente": self.expediente})
            self._procesar_cola()

        # Atajos locales del Deck, sin botones: solo vista.
        # Nada de esto se guarda en el expediente ni toca
        # los comandos delegantes (/engaño /salud /plan
        # /estado /malware siguen su flujo de siempre).
        _ATAJOS_LOCALES = ("/clear", "/limpiar", "/ayuda",
                           "/historial", "/cerrar",
                           "/ampliar", "/reducir")

        def _atajo_local(self, mensaje):
            partes = mensaje.split()
            if not partes:
                return False
            comando = partes[0].lower()
            if comando not in self._ATAJOS_LOCALES:
                return False
            if comando in ("/clear", "/limpiar"):
                self._limpiar_vista()
            elif comando == "/ayuda":
                self._escribir(
                    self.nombre,
                    "Atajos del Deck: /clear limpia la "
                    "vista (expediente intacto) · "
                    "/historial lo restaura · /ampliar "
                    "agranda el chat y /reducir o Esc "
                    "lo vuelve · /ayuda esta lista · "
                    "/cerrar cierra el chat en "
                    "Génesis. "
                    + ("/engaño <mensaje> analiza en local · "
                       "/comando <comando> lo audita sin ejecutarlo · "
                       "/metadatos <ruta> revisa · /metadatos limpiar <ruta> copia limpia · "
                       "/payload <ruta> inspecciona HTML/EML local · "
           "/enlace <url> audita con confirmación · "
                       "/revisar · /apelar <motivo>. "
                       if self.ia == "xnx" else
                       "Comandos delegantes: /engaño "
                       "/salud /plan /estado /malware, según "
                       "tu rol."),
                    guardar=False, autor="ia")
            elif comando == "/ampliar":
                self._ampliar_chat()
            elif comando == "/reducir":
                if not self._reducir_chat():
                    self._separador(
                        "Chat en tamano normal · "
                        "/ampliar para agrandarlo")
            elif comando == "/historial":
                self._mostrar_historial()
            elif comando == "/cerrar":
                if self.compacto and \
                        self.on_cerrar is not None:
                    self.on_cerrar()
                else:
                    self._separador(
                        "El Deck de pantalla no se cierra · "
                        "/cerrar solo en Génesis")
            return True

        def _limpiar_vista(self):
            # Solo la vista: el expediente no se toca y
            # /historial repinta la conversacion. Una
            # respuesta en camino aparece al llegar.
            for w in list(self.historial.winfo_children()):
                w.destroy()
            self._burbujas = []
            self._indicador = None
            self._separador(
                "Vista limpia · expediente intacto · "
                "/historial lo restaura"
                if self.expediente else
                "Vista limpia · sin expediente: no se "
                "puede restaurar")
            self._bajar()

        def _mostrar_historial(self):
            hist = []
            if self.expediente:
                try:
                    hist = self.expediente.historial() or []
                except Exception:
                    hist = []
            self._pintar_historial()
            if not hist:
                self._separador(
                    "Sin historial guardado en el expediente")

        def _respuesta_rol(self, mensaje):
            try:
                from core import sesion as _ses
                if not _ses.tiene_permiso("chat.use"):
                    return "Requiere VIGÍA: tu rol no tiene chat."
                comando = mensaje.split()[0].lower()
                if not _ses.puede_comando_chat(comando):
                    return ("Comando no disponible para tu rol. "
                            "Prueba /ayuda.")
                if comando == "/ayuda":
                    return ("Atajos: /clear /historial /ayuda "
                            "/ampliar /reducir /cerrar "
                            "(Génesis). Delegantes: "
                            "/engaño /salud /plan /estado "
                            "/malware.")
            except Exception:
                pass
            return None

        def _procesar_cola(self):
            item = self._cola.siguiente()
            if item is None:
                return
            # Sin indicador en el historial: su envoltura
            # empujaba la respuesta y dejaba el hueco vacio
            # arriba en Genesis. La espera se ve en la
            # cabecera: barras + frase de la IA (v5), sin
            # typing en las burbujas.
            self._indicador = None
            self._iniciar_carga()
            self._bajar()

            def trabajar():
                # El hilo nunca toca Tk: deja el resultado en una
                # cola y el hilo principal lo recoge con after().
                respuesta, delega = self._obtener_respuesta(item)
                self._resultados.put((item, respuesta, delega))

            threading.Thread(target=trabajar, daemon=True).start()
            if self._after_poll is None:
                self._after_poll = self.after(100, self._poll_resultados)

        def _obtener_respuesta(self, item):
            mensaje, ia = item["mensaje"], item["ia"]
            if self._responder is not None:
                try:
                    r = self._responder(ia, mensaje, item["contexto"])
                    if isinstance(r, dict):
                        return r.get("respuesta", ""), r.get("delega")
                    return str(r), None
                except Exception:
                    return ("NO VALIDADO: no pude consultar el "
                            "cerebro; tu mensaje quedó guardado."), None
            if mensaje.startswith("/"):
                try:
                    from TrinityOX.pnx.core import pnx_bridge as _bus
                    from core import sesion as _ses
                    r = _bus.responder_comando(
                        ia, mensaje,
                        puede_ejecutar=_ses.tiene_permiso("modules.run"))
                except Exception:
                    r = None
                if r:
                    return r["respuesta"], r.get("delega")
            try:
                from brain.chat_brain import ChatTrinity
                return ChatTrinity().responder(
                    ia, mensaje, item["contexto"]), None
            except Exception:
                return ("NO VALIDADO: no pude consultar el cerebro "
                        "%s; tu mensaje quedó guardado."
                        % IDENTIDADES[ia]["nombre"]), None

        def _poll_resultados(self):
            self._after_poll = None
            if not self.winfo_exists():
                return
            try:
                item, respuesta, delega = self._resultados.get_nowait()
            except queue.Empty:
                self._after_poll = self.after(100, self._poll_resultados)
                return
            self._recibir(item, respuesta, delega)

        def _recibir(self, item, respuesta, delega):
            self._cola.terminar()
            if self._indicador is not None:
                try:
                    self._indicador.detener()
                except Exception:
                    pass
                self._indicador = None
            if not self.winfo_exists():
                return
            # Guardar en el expediente de la IA que respondio, aunque
            # el Deck ya muestre otra (guardia/delegacion).
            if item["expediente"] is not None:
                try:
                    item["expediente"].guardar_mensaje(
                        item["ia"], str(respuesta).replace("**", ""))
                except Exception:
                    pass
            if item["ia"] == self.ia:
                self._burbuja(str(respuesta).replace("**", ""), "ia")
            # Llega la respuesta: fuera barras, cabecera en
            # espera. Si queda cola, _procesar_cola vuelve
            # a arrancarlas con frase nueva.
            self._detener_carga()
            self.entrada.configure(state="normal")
            if delega and delega != self.ia and \
                    self.permitir_cambio_ia:
                exp = self._expediente_para(delega)
                self.cambiar_ia(delega, exp, origen=self.origen)
                self._escribir(self.nombre,
                               "Te recibo. Seguimos desde aquí, sin "
                               "perder el hilo.", autor="ia")
            self._procesar_cola()

        def _expediente_para(self, ia):
            usuario = self.usuario
            if not usuario:
                try:
                    from core import sesion as _ses
                    usuario = _ses.usuario()
                except Exception:
                    usuario = None
            if not usuario:
                return None
            try:
                from core.registro.expediente import Expediente
                return Expediente(usuario, ia, "chat_libre", "general")
            except Exception:
                return None

        def _al_destruir(self, _e=None):
            for attr in ("_after_turno", "_after_glitch",
                         "_after_poll", "_after_carga"):
                after_id = getattr(self, attr, None)
                if after_id is not None:
                    try:
                        self.after_cancel(after_id)
                    except Exception:
                        pass
                    setattr(self, attr, None)

    class ChatOverlay:
        """Panel Genesis/asistente en la misma ventana, no fijo:
        nace cerrado y se abre desde la tarjeta de la IA en
        guardia (o Preguntar de una tarjeta de aviso)."""
        def __init__(self, master, responder=None):
            self.master = master
            self.ia = "pnx"
            self.contexto = ""
            self._panel = None
            self._deck = None
            self._btn_cerrar = None
            self._responder = responder
            # PLAN-FLOTANTE-PNX-V2 Genesis a la derecha; plan
            # desde XNX/CPX a la izquierda y minimizable.
            self._posicion = "derecha"
            self._minimizable = False
            self._minimizado = False
            self._btn_minimizar = None
            self._btn_restaurar = None
            self._foto_pnx = None
            # PLAN-POR-PANTALLA-V3 Deck fijo XNX/CPX donde el
            # logo minimizado se sienta junto al input.
            self._deck_fijo = None
            self._foto_pnx_chica = None
            # CARGA-EXPLICAR-PNX-V1 apertura por pasos tras la
            # carga Cerberus; cerrar o abrir sincrono la anula.
            self._pasos_token = 0
            self._ampliado_panel = False

        def _preparar_apertura(self, ia, contexto, posicion,
                               minimizable, deck_fijo):
            self.ia = ia if ia in IDENTIDADES else "pnx"
            self.contexto = contexto or ""
            # PLAN-FLOTANTE-PNX-V2 sin posicion se conserva la
            # de Genesis (derecha); el plan pide izquierda.
            if posicion in ("izquierda", "derecha"):
                self._posicion = posicion
            self._minimizable = bool(minimizable)
            # PLAN-POR-PANTALLA-V3 si cambia la pantalla duena,
            # el logo sale de la fila anterior antes de entrar
            # en la nueva; Genesis/PNX no llevan logo en input.
            if getattr(self, "_deck_fijo", None) is not deck_fijo:
                self._ocultar_logo_fijo()
            self._deck_fijo = deck_fijo

        def _panel_listo(self, mostrar=True):
            if self._panel is None or \
                    not self._panel.winfo_exists():
                self._crear()
            self._restaurar_panel()
            self._colocar()
            if self._btn_minimizar is not None:
                if self._minimizable:
                    self._btn_minimizar.place(
                        relx=1.0, rely=0.0, x=-98, y=8,
                        anchor="ne")
                    self._btn_minimizar.lift()
                else:
                    self._btn_minimizar.place_forget()
            if not mostrar:
                # CARGA-EXPLICAR-PNX-V1 se construye oculto tras
                # la carga Cerberus y se revela ya completo.
                self._panel.place_forget()

        def _revelar_panel(self):
            self._colocar()
            self._panel.lift()
            if self._btn_cerrar is not None:
                tema = tema_para(self.ia)
                self._btn_cerrar.configure(
                    fg_color=tema["fondo"],
                    hover_color=tema["hover"],
                    border_color=tema["color"],
                    text_color=tema["color"])
                self._btn_cerrar.lift()
            if self._btn_minimizar is not None and \
                    self._minimizable:
                self._btn_minimizar.lift()
            self._deck.entrada.focus_set()

        def abrir(self, ia="pnx", contexto="", expediente=None,
                  origen="genesis", posicion=None,
                  minimizable=False, deck_fijo=None):
            # CARGA-EXPLICAR-PNX-V1 apertura sincrona de siempre
            # (Genesis, acuse): anula cualquier pasos en curso.
            self._pasos_token = \
                getattr(self, "_pasos_token", 0) + 1
            if self._deck is not None:
                self._deck.cancelar_pintado()
            self._preparar_apertura(ia, contexto, posicion,
                                    minimizable, deck_fijo)
            self._panel_listo()
            if expediente is None:
                expediente = self._deck._expediente_para(self.ia)
            self._deck.cambiar_ia(self.ia, expediente,
                                  contexto=self.contexto,
                                  origen=origen)
            self._revelar_panel()

        def abrir_por_pasos(self, ia="pnx", contexto="",
                            origen="plan", posicion="izquierda",
                            minimizable=True, deck_fijo=None,
                            al_paso=None, al_terminar=None):
            """CARGA-EXPLICAR-PNX-V1 apertura del flotante por
            pasos reales tras la carga Cerberus del dashboard:
            1 enlace/contexto, 2 Deck, 3 expediente, 4 historial
            por lotes. Cada paso se avisa al completarse; el
            panel se revela solo al final, ya completo. Cerrar
            o abrir sincrono (acuse) anula los pasos pendientes
            sin mostrar nada a medias."""
            self._pasos_token = \
                getattr(self, "_pasos_token", 0) + 1
            token = self._pasos_token
            estado = {"expediente": None}

            def _vigente():
                return token == self._pasos_token

            def _avisar(paso, fase, detalle=""):
                if al_paso is not None and _vigente():
                    try:
                        al_paso(paso, fase, detalle)
                    except Exception:
                        pass

            def _fallo():
                if _vigente() and al_terminar is not None:
                    al_terminar(False)

            def _paso4():
                if not _vigente():
                    return
                _avisar(4, "actual")

                def _progreso(n, total):
                    if _vigente():
                        _avisar(4, "progreso",
                                "%d/%d" % (n, total))

                def _listo():
                    if not _vigente():
                        return
                    try:
                        self._revelar_panel()
                    except Exception:
                        _fallo()
                        return
                    _avisar(4, "hecho")
                    if al_terminar is not None:
                        al_terminar(True)

                try:
                    self._deck.cambiar_ia(
                        self.ia, estado["expediente"],
                        contexto=self.contexto, origen=origen,
                        al_terminar=_listo,
                        al_progreso=_progreso)
                except Exception:
                    _fallo()

            def _paso3():
                if not _vigente():
                    return
                _avisar(3, "actual")
                try:
                    estado["expediente"] = \
                        self._deck._expediente_para(self.ia)
                except Exception:
                    _fallo()
                    return
                _avisar(3, "hecho")
                self.master.after(10, _paso4)

            def _paso2():
                if not _vigente():
                    return
                _avisar(2, "actual")
                try:
                    self._panel_listo(mostrar=False)
                except Exception:
                    _fallo()
                    return
                _avisar(2, "hecho")
                self.master.after(10, _paso3)

            def _paso1():
                if not _vigente():
                    return
                _avisar(1, "actual")
                try:
                    self._preparar_apertura(
                        ia, contexto, posicion, minimizable,
                        deck_fijo)
                    # Si estaba minimizado, el logo sale de la
                    # fila: la carga ocupa su sitio a la
                    # izquierda y el input recupera su ancho.
                    self._ocultar_logo_fijo()
                except Exception:
                    _fallo()
                    return
                _avisar(1, "hecho")
                self.master.after(10, _paso2)

            # 30 ms para que la carga Cerberus se pinte antes
            # del primer paso pesado.
            self.master.after(30, _paso1)
            return True


        # CHAT-AMPLIADO-V1 el flotante crece dentro del area
        # de contenido (62% del ancho): dock fuera del area y
        # Panel//Control a la derecha quedan visibles. Cerrar
        # y minimizar siguen en su sitio; minimizar reduce
        # primero para no romper el logo PNX del Deck fijo.
        def _ampliar_panel(self, ampliar):
            if self._panel is None or \
                    not self._panel.winfo_exists():
                return False
            self._ampliado_panel = bool(ampliar)
            self._colocar()
            self._panel.lift()
            if self._btn_cerrar is not None:
                self._btn_cerrar.lift()
            if self._btn_minimizar is not None and \
                    self._minimizable:
                self._btn_minimizar.lift()
            return True

        def cerrar(self):
            # CARGA-EXPLICAR-PNX-V1 cerrar anula la apertura
            # por pasos y el pintado por lotes en curso.
            self._pasos_token = \
                getattr(self, "_pasos_token", 0) + 1
            if self._deck is not None:
                try:
                    self._deck.cancelar_pintado()
                except Exception:
                    pass
            # PLAN-POR-PANTALLA-V3 cerrar retira el logo de la
            # fila del Deck fijo: el input recupera su ancho.
            self._ocultar_logo_fijo()
            self._deck_fijo = None
            if self._panel is not None and self._panel.winfo_exists():
                self._panel.destroy()
            if self._btn_restaurar is not None:
                try:
                    if self._btn_restaurar.winfo_exists():
                        self._btn_restaurar.destroy()
                except Exception:
                    pass
            self._panel = None
            self._deck = None
            self._btn_cerrar = None
            self._btn_minimizar = None
            self._btn_restaurar = None
            self._minimizado = False
            self._ampliado_panel = False

        def _colocar(self):
            # PLAN-FLOTANTE-PNX-V2 izquierda deja libre el Plan
            # Guiado (derecha) en XNX/CPX; Genesis a la derecha.
            # CHAT-AMPLIADO-V1 ampliado: 62% del area de
            # contenido y casi todo el alto, mismo ancla.
            if self._panel is None or not self._panel.winfo_exists():
                return
            ancho, alto = 400, 500
            if getattr(self, "_ampliado_panel", False):
                try:
                    self.master.update_idletasks()
                    area_w = self.master.winfo_width()
                    area_h = self.master.winfo_height()
                    ancho = max(400, min(int(area_w * 0.62),
                                         area_w - 24))
                    alto = max(500, area_h - 96)
                except Exception:
                    pass
            self._panel.configure(width=ancho, height=alto)
            try:
                self._panel.pack_propagate(False)
            except Exception:
                pass
            if self._posicion == "izquierda":
                self._panel.place(relx=0.0, rely=1.0, x=12,
                                  y=-48, anchor="sw")
            else:
                self._panel.place(relx=1.0, rely=1.0, x=-12,
                                  y=-48, anchor="se")

        def _ocultar_logo_fijo(self):
            deck = getattr(self, "_deck_fijo", None)
            ocultar = getattr(deck, "ocultar_logo_pnx", None)
            if callable(ocultar):
                try:
                    ocultar()
                except Exception:
                    pass

        def minimizar(self):
            # PLAN-FLOTANTE-PNX-V2 recoge el panel a un boton
            # redondo con el lobo PNX; la conversacion y el
            # expediente quedan intactos en el Deck oculto.
            # PLAN-POR-PANTALLA-V3 en XNX/CPX ese circulo va
            # en la fila de escritura del Deck fijo (grafico
            # de Adamska): input recortado y visible, enviar
            # a la derecha. Sin Deck fijo, respaldo flotante.
            if self._panel is None or not self._panel.winfo_exists():
                return
            if getattr(self, "_ampliado_panel", False):
                # CHAT-AMPLIADO-V1 minimizar desde ampliado
                # reduce primero: el logo PNX y el input
                # del Deck fijo quedan como siempre.
                if self._deck is not None:
                    self._deck._reducir_chat()
                self._ampliado_panel = False
            self._panel.place_forget()
            self._minimizado = True
            deck = getattr(self, "_deck_fijo", None)
            mostrar = getattr(deck, "mostrar_logo_pnx", None)
            if callable(mostrar):
                try:
                    if mostrar(self._logo_pnx(tam=30),
                               self.restaurar):
                        return
                except Exception:
                    pass
            if self._btn_restaurar is None or \
                    not self._btn_restaurar.winfo_exists():
                self._crear_restaurar()
            self._btn_restaurar.place(relx=0.0, rely=1.0, x=12,
                                      y=-48, anchor="sw")
            self._btn_restaurar.lift()

        def _restaurar_panel(self):
            # PLAN-POR-PANTALLA-V3 restaurar retira el logo de
            # la fila: el input del Deck fijo vuelve a su ancho.
            self._ocultar_logo_fijo()
            if self._btn_restaurar is not None:
                try:
                    self._btn_restaurar.place_forget()
                except Exception:
                    pass
            self._minimizado = False

        def restaurar(self):
            self._restaurar_panel()
            self._colocar()
            if self._panel is not None and self._panel.winfo_exists():
                self._panel.lift()
                if self._deck is not None:
                    self._deck.entrada.focus_set()

        def _crear_restaurar(self):
            tema = tema_para("pnx")
            imagen = self._logo_pnx()
            # Marco redondo clicable con el logo centrado:
            # CTkButton/CTkLabel con imagen se ensanchan de mas.
            self._btn_restaurar = ctk.CTkFrame(
                self.master, width=58, height=58,
                corner_radius=29, fg_color=tema["fondo"],
                border_width=2, border_color=tema["color"],
                cursor="hand2")
            self._btn_restaurar.pack_propagate(False)
            etiqueta = ctk.CTkLabel(
                self._btn_restaurar,
                text="" if imagen is not None else "PNX",
                image=imagen, text_color=tema["color"],
                font=ctk.CTkFont(family="JetBrains Mono", size=13,
                                 weight="bold"),
                cursor="hand2")
            etiqueta.pack(expand=True)
            # PLAN-POR-PANTALLA-V3 los widgets internos de
            # CTkFrame/CTkLabel interceptan el clic.
            def _enlazar_restaurar(_w):
                try:
                    _w.bind("<Button-1>",
                            lambda _e: self.restaurar())
                except Exception:
                    pass
                for _h in _w.winfo_children():
                    _enlazar_restaurar(_h)
            _enlazar_restaurar(self._btn_restaurar)

        def _logo_pnx(self, tam=44):
            # Lobo PNX de Cerberus/login, miniatura en memoria
            # para no cargar la imagen completa en el Core2Quad.
            # PLAN-POR-PANTALLA-V3 tam=30 para el circulo de la
            # fila de escritura; 44 para el respaldo flotante.
            cache = ("_foto_pnx" if tam >= 44
                     else "_foto_pnx_chica")
            if getattr(self, cache, None) is not None:
                return getattr(self, cache)
            try:
                from pathlib import Path
                from PIL import Image
                bases = [Path(__file__).resolve().parents[2],
                         Path.cwd()]
                nombres = ("pnx.png", "pnx.png",
                           "main_pnx.png")
                for base in bases:
                    for nombre in nombres:
                        ruta = (base / "assets" / "images" /
                                "trinityox" / "pnx" / nombre)
                        if ruta.is_file():
                            img = Image.open(ruta).convert("RGBA")
                            img.thumbnail((tam * 2, tam * 2))
                            foto = ctk.CTkImage(
                                light_image=img, dark_image=img,
                                size=(tam, tam))
                            setattr(self, cache, foto)
                            return foto
            except Exception:
                pass
            return None

        def acuse(self, texto):
            # PLAN-FLOTANTE-PNX-V2 acuse de PrimeNodeX en su
            # flotante, guardado en su expediente. Si estaba
            # minimizado reaparece a la izquierda: se ve sin
            # tapar el Plan Guiado de la derecha.
            if self._panel is None or not self._panel.winfo_exists() \
                    or self._deck is None:
                return False
            self.restaurar()
            self._deck._escribir("PrimeNodeX", texto,
                                 guardar=True, autor="ia")
            self._panel.lift()
            return True

        def _crear(self):
            tema = tema_para(self.ia)
            panel = ctk.CTkFrame(self.master, width=400, height=500,
                                 fg_color="#0d0d0d", corner_radius=10,
                                 border_width=1,
                                 border_color=tema["color"])
            # Sobre el banner inferior, una ventana. La
            # posicion final la fija _colocar() en abrir().
            panel.place(relx=1.0, rely=1.0, x=-12, y=-48, anchor="se")
            panel.pack_propagate(False)
            self._panel = panel
            self._deck = DeckAdaptativo(
                panel, ia=self.ia, compacto=True, saludar=True,
                permitir_cambio_ia=True, on_cerrar=self.cerrar,
                on_ampliar=self._ampliar_panel,
                responder=self._responder)
            self._deck.pack(fill="both", expand=True, padx=10, pady=8)
            # Cierre siempre visible, fijo sobre el panel: no
            # depende de que quepa en la cabecera del Deck.
            self._btn_cerrar = ctk.CTkButton(
                panel, text="✕ Cerrar", width=82, height=28,
                fg_color=tema["fondo"], hover_color=tema["hover"],
                border_width=1, border_color=tema["color"],
                text_color=tema["color"],
                font=ctk.CTkFont(family="JetBrains Mono", size=11,
                                 weight="bold"),
                command=self.cerrar)
            self._btn_cerrar.place(relx=1.0, rely=0.0,
                                   x=-8, y=8, anchor="ne")
            self._btn_cerrar.lift()
            # PLAN-FLOTANTE-PNX-V2 minimizar solo en el plan
            # desde XNX/CPX; abrir() lo muestra u oculta.
            self._btn_minimizar = ctk.CTkButton(
                panel, text="−", width=28, height=28,
                fg_color=tema["fondo"], hover_color=tema["hover"],
                border_width=1, border_color=tema["color"],
                text_color=tema["color"],
                font=ctk.CTkFont(family="JetBrains Mono", size=14,
                                 weight="bold"),
                command=self.minimizar)
else:
    BurbujaTactica = None
    IndicadorDecodificacion = None
    DeckAdaptativo = None
    ChatOverlay = None
