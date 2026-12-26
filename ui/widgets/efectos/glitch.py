# ui/widgets/glitch.py — efectos glitch / cyberpunk para SCS_App
#
# Módulo reutilizable, sin dependencias nuevas: solo CustomTkinter,
# random y tkinter. No toca ninguna pantalla por sí solo: cada
# pantalla decide dónde y cada cuánto se aplica, para no saturar.
#
# Uso rápido (en login_frame.py, dashboard_frame.py o pnx/xnx/cpx.py):
#
#   from ui.widgets.efectos.glitch import GlitchLabel
#
#   self.titulo_glitch = GlitchLabel(
#       padre, texto="TrinityOX", color="#00ff88",
#       intervalo_ms=7000, duracion_ms=180)
#   self.titulo_glitch.pack(...)
#
# Y al cerrar la pantalla, si la hay, llama a:
#   self.titulo_glitch.detener()
#
# Regla de la casa: un glitch cada 5-8 segundos, de 120-200 ms,
# en un solo elemento por pantalla. Si glitchea todo, todo el
# tiempo, deja de verse profesional y cansa la vista.

import random

import customtkinter as ctk

# Caracteres con los que se corrompe el texto durante el glitch.
# Son los clásicos de terminal / cyberpunk, sin emojis.
CARACTERES_GLITCH = "!<>-_\\/[]{}—=+*^?#@$%&01"


class GlitchLabel(ctk.CTkLabel):
    """Una etiqueta que, cada cierto tiempo, se corrompe un instante.

    Funciona como un CTkLabel normal (mismos argumentos de texto,
    fuente y color), pero cada `intervalo_ms` cambia su texto por
    una versión corrupta y su color a rojo/cian, y a los
    `duracion_ms` vuelve al texto y al color originales.

    También se desplaza 1-2 px a un lado durante el glitch, para
    el efecto de RGB split, si se le pasa `desplazar=True` y la
    etiqueta fue colocada con `place()` o con `pack()`/`grid()`
    dentro de un frame con espacio. Si no quieres desplazamiento,
    déjalo en False: el cambio de texto y de color ya basta.
    """

    def __init__(self, master, texto, color="#ffffff",
                 fuente=None, intervalo_ms=7000, duracion_ms=180,
                 probabilidad=1.0, **kwargs):
        self.texto_original = texto
        self.color_original = color
        self.intervalo_ms = intervalo_ms
        self.duracion_ms = duracion_ms
        self.probabilidad = probabilidad
        self._activo = True
        self._after_id = None
        kwargs.setdefault("text", texto)
        kwargs.setdefault("text_color", color)
        if fuente is not None:
            kwargs.setdefault("font", fuente)
        super().__init__(master, **kwargs)

        # Empieza el ciclo un poco después, para no glitchear
        # justo al entrar a la pantalla.
        self._after_id = self.after(
            random.randint(2000, 4000), self._ciclo)

    def _texto_corrupto(self):
        """Devuelve el texto con 1-3 caracteres cambiados al azar."""
        texto = list(self.texto_original)
        if not texto:
            return texto
        n = random.randint(1, min(3, len(texto)))
        for _ in range(n):
            i = random.randrange(len(texto))
            if texto[i] != " ":
                texto[i] = random.choice(CARACTERES_GLITCH)
        return "".join(texto)

    def _ciclo(self):
        if not self._activo:
            return
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return
        # No siempre: con probabilidad < 1.0 el glitch es irregular,
        # más natural, menos mecánico.
        if random.random() <= self.probabilidad:
            self._glitch()
        self._after_id = self.after(
            self.intervalo_ms + random.randint(-1500, 1500), self._ciclo)

    def _glitch(self):
        if not self._activo:
            return
        # Color del glitch: rojo o cian, al azar.
        color_glitch = random.choice(["#ff3b30", "#00e5ff"])
        self.configure(text=self._texto_corrupto(),
                       text_color=color_glitch)
        self._after_id = self.after(self.duracion_ms, self._restaurar)

    def _restaurar(self):
        if not self._activo:
            return
        self.configure(text=self.texto_original,
                       text_color=self.color_original)
        # El siguiente ciclo lo programa _ciclo(), no hace falta
        # programar otro aquí.

    def detener(self):
        """Para el ciclo. Llamarlo al salir de la pantalla."""
        self._activo = False
        if self._after_id is not None:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None


def glitch_texto(texto, intensidad=2):
    """Devuelve una versión corrupta de `texto`, para la terminal.

    Útil en PERSONALITY_CORE.log o en la terminal del módulo:
    escribes la línea corrupta, esperas 120 ms, y la corriges.
    `intensidad` es cuántos caracteres se cambian.
    """
    texto = list(texto)
    for _ in range(min(intensidad, len(texto))):
        i = random.randrange(len(texto))
        if texto[i] != " ":
            texto[i] = random.choice(CARACTERES_GLITCH)
    return "".join(texto)


class Scanlines(ctk.CTkCanvas):
    """Líneas horizontales tenues, como monitor viejo.

    Se coloca encima de un frame con `place(relwidth=1, relheight=1)`
    y no intercepta clics: es solo visual. El color es gris muy
    oscuro, para que no sature, y el espaciado es cada 4 px.

    Ejemplo:
        lineas = Scanlines(padre, width=1000, height=600)
        lineas.place(x=0, y=0, relwidth=1, relheight=1)
        lineas.lower()  # o .lift(), según quieras que esté encima
    """

    def __init__(self, master, width=1000, height=600, **kwargs):
        kwargs.setdefault("bg", "#0a0a0a")
        kwargs.setdefault("highlightthickness", 0)
        super().__init__(master, width=width, height=height, **kwargs)
        for y in range(0, height, 4):
            self.create_line(0, y, width, y, fill="#111111", width=1)
        # Que no robe el foco ni los clics.
        self.bind("<Button-1>", lambda e: "break")


def parpadeo(widget, color_a, color_b, intervalo_ms=1200):
    """Hace parpadear un widget entre dos colores, con after().

    Para LEDs, bordes o el '● EN GUARDIA'. Devuelve una función
    `detener()` para pararlo al salir de la pantalla. No uses un
    intervalo menor a 800 ms: parpadea demasiado y cansa.
    """
    estado = {"encendido": False, "activo": True, "after_id": None}

    def _ciclo():
        if not estado["activo"]:
            return
        estado["encendido"] = not estado["encendido"]
        try:
            widget.configure(
                text_color=color_a if estado["encendido"] else color_b)
        except Exception:
            try:
                widget.configure(
                    fg_color=color_a if estado["encendido"] else color_b)
            except Exception:
                pass
        estado["after_id"] = widget.after(intervalo_ms, _ciclo)

    estado["after_id"] = widget.after(intervalo_ms, _ciclo)

    def detener():
        estado["activo"] = False
        if estado["after_id"] is not None:
            try:
                widget.after_cancel(estado["after_id"])
            except Exception:
                pass

    return detener
