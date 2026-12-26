"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     loading_frame.py
@Description: pantalla de carga cerberus
    Cerberus con color por hora / turno de la Trinity:
    - Mañana 06:00-11:59: PrimeNodeX, verde, turno diurno.
    - Tarde 12:00-18:59: XentinelX, morado, turno vespertino.
    - Noche 19:00-05:59: CypherX, rojo, turno nocturno.
    Ese color manda en el título, la barra, el borde de
    la terminal y la etiqueta del turno.
    Las 3 cabezas de Cerberus son los lobos wolf_pnx /
    wolf_xnx / wolf_cpx: primero aparece una sola, se
    funde a la siguiente (fade con Pillow, con after(),
    sin hilos), y al final quedan las 3, con la IA en
    turno centrada, más grande y con "EN GUARDIA".
    Terminal con formato: hora [HH:MM:SS] en gris, nombre
    de cada IA en su color, y barra de progreso
    determinada con %.
    Esquinas tipo HUD militar, como en la web: esquinas
    dibujadas con líneas (simétricas, sin caracteres
    ┌ ┐ └ ┘ que la fuente no dibuja bien) unidas por un
    marco fino en el color del turno + un LED que va
    recorriendo las 4 esquinas en ciclo (SYS / SEC /
    NET / PWR), para que no sea solo la barra.
    Señal análoga (osciloscopio) bajo la barra: onda en
    el color del turno con picos ocasionales, como si
    algo se hubiera infiltrado. Al terminar, sello
    centrado "ACCESO CONCEDIDO" parpadeando.
    Misma firma que el original: Cerberus(master,
    on_complete_callback), mismos tiempos de carga y mismo
    ScriptExecutor con Core_Security.sh.
