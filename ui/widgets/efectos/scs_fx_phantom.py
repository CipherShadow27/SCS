# BIGSHADOW LABS | Shadow Core Security
# @Module: scs_fx_phantom.py
# Efectos Phantom unificados: glitch, cifrado de campo,
# scanlines, parpadeo, barrido y cortina de arranque.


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


import random
import string

CARACTERES_CIPHER = string.hexdigits.upper() + "#$%&@*!?"

def animar_codificacion_campo(
    entry, texto_original, callback_fin=None, paso=0, max_pasos=26
):
  """
    Transforma visualmente el texto de un CTkEntry en una cadena cifrada
    sin alterar el valor original capturado previamente.
    """
  if not texto_original:
    if callback_fin:
      callback_fin()
    return

  largo = len(texto_original)

  if paso < max_pasos:
    # Mezcla caracteres aleatorios que se van estabilizando
    fijos = int((paso / max_pasos) * largo)
    parte_estable = "".join(
        random.choice("0123456789ABCDEF") for _ in range(fijos)
    )
    parte_ruido = "".join(
        random.choice(CARACTERES_CIPHER) for _ in range(largo - fijos)
    )

    entry.configure(state="normal")
    entry.delete(0, "end")
    entry.insert(0, parte_estable + parte_ruido)
    entry.configure(state="disabled")

    entry.after(
        35,
        animar_codificacion_campo,
        entry,
        texto_original,
        callback_fin,
        paso + 1,
        max_pasos,
    )
  else:
    # Resultado visual final tipo hash
    hash_visual = "".join(
        random.choice("0123456789ABCDEF") for _ in range(max(largo, 12))
    )
    entry.configure(state="normal")
    entry.delete(0, "end")
    entry.insert(0, f"0x{hash_visual}")
    entry.configure(state="disabled")

    if callback_fin:
      callback_fin()

def restaurar_campo(entry, texto_original="", es_password=False):
  """Devuelve el campo a su estado editable normal si el login falla."""
  entry.configure(state="normal", show="*" if es_password else "")
  entry.delete(0, "end")
  if texto_original:
    entry.insert(0, texto_original)
def barrido_pantalla(canvas, color_scan="#170F2B", paso=3, intervalo_ms=35):
    estado = {"y": 20, "activo": True}
    def _tick():
        if not estado["activo"] or not canvas.winfo_exists():
            return
        canvas.delete("scan")
        w, h = canvas.winfo_width(), canvas.winfo_height()
        if h > 100:
            canvas.create_line(18, estado["y"], w - 18, estado["y"],
                               fill=color_scan, width=2, tags="scan")
            canvas.tag_lower("scan")
            estado["y"] += paso
            if estado["y"] > h - 18:
                estado["y"] = 18
        canvas.after(intervalo_ms, _tick)
    _tick()
    return lambda: estado.update(activo=False)


def cortina_arranque(master, color, texto="ESTABLECIENDO PERIMETRO SEGURO...",
                     al_terminar=None):
    import customtkinter as ctk
    cortina = ctk.CTkFrame(master, fg_color="#070709", corner_radius=0)
    cortina.place(x=0, y=0, relwidth=1, relheight=1)
    ctk.CTkLabel(cortina, text=texto, font=("Consolas", 13, "bold"),
                 text_color=color).place(relx=0.5, rely=0.47, anchor="center")
    barra = ctk.CTkProgressBar(cortina, width=280, height=4,
                               fg_color="#14141D", progress_color=color)
    barra.place(relx=0.5, rely=0.52, anchor="center")
    barra.set(0.0)
    def _avanzar(p=0.0):
        if not cortina.winfo_exists():
            return
        if p < 1.0:
            barra.set(min(1.0, p + 0.08))
            cortina.after(22, _avanzar, p + 0.08)
        else:
            cortina.destroy()
            if al_terminar:
                al_terminar()
    _avanzar()
    return cortina


def animar_orbitales(canvases, intervalo_ms=45, paso=4):
    """Gira los arcos 'orbita' de cada canvas (iconos Trinity/chat)."""
    estado = {"angulo": 0, "activo": True}
    def _tick():
        if not estado["activo"]:
            return
        estado["angulo"] = (estado["angulo"] + paso) % 360
        for i, cv in enumerate(canvases):
            if cv.winfo_exists():
                cv.itemconfig("orbita", start=(estado["angulo"] + i * 120) % 360)
        if canvases and canvases[0].winfo_exists():
            canvases[0].after(intervalo_ms, _tick)
    _tick()
    return lambda: estado.update(activo=False)


class AvatarGuardiaHUD:
    """Anillo exterior HUD con muescas girando alrededor del guardia."""

    def __init__(self, canvas, cx, cy, radio_ext=70, color="#E61938"):
        import math
        self._math = math
        self.c, self.cx, self.cy = canvas, cx, cy
        self.r_ext, self.color = radio_ext, color
        self.angulo = 0
        self._running = True
        self._animar_anillo()

    def _animar_anillo(self):
        if not self._running or not self.c.winfo_exists():
            return
        self.c.delete("hud_rotativo")
        cx, cy, r, a = self.cx, self.cy, self.r_ext, self.angulo
        bbox = (cx - r, cy - r, cx + r, cy + r)
        for inicio in (a - 32, a + 148):
            self.c.create_arc(bbox, start=inicio, extent=64, style="arc",
                              outline=self.color, width=2, tags="hud_rotativo")
        for deg in (a, a + 180):
            rad = self._math.radians(deg)
            self.c.create_line(cx + self._math.cos(rad) * r,
                               cy - self._math.sin(rad) * r,
                               cx + self._math.cos(rad) * (r + 8),
                               cy - self._math.sin(rad) * (r + 8),
                               fill=self.color, width=2, tags="hud_rotativo")
        self.angulo = (self.angulo + 3) % 360
        self.c.after(45, self._animar_anillo)

    def stop(self):
        self._running = False


def crear_resplandor_difuminado(color, size=190, intensidad=100):
    """Aura radial suave detras del logo, intensidad 0-255."""
    from PIL import Image, ImageDraw, ImageFilter, ImageTk
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r = int(color[1:3], 16); g = int(color[3:5], 16); b = int(color[5:7], 16)
    d.ellipse((size * 0.18, size * 0.18, size * 0.82, size * 0.82),
              fill=(r, g, b, max(0, min(255, intensidad))))
    img = img.filter(ImageFilter.GaussianBlur(size * 0.09))
    return ImageTk.PhotoImage(img)