============================================================
"""

import math
import random
import tkinter as tk
from datetime import datetime
from pathlib import Path

import customtkinter as ctk

from core.sistema.theme_manager import ThemeManager
from core.ia.phrases_manager import PhraseManager

try:
    from PIL import Image
except Exception:  # pragma: no cover - sin Pillow no hay imágenes
    Image = None

VERDE = "#00ff00"
MORADO = "#c86bff"
ROJO = "#ff3b30"
GRIS = "#aaaaaa"
FONDO = "#0a0a0a"


def _turno_actual():
    """(nombre_turno, ia_en_guardia, color, frase) según la hora local."""
    hora = datetime.now().hour
    if 6 <= hora < 12:
        return ("TURNO DIURNO", "PrimeNodeX", VERDE, "Prime piensa, el sistema despierta.")
    if 12 <= hora < 19:
        return ("TURNO VESPERTINO", "XentinelX", MORADO, "Xentinel ve, vigilancia activa.")
    return ("TURNO NOCTURNO", "CypherX", ROJO, "Cypher protege, guardia nocturna.")


class Cerberus(ctk.CTkFrame):

    def __init__(self, master, on_complete_callback):
        super().__init__(master)
        self.on_complete_callback = on_complete_callback

        self.nombre_turno, self.ia_turno, self.color_turno, self.frase_turno = _turno_actual()
        self._clave_turno = {"PrimeNodeX": "pnx", "XentinelX": "xnx", "CypherX": "cpx"}[self.ia_turno]
        # Las 3 cabezas, en orden de carga.
        self._cabezas = [
            ("pnx", "PrimeNodeX", "Lógica", VERDE, "assets/images/trinityox/pnx/wolf_pnx.png"),
            ("xnx", "XentinelX", "Visión", MORADO, "assets/images/trinityox/xnx/wolf_xnx.png"),
            ("cpx", "CypherX", "Defensa", ROJO, "assets/images/trinityox/cpx/wolf_cpx.png"),
        ]
        self._fotos = {}  # (clave, tamaño, alfa) -> CTkImage, para no regenerar
        self._cabeza_actual = 0
        self._fundiendo = False

        # Fondo oscuro fijo, igual que el login: antes era
        # transparente y se veía el gris claro de la ventana,
        # por eso se notaba el cuadrado al aplicar el fade.
        self.configure(fg_color=FONDO)

        # Acento del turno, fino, arriba de toda la pantalla.
        ctk.CTkFrame(self, height=3, fg_color=self.color_turno, corner_radius=0).pack(fill="x")

        # Título
        ctk.CTkLabel(
            self, text="CERBERUS",
            font=ctk.CTkFont(size=30, weight="bold"), text_color=self.color_turno,
        ).pack(pady=(18, 2))
        ctk.CTkLabel(
            self, text="INICIALIZANDO SISTEMA…  ·  3 CABEZAS, 1 GUARDIÁN",
            font=ctk.CTkFont(family="JetBrains Mono", size=12), text_color=GRIS,
        ).pack()
        ctk.CTkLabel(
            self, text=f"{self.nombre_turno}  ·  {self.ia_turno.upper()}  ·  {datetime.now().strftime('%H:%M')}",
            font=ctk.CTkFont(family="JetBrains Mono", size=11), text_color=self.color_turno,
        ).pack(pady=(4, 2))
        ctk.CTkLabel(
            self, text=self.frase_turno,
            font=ctk.CTkFont(family="JetBrains Mono", size=11), text_color=GRIS,
        ).pack(pady=(0, 8))

        # Las 3 cabezas: primero una sola con fade, luego las 3 juntas.
        self._crear_cabezas()

        # Barra de progreso determinada, con porcentaje.
        self.progress = ctk.CTkProgressBar(
            self, width=680, height=14, mode="determinate",
            fg_color="#1a1a1a", progress_color=self.color_turno,
        )
        self.progress.pack()
        self.progress.set(0)

        fila_progreso = ctk.CTkFrame(self, fg_color=FONDO, width=680)
        fila_progreso.pack(pady=(6, 4))
        self.lbl_cargando = ctk.CTkLabel(
            fila_progreso, text="CARGANDO: SYSTEM…",
            font=ctk.CTkFont(family="JetBrains Mono", size=11), text_color=GRIS,
        )
        self.lbl_cargando.pack(side="left")
        self.lbl_porcentaje = ctk.CTkLabel(
            fila_progreso, text="0%",
            font=ctk.CTkFont(family="JetBrains Mono", size=11, weight="bold"),
            text_color=self.color_turno,
        )
        self.lbl_porcentaje.pack(side="right")

        # Señal análoga bajo la barra, tipo osciloscopio.
        self._crear_senal()

        # Cabecera de la terminal + reloj en vivo.
        fila_terminal = ctk.CTkFrame(self, fg_color=FONDO, width=680)
        fila_terminal.pack()
        ctk.CTkLabel(
            fila_terminal, text="CERBERUS  //  LOG EN VIVO",
            font=ctk.CTkFont(family="JetBrains Mono", size=11), text_color=GRIS,
        ).pack(side="left")
        self.lbl_reloj = ctk.CTkLabel(
            fila_terminal, text=datetime.now().strftime("%H:%M:%S"),
            font=ctk.CTkFont(family="JetBrains Mono", size=11), text_color=self.color_turno,
        )
        self.lbl_reloj.pack(side="right")
        self.after(1000, self._actualizar_reloj)

        # Consola de logs (donde veremos el output de los scripts)
        self.console = ctk.CTkTextbox(
            self, width=680, height=170, fg_color="#050505",
            border_width=1, border_color=self.color_turno, corner_radius=8,
            font=ctk.CTkFont(family="JetBrains Mono", size=12), text_color=GRIS,
            wrap="word",
        )
        self.console.pack(pady=(6, 10))
        self.console.tag_config("verde", foreground=VERDE)
        self.console.tag_config("morado", foreground=MORADO)
        self.console.tag_config("rojo", foreground=ROJO)
        self.console.tag_config("gris", foreground=GRIS)
        self.console.tag_config("turno", foreground=self.color_turno)
        self.console.configure(state="disabled")  # Solo lectura para el usuario

        ctk.CTkLabel(
            self, text="BigShadow Labs  ·  v0.1.0 Beta Genesis",
            font=ctk.CTkFont(family="JetBrains Mono", size=10), text_color="#666666",
        ).pack()

        # Esquinas HUD con LEDs, por encima de todo lo demás.
        self._crear_esquinas()

        # Iniciar el proceso de seguridad
        self.run_security_scan()

    # -- Esquinas HUD / LEDs -------------------------------------------
    def _crear_esquinas(self):
        # Marco fino que une las 4 esquinas (1px, color del turno).
        ctk.CTkFrame(self, fg_color=self.color_turno, width=900, height=1).place(relx=0.5, y=10, anchor="n")
        ctk.CTkFrame(self, fg_color=self.color_turno, width=900, height=1).place(relx=0.5, rely=1.0, y=-10, anchor="s")
        ctk.CTkFrame(self, fg_color=self.color_turno, width=1, height=540).place(x=10, rely=0.5, anchor="w")
        ctk.CTkFrame(self, fg_color=self.color_turno, width=1, height=540).place(relx=1.0, x=-10, rely=0.5, anchor="e")

        self._leds = []
        self._led_indice = 0
        # Esquinas dibujadas con líneas, no con caracteres: así
        # quedan simétricas en cualquier fuente. Cada esquina es
        # una L de 28x28, 2px de grosor, en el color del turno.
        # (relx, rely, x, y, anchor, texto_led, color_led, x_led)
        esquinas = [
            (0.0, 0.0, 10, 10, "nw", "SYS", VERDE, 44),
            (1.0, 0.0, -10, 10, "ne", "SEC", self.color_turno, -44),
            (0.0, 1.0, 10, -10, "sw", "NET", MORADO, 44),
            (1.0, 1.0, -10, -10, "se", "PWR", self.color_turno, -44),
        ]
        for relx, rely, x, y, anchor, texto, color, x_led in esquinas:
            # Línea horizontal de la L.
            ctk.CTkFrame(self, fg_color=self.color_turno, width=28, height=2).place(
                relx=relx, rely=rely, x=x, y=y, anchor=anchor)
            # Línea vertical de la L.
            ctk.CTkFrame(self, fg_color=self.color_turno, width=2, height=28).place(
                relx=relx, rely=rely, x=x, y=y, anchor=anchor)
            # LED + etiqueta, junto a la esquina, sin tocarla.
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
                led.configure(text_color=color if i == self._led_indice else "#222222")
            self._led_indice = (self._led_indice + 1) % len(self._leds)
        except Exception:
            pass
        self.after(450, self._parpadear_leds)

    # -- Señal análoga --------------------------------------------------
    def _crear_senal(self):
        self._senal_activa = True
        self._senal_t = 0.0
        self._senal_puntos = [17] * 114  # 680px / 6px por punto
        self.canvas_senal = tk.Canvas(
            self, width=680, height=34, bg="#050505",
            highlightthickness=1, highlightbackground=self.color_turno,
        )
        self.canvas_senal.pack(pady=(2, 4))
        self.after(80, self._actualizar_senal)

    def _actualizar_senal(self):
        if not self.winfo_exists() or not getattr(self, "_senal_activa", False):
            return
        try:
            self._senal_t += 0.35
            y = 17 + int(math.sin(self._senal_t) * 7) + random.randint(-3, 3)
            # Pico ocasional, como si algo se infiltrara.
            if random.random() < 0.06:
                y += random.choice([-13, 13])
            y = max(3, min(31, y))
            self._senal_puntos.append(y)
            self._senal_puntos.pop(0)
            coords = []
            for i, valor in enumerate(self._senal_puntos):
                coords.extend([i * 6, valor])
            self.canvas_senal.delete("all")
            self.canvas_senal.create_line(0, 17, 680, 17, fill="#222222")
            self.canvas_senal.create_line(coords, fill=self.color_turno, width=1)
        except Exception:
            pass
        self.after(70, self._actualizar_senal)

    # -- Reloj ---------------------------------------------------------
    def _actualizar_reloj(self):
        if not self.winfo_exists():
            return
        try:
            self.lbl_reloj.configure(text=datetime.now().strftime("%H:%M:%S"))
        except Exception:
            pass
        self.after(1000, self._actualizar_reloj)

    # -- Progreso y chips ----------------------------------------------
    def _set_progreso(self, valor, cargando=None):
        try:
            self.progress.set(valor)
            self.lbl_porcentaje.configure(text=f"{int(valor * 100)}%")
            if cargando:
                self.lbl_cargando.configure(text=cargando)
        except Exception:
            pass

    def _marcar_modulo(self, clave, listo=True):
        # El estado ahora vive en la cabeza que está en pantalla.
        try:
            if hasattr(self, "_trio_visible") and self._trio_visible:
                etiqueta = self._trio_estado.get(clave)
                if etiqueta is not None:
                    _c, _nombre, _rol, color, _ruta = next(c for c in self._cabezas if c[0] == clave)
                    etiqueta.configure(
                        text=f"{'LISTO ✓' if listo else '…'}",
                        text_color=color if listo else GRIS,
                    )
            elif clave == self._cabezas[self._cabeza_actual][0]:
                self.lbl_estado_solo.configure(
                    text="LISTO ✓" if listo else "DESPERTANDO…",
                    text_color=self._cabezas[self._cabeza_actual][3] if listo else GRIS,
                )
        except Exception:
            pass

    # -- Las 3 cabezas ---------------------------------------------------
    def _foto_lobo(self, clave, size, alfa=1.0):
        """Imagen del lobo con alfa 0..1 (fundido con negro), o None."""
        if Image is None:
            return None
        llave = (clave, size, alfa)
        if llave in self._fotos:
            return self._fotos[llave]
        ruta_relativa = next(c[4] for c in self._cabezas if c[0] == clave)
        bases = [
            Path(__file__).resolve().parents[2],  # SCS/ (ui/widgets/loading_frame.py)
            Path.cwd(),
            Path(__file__).resolve().parent.parent.parent,
        ]
        for base in bases:
            ruta = base / ruta_relativa
            if ruta.is_file():
                try:
                    img = Image.open(ruta).convert("RGBA")
                    img.thumbnail((size * 2, size * 2))  # OPT-P2-V1
                    if alfa < 1.0:
                        # Fundir con el mismo fondo de la pantalla (#0a0a0a),
                        # para que el cuadrado no se note durante el fade.
                        negro = Image.new("RGBA", img.size, (10, 10, 10, 255))
                        img = Image.blend(negro, img, alfa)
                    foto = ctk.CTkImage(light_image=img, dark_image=img, size=(size, size))
                    self._fotos[llave] = foto
                    return foto
                except Exception:
                    return None
        return None

    def _crear_cabezas(self):
        # Contenedor fijo en su lugar: solo y trío viven dentro,
        # así el trío no se va abajo de la terminal al aparecer.
        self.marco_cabezas = ctk.CTkFrame(self, fg_color=FONDO, width=680, height=170)
        self.marco_cabezas.pack(pady=(2, 6))
        self.marco_cabezas.pack_propagate(False)

        # Fase 1: una sola cabeza, centrada.
        self.marco_solo = ctk.CTkFrame(self.marco_cabezas, fg_color=FONDO)
        self.marco_solo.pack()
        self.lbl_cabeza_solo = ctk.CTkLabel(self.marco_solo, text="●", font=ctk.CTkFont(size=48, weight="bold"), text_color=VERDE, fg_color=FONDO)
        self.lbl_cabeza_solo.pack()
        self.lbl_nombre_solo = ctk.CTkLabel(
            self.marco_solo, text="PrimeNodeX",
            font=ctk.CTkFont(size=13, weight="bold"), text_color=VERDE,
        )
        self.lbl_nombre_solo.pack()
        self.lbl_estado_solo = ctk.CTkLabel(
            self.marco_solo, text="DESPERTANDO…",
            font=ctk.CTkFont(family="JetBrains Mono", size=10), text_color=GRIS,
        )
        self.lbl_estado_solo.pack()

        # Fase 2: las 3 juntas, con la de turno centrada y más grande.
        self.marco_trio = ctk.CTkFrame(self.marco_cabezas, fg_color=FONDO)
        self._trio_visible = False
        self._trio_imagen = {}
        self._trio_nombre = {}
        self._trio_estado = {}
        for col in range(3):
            self.marco_trio.grid_columnconfigure(col, weight=1)
        for col, (clave, nombre, rol, color, _ruta) in enumerate(self._cabezas):
            celda = ctk.CTkFrame(self.marco_trio, fg_color=FONDO)
            celda.grid(row=0, column=col, padx=12)
            img = ctk.CTkLabel(celda, text="●", font=ctk.CTkFont(size=32, weight="bold"), text_color=color, fg_color=FONDO)
            img.pack()
            nom = ctk.CTkLabel(celda, text=nombre, font=ctk.CTkFont(size=11, weight="bold"), text_color=color)
            nom.pack()
            est = ctk.CTkLabel(celda, text="…", font=ctk.CTkFont(family="JetBrains Mono", size=9), text_color=GRIS)
            est.pack()
            self._trio_imagen[clave] = img
            self._trio_nombre[clave] = nom
            self._trio_estado[clave] = est

    def _mostrar_solo(self, indice):
        if not self.winfo_exists():
            return
        self._cabeza_actual = indice
        self._fundiendo = False
        clave, nombre, _rol, color, _ruta = self._cabezas[indice]
        foto = self._foto_lobo(clave, 110, 1.0)
        if foto is not None:
            self.lbl_cabeza_solo.configure(image=foto, text="")
        else:
            self.lbl_cabeza_solo.configure(text="●", text_color=color)
        self.lbl_nombre_solo.configure(text=nombre, text_color=color)
        self.lbl_estado_solo.configure(text="DESPERTANDO…", text_color=GRIS)

    def _fundir_a(self, destino):
        """Fade out de la cabeza actual y fade in de la siguiente."""
        if self._fundiendo or destino == self._cabeza_actual:
            return
        self._fundiendo = True
        pasos = [0.6, 0.3, 0.0, 0.3, 0.6, 1.0]
        self.after(90, lambda i=0: self._paso_fundido(destino, pasos, i))

    def _paso_fundido(self, destino, pasos, i):
        if not self.winfo_exists():
            return
        if i >= len(pasos):
            self._mostrar_solo(destino)
            return
        alfa = pasos[i]
        # Mitad del fundido: cambiar a la cabeza destino.
        if i == 3:
            self._cabeza_actual = destino
            clave, nombre, _rol, color, _ruta = self._cabezas[destino]
            self.lbl_nombre_solo.configure(text=nombre, text_color=color)
            self.lbl_estado_solo.configure(text="DESPERTANDO…", text_color=GRIS)
        clave = self._cabezas[self._cabeza_actual][0]
        foto = self._foto_lobo(clave, 110, alfa)
        if foto is not None:
            self.lbl_cabeza_solo.configure(image=foto, text="")
        self.after(90, lambda: self._paso_fundido(destino, pasos, i + 1))

    def _mostrar_trio(self):
        """Las 3 cabezas juntas, con la de turno centrada, más grande."""
        if not self.winfo_exists():
            return
        self._trio_visible = True
        try:
            self.marco_solo.pack_forget()
        except Exception:
            pass
        # Orden: la de turno en el centro, las otras a los lados.
        orden = [c for c in self._cabezas if c[0] != self._clave_turno]
        claves_centro = [orden[0][0], self._clave_turno, orden[1][0]]
        for col, clave in enumerate(claves_centro):
            _c, nombre, _rol, color, _ruta = next(c for c in self._cabezas if c[0] == clave)
            es_turno = clave == self._clave_turno
            size = 120 if es_turno else 80
            alfa = 1.0 if es_turno else 0.45
            foto = self._foto_lobo(clave, size, alfa)
            img = self._trio_imagen[clave]
            if foto is not None:
                img.configure(image=foto, text="")
            # Reubicar la celda en su columna final.
            img.master.grid(row=0, column=col, padx=12)
            self._trio_nombre[clave].configure(
                text=nombre + ("  ★ EN GUARDIA" if es_turno else ""),
                text_color=color if es_turno else GRIS,
            )
            self._trio_estado[clave].configure(text="LISTO ✓", text_color=color)
        self.marco_trio.pack()
        self.update_console("SYSTEM: TRINITYOX ONLINE — 3 cabezas, 1 guardián.")

    # -- Consola ---------------------------------------------------------
    def update_console(self, text):
        # ScriptExecutor corre en un hilo: pasar la escritura al hilo de la UI.
        self.after(0, lambda t=text: self._insertar_linea(t))

    def _insertar_linea(self, text):
        if not self.winfo_exists():
            return
        texto = str(text).strip()
        if not texto:
            return
        # Color según quién habla.
        if texto.startswith("PrimeNodeX"):
            tag = "verde"
        elif texto.startswith("XentinelX"):
            tag = "morado"
        elif texto.startswith("CypherX"):
            tag = "rojo"
        elif texto.startswith("SYSTEM"):
            tag = "gris"
        else:
            tag = "gris"
        hora = datetime.now().strftime("%H:%M:%S")
        try:
            self.console.configure(state="normal")
            self.console.insert("end", f"[{hora}] ", "gris")
            self.console.insert("end", f"> {texto}\n", tag)
            self.console.see("end")
            self.console.configure(state="disabled")
        except Exception:
            pass

    def run_security_scan(self):
        # Ejecutamos el script de inicio
        self._set_progreso(0.05, "CARGANDO: SYSTEM…")
        self.update_console("SYSTEM: Initializing Security Protocol...")

        # Las 3 cabezas: una sola con fade, luego las 3 juntas.
        self.after(0, lambda: self._mostrar_solo(0))
        self.after(1500, lambda: self._fundir_a(1))
        self.after(3000, lambda: self._fundir_a(2))
        self.after(4500, self._mostrar_trio)

        ias = ["PrimeNodeX", "XentinelX", "CypherX"]
        claves = ["pnx", "xnx", "cpx"]
        progresos = [(0.20, 0.33), (0.45, 0.66), (0.80, 0.90)]

        for i, ia in enumerate(ias):
            # Mensaje de inicialización
            delay = 1500 + (i * 1500)
            inicio, fin = progresos[i]
            clave = claves[i]

            self.after(delay, lambda ia=ia, c=clave, p=inicio: (
                self._marcar_modulo(c, listo=False),
                self._set_progreso(p, f"CARGANDO: {ia.upper()} MODULE…"),
                self.update_console(f"LOADING {ia.upper()} MODULE..."),
            ))

            # Frase aleatoria de la IA
            self.after(delay + 800, lambda ia=ia, c=clave, p=fin: (
                self._marcar_modulo(c, listo=True),
                self._set_progreso(p),
                self.update_console(f"{ia}: '{PhraseManager.get_random_phrase(ia)}'"),
            ))

        # 3. Finalizar
        self.after(6000, self.start_bash_execution)

    def start_bash_execution(self):
        # Sin stub de seguridad: Cerberus no finge una
        # verificación que no corre. El sensor y los scripts
        # reales se activan en Génesis/módulos.
        self._set_progreso(0.95, "CATÁLOGO DE SCRIPTS LISTO")
        self.update_console(
            "SYSTEM: Catálogo TrinityOX listo (sin stub).")
        self.after(6500, self.finish_sequence)

    def finish_sequence(self):
        try:
            self.progress.stop()
        except Exception:
            pass
        self._senal_activa = False
        self._set_progreso(1.0, "SISTEMA LISTO — ACCESO CONCEDIDO")
        self.update_console("SYSTEM: Sistema listo. Acceso concedido.")
        # Sello final centrado, parpadeando, antes de entrar.
        self._sello = ctk.CTkFrame(
            self, fg_color=FONDO, border_width=2,
            border_color=self.color_turno, corner_radius=8,
        )
        self._sello.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(
            self._sello, text="✓  ACCESO CONCEDIDO",
            font=ctk.CTkFont(size=26, weight="bold"), text_color=self.color_turno,
        ).pack(padx=28, pady=(16, 2))
        ctk.CTkLabel(
            self._sello, text="CERBERUS  ·  3 CABEZAS, 1 GUARDIÁN",
            font=ctk.CTkFont(family="JetBrains Mono", size=11), text_color=GRIS,
        ).pack(padx=28, pady=(0, 16))
        self.after(400, lambda: self._sello.place_forget())
        self.after(700, lambda: self._sello.place(relx=0.5, rely=0.5, anchor="center"))
        self.after(1400, self.on_complete_callback)
