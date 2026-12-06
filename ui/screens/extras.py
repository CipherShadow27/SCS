# ui/screens/extras.py — Extras (antes Configuración), por pestañas
#
# Copia este archivo a ui/screens/extras.py en el repo SCS.
# No abre popup: es una pantalla dentro de la misma ventana,
# como Génesis y los módulos.
#
# Integración en ui/dashboard_frame.py (3 cambios, nada más):
#   1. Arriba, con los otros imports:
#        try:
#            from ui.screens.extras import ExtrasFrame
#        except Exception:
#            ExtrasFrame = None
#   2. En el dock, cambia ("Configuración", "settings", GRIS)
#      por ("EXTRAS", "extras", GRIS)
#   3. En show_ai_frame(), cambia el caso "settings":
#        if ai_name == "extras" and ExtrasFrame is not None:
#            frame = ExtrasFrame(self.main_area, theme=self.theme,
#                                volver=lambda: self.show_ai_frame(self._ultimo_ai))
#      y borra / deja sin uso la clase _SettingsFrame vieja, que
#      solo tenía el tema Oscuro/Claro.
#
# Pestañas, según lo definido 2026-12-05 / 2026-12-06:
#   General     — tema, idioma, sonido, backup / punto de retorno, acerca de
#   IA          — prompts por IA, temperatura, nube vs local, llave en .env,
#                 asistente sí/no, thresholds CPU/RAM, cooldown, logs
#   Herramientas— scripts de apoyo para un usuario promedio, con su
#                 descripción en una línea, si necesita sudo y si puede
#                 borrar algo. Avanzado solo detrás de "modo experto".
#                 camhawk / camphish NO van aquí: van en Laboratorio.
#   Sistema     — visor de logs, estado de Ollama, estado de red, versión
#
# Nada aquí ejecuta un script real todavía: los botones Ejecutar
# quedan marcados como "Fase de scripts". Eso es a propósito:
# primero se deja bien definido el esqueleto, luego se enchufan
# los scripts reales, como acordó el usuario el 2026-12-06.

import os
import threading
import urllib.request
from datetime import datetime
from pathlib import Path

import customtkinter as ctk

VERDE = "#00ff00"
MORADO = "#c86bff"
ROJO = "#ff3b30"
GRIS = "#aaaaaa"
FONDO = "#0a0a0a"
PANEL = "#111111"
BORDE = "#222222"

# Temperaturas acordadas en asistente_trinity_estructura.md §5.
TEMPERATURAS = {"pnx": 0.8, "xnx": 0.7, "cpx": 0.2}
COLORES_IA = {"pnx": VERDE, "xnx": MORADO, "cpx": ROJO}
NOMBRES_IA = {
    "pnx": "PrimeNodeX — Rebelde directo",
    "xnx": "XentinelX — Coqueta y geek",
    "cpx": "CypherX — Fría y calculadora",
}

# Herramientas para un usuario promedio, con descripción en una
# línea, en español normal. Regla: si no se explica en una línea,
# no va para el usuario promedio.
HERRAMIENTAS_PUBLICAS = [
    ("text2bin.sh", "Convierte texto a binario, para aprender cómo se guarda.",
     "No", "No"),
    ("hex2ansi.sh", "Convierte colores hex a ANSI. Solo como apoyo de otros scripts.",
     "No", "No"),
    ("LegacyCheck.sh", "Revisa si un USB arranca en modo Legacy o UEFI.",
     "No", "No"),
    ("ShadowUSBForge.sh", "Crea un USB booteable con una imagen ISO.",
     "No", "Sí — escribe en el USB, con confirmación antes"),
]

# Solo detrás de modo experto. scan / conx / phd son de CYP, no de
# Herramientas, y algunos necesitan sudo.
HERRAMIENTAS_AVANZADAS = [
    ("ddns-cloudflare.sh", "Actualiza tu IP en Cloudflare si tienes dominio.",
     "No", "No"),
    ("shadowgate.sh", "Abre una puerta de acceso. Explica bien qué abre antes de usarlo.",
     "Sí", "No"),
    ("scan_cypherx.sh", "Escanea puertos y servicios. Es de CypherX.",
     "Sí", "No"),
    ("conx_cypherx.sh", "Contención de firewall. Es de CypherX.",
     "Sí", "Sí — puede cortar conexiones"),
    ("phd_cypherx.sh", "Valida TOR, firewall, proxy e iptables. Es de CypherX.",
     "Sí", "No"),
]


def _raiz():
    for base in [Path(__file__).resolve().parents[2], Path.cwd()]:
        if (base / "main.py").is_file():
            return base
    return Path.cwd()


def _leer_prompt(clave):
    """Texto del prompt de una IA, si ya existe en brain/prompts/."""
    ruta = _raiz() / "brain" / "prompts" / f"{clave}.txt"
    try:
        if ruta.is_file():
            return ruta.read_text(encoding="utf-8")
    except Exception:
        pass
    return (
        f"# brain/prompts/{clave}.txt — todavía no guardado.\n"
        f"# Copia aquí el borrador de prompts_trinity_borrador.md\n"
        f"# y corrígelo con tu tono. La temperatura va en esta\n"
        f"# pestaña, no dentro del prompt.\n"
    )


class ExtrasFrame(ctk.CTkFrame):
    """Extras por pestañas, dentro de la misma ventana."""

    def __init__(self, master, theme=None, volver=None, **kwargs):
        super().__init__(master, fg_color=FONDO, **kwargs)
        self.theme = theme
        self.volver = volver
        _n, ia_turno, self.color_turno = self._turno()
        self._ia_prompt = "pnx"
        self._modo_experto = False

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Encabezado, como en Génesis y en los módulos.
        ctk.CTkLabel(
            self, text="EXTRAS",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=self.color_turno,
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(12, 0))
        ctk.CTkLabel(
            self, text="Configuración por pestañas  ·  Sin ventanas emergentes",
            font=ctk.CTkFont(size=12), text_color=GRIS,
        ).grid(row=1, column=0, sticky="w", padx=16, pady=(0, 8))

        # Pestañas: botones de fábrica, como el dock. No se usa
        # CTkTabview para que no rompa la estética.
        fila_tabs = ctk.CTkFrame(self, fg_color="transparent")
        fila_tabs.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 8))
        self._botones_tab = {}
        for texto, clave in [
            ("GENERAL", "general"), ("IA", "ia"),
            ("HERRAMIENTAS", "herramientas"), ("SISTEMA", "sistema"),
        ]:
            btn = ctk.CTkButton(
                fila_tabs, text=texto, width=150, height=32,
                fg_color="#181818", hover_color="#242424",
                border_width=1, border_color=self.color_turno,
                text_color=self.color_turno,
                font=ctk.CTkFont(family="JetBrains Mono", size=11, weight="bold"),
                command=lambda k=clave: self._mostrar_tab(k),
            )
            btn.pack(side="left", padx=(0, 8))
            self._botones_tab[clave] = btn

        # Área de contenido, una pestaña a la vez.
        self._area = ctk.CTkFrame(
            self, fg_color=PANEL, corner_radius=8,
            border_width=1, border_color=BORDE,
        )
        self._area.grid(row=3, column=0, sticky="nsew", padx=16, pady=(0, 12))
        self._area.grid_columnconfigure(0, weight=1)
        self._area.grid_rowconfigure(0, weight=1)
        self._tab_actual = None
        self._mostrar_tab("general")

        if volver is not None:
            ctk.CTkButton(
                self, text="← Volver", fg_color="transparent",
                border_width=1, border_color=self.color_turno,
                text_color=self.color_turno,
                command=volver,
            ).grid(row=4, column=0, sticky="w", padx=16, pady=(0, 12))

    # -- Utilidades ------------------------------------------------------
    def _turno(self):
        hora = datetime.now().hour
        if 6 <= hora < 12:
            return ("TURNO DIURNO", "PrimeNodeX", VERDE)
        if 12 <= hora < 19:
            return ("TURNO VESPERTINO", "XentinelX", MORADO)
        return ("TURNO NOCTURNO", "CypherX", ROJO)

    def _limpiar_area(self):
        for hijo in self._area.winfo_children():
            hijo.destroy()

    def _titulo(self, padre, texto, color=None):
        ctk.CTkLabel(
            padre, text=texto,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=color or self.color_turno,
        ).pack(anchor="w", padx=12, pady=(10, 2))

    def _nota(self, padre, texto):
        ctk.CTkLabel(
            padre, text=texto, font=ctk.CTkFont(size=11),
            text_color=GRIS, wraplength=640, justify="left",
        ).pack(anchor="w", padx=12, pady=(0, 6))

    def _fila(self, padre, etiqueta, crear_widget):
        # CORREGIDO v3: el control NO puede venir ya creado con
        # padre=cuerpo, porque entonces grid() falla con:
        # "cannot use geometry manager grid inside
        # ...ctkscrollableframe which already has slaves
        # managed by pack".
        # Por eso _fila recibe una fábrica: crear_widget(fila)
        # crea el control DENTRO de la fila, y ahí grid() sí
        # es legal. Columna 0 fija de 200 px para la etiqueta,
        # columna 1 para el control, siempre a la misma x.
        fila = ctk.CTkFrame(padre, fg_color="transparent")
        fila.pack(fill="x", padx=12, pady=4)
        fila.grid_columnconfigure(0, minsize=200)
        fila.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(
            fila, text=etiqueta, font=ctk.CTkFont(size=12),
            text_color="white", anchor="w",
        ).grid(row=0, column=0, sticky="w")
        widget = crear_widget(fila)
        widget.grid(row=0, column=1, sticky="w", padx=(8, 0))
        return fila, widget

    def _mostrar_tab(self, clave):
        self._tab_actual = clave
        for k, btn in self._botones_tab.items():
            try:
                btn.configure(
                    fg_color=self.color_turno if k == clave else "#181818",
                    text_color="black" if k == clave else self.color_turno,
                )
            except Exception:
                pass
        self._limpiar_area()
        cuerpo = ctk.CTkScrollableFrame(
            self._area, fg_color="transparent", width=720, height=360,
        )
        cuerpo.grid(row=0, column=0, sticky="nsew", padx=4, pady=4)
        cuerpo.grid_columnconfigure(0, weight=1)
        {"general": self._tab_general,
         "ia": self._tab_ia,
         "herramientas": self._tab_herramientas,
         "sistema": self._tab_sistema}[clave](cuerpo)

    # -- Pestaña General -------------------------------------------------
    def _tab_general(self, cuerpo):
        self._titulo(cuerpo, "General")
        self._nota(cuerpo, "Tema, idioma y respaldo. Nada aquí borra nada.")
        self.tema_var = ctk.StringVar(value="Oscuro")
        self._fila(cuerpo, "Tema de la aplicación", lambda f: ctk.CTkOptionMenu(
            f, variable=self.tema_var, values=["Oscuro", "Claro"],
            command=self._cambiar_tema,
        ))
        self.idioma_var = ctk.StringVar(value="Español")
        self._fila(cuerpo, "Idioma", lambda f: ctk.CTkOptionMenu(
            f, variable=self.idioma_var, values=["Español"],
        ))
        self._nota(cuerpo, "Por ahora solo Español. Otros idiomas, después.")
        self.sonido_var = ctk.BooleanVar(value=False)
        self._fila(cuerpo, "Sonido", lambda f: ctk.CTkSwitch(
            f, text="Sonido de avisos", variable=self.sonido_var))
        self._titulo(cuerpo, "Respaldo / punto de retorno")
        self._nota(
            cuerpo,
            "El punto de retorno es Timeshift, fuera de SCS. "
            "Haz el snapshot antes de cambiar código o de probar scripts.",
        )
        self.lbl_respaldo = ctk.CTkLabel(
            cuerpo, text="Último snapshot: revisa Timeshift en tu sistema.",
            font=ctk.CTkFont(family="JetBrains Mono", size=11), text_color=GRIS,
        )
        self.lbl_respaldo.pack(anchor="w", padx=12, pady=4)
        self._titulo(cuerpo, "Acerca de")
        self._nota(
            cuerpo,
            "SCS_App 0.1.0 Alpha \"Génesis\" — BigShadow Labs · TrinityOX.\n"
            "Una sola ventana: login, Cerberus, Génesis y módulos.",
        )

    def _cambiar_tema(self, valor):
        ctk.set_appearance_mode("light" if valor == "Claro" else "dark")

    # -- Pestaña IA ------------------------------------------------------
    def _tab_ia(self, cuerpo):
        self._titulo(cuerpo, "IA — diálogos y prompts")
        self._nota(
            cuerpo,
            "Cada IA tiene su propio prompt y su temperatura. "
            "PNX educa, XNX vigila, CPX defiende. La llave de API "
            "va en .env, nunca se muestra ni se sube al repo.",
        )
        # Selector de IA para ver / editar su prompt.
        fila = ctk.CTkFrame(cuerpo, fg_color="transparent")
        fila.pack(fill="x", padx=12, pady=4)
        for clave in ("pnx", "xnx", "cpx"):
            ctk.CTkButton(
                fila, text=clave.upper(), width=90,
                fg_color=COLORES_IA[clave], text_color="black",
                font=ctk.CTkFont(size=12, weight="bold"),
                command=lambda k=clave: self._cargar_prompt(k),
            ).pack(side="left", padx=(0, 8))
        self.lbl_ia = ctk.CTkLabel(
            cuerpo, text=NOMBRES_IA["pnx"],
            font=ctk.CTkFont(size=12, weight="bold"), text_color=VERDE,
        )
        self.lbl_ia.pack(anchor="w", padx=12, pady=(6, 2))
        self.txt_prompt = ctk.CTkTextbox(cuerpo, height=130, font=("JetBrains Mono", 11))
        self.txt_prompt.pack(fill="x", padx=12, pady=4)
        self._cargar_prompt("pnx")
        ctk.CTkButton(
            cuerpo, text="Guardar prompt en brain/prompts/",
            fg_color=VERDE, text_color="black",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._guardar_prompt,
        ).pack(anchor="w", padx=12, pady=6)
        self.lbl_prompt_estado = ctk.CTkLabel(
            cuerpo, text="", font=ctk.CTkFont(size=11), text_color=GRIS,
        )
        self.lbl_prompt_estado.pack(anchor="w", padx=12)

        self._titulo(cuerpo, "Temperatura por IA")
        self._nota(cuerpo, "PNX ~0.8 rebelde, XNX ~0.7 coqueta/geek, CPX ~0.2 reporte frío.")
        self._sliders_temp = {}
        for clave in ("pnx", "xnx", "cpx"):
            fila_t = ctk.CTkFrame(cuerpo, fg_color="transparent")
            fila_t.pack(fill="x", padx=12, pady=2)
            ctk.CTkLabel(
                fila_t, text=clave.upper(), width=50,
                font=ctk.CTkFont(family="JetBrains Mono", size=11),
                text_color=COLORES_IA[clave],
            ).pack(side="left")
            slider = ctk.CTkSlider(
                fila_t, from_=0, to=1, number_of_steps=20,
                progress_color=COLORES_IA[clave],
            )
            slider.set(TEMPERATURAS[clave])
            slider.pack(side="left", fill="x", expand=True, padx=8)
            self._sliders_temp[clave] = slider

        self._titulo(cuerpo, "Asistente Trinity")
        self.asistente_var = ctk.BooleanVar(value=True)
        sw = ctk.CTkSwitch(cuerpo, text="Asistente activado (avisos no invasivos)",
                           variable=self.asistente_var)
        sw.pack(anchor="w", padx=12, pady=2)
        self._nota(
            cuerpo,
            "Primero PrimeNodeX, luego XentinelX y CypherX. "
            "Un aviso a la vez, 8 s, con cooldown de 5 min por tipo.",
        )
        self.modo_var = ctk.StringVar(value="Híbrido (recomendado)")
        self._fila(cuerpo, "Nube vs local", lambda f: ctk.CTkOptionMenu(
            f, variable=self.modo_var,
            values=["Local (Ollama)", "Nube (pruebas)", "Híbrido (recomendado)"],
        ))
        self._nota(
            cuerpo,
            "Nube solo para probar personalidades, sin datos sensibles: "
            "nada de IPs reales, contraseñas, hashes ni rutas completas.",
        )
        self.umbral_cpu = ctk.StringVar(value="80")
        self._fila(cuerpo, "Avisar si CPU > (%)", lambda f: ctk.CTkEntry(
            f, textvariable=self.umbral_cpu, width=60))
        self.umbral_ram = ctk.StringVar(value="85")
        self._fila(cuerpo, "Avisar si RAM > (%)", lambda f: ctk.CTkEntry(
            f, textvariable=self.umbral_ram, width=60))
        self.cooldown_var = ctk.StringVar(value="5")
        self._fila(cuerpo, "Cooldown por tipo (min)", lambda f: ctk.CTkEntry(
            f, textvariable=self.cooldown_var, width=60))

    def _cargar_prompt(self, clave):
        self._ia_prompt = clave
        try:
            self.lbl_ia.configure(
                text=NOMBRES_IA[clave], text_color=COLORES_IA[clave])
            self.txt_prompt.delete("0.0", "end")
            self.txt_prompt.insert("0.0", _leer_prompt(clave))
        except Exception:
            pass

    def _guardar_prompt(self):
        clave = self._ia_prompt
        ruta = _raiz() / "brain" / "prompts" / f"{clave}.txt"
        try:
            ruta.parent.mkdir(parents=True, exist_ok=True)
            ruta.write_text(self.txt_prompt.get("0.0", "end"), encoding="utf-8")
            self.lbl_prompt_estado.configure(
                text=f"Guardado en brain/prompts/{clave}.txt — no se sube si tiene secretos.",
                text_color=VERDE)
        except Exception as error:
            self.lbl_prompt_estado.configure(
                text=f"No se pudo guardar: {error}", text_color=ROJO)

    # -- Pestaña Herramientas --------------------------------------------
    def _tab_herramientas(self, cuerpo):
        self._titulo(cuerpo, "Herramientas — para un usuario promedio")
        self._nota(
            cuerpo,
            "Cada script lleva su descripción en una línea, si necesita "
            "sudo y si puede borrar algo. Si no se explica en una línea, "
            "no va para el usuario promedio.",
        )
        for nombre, desc, sudo, borra in HERRAMIENTAS_PUBLICAS:
            self._tarjeta_herramienta(cuerpo, nombre, desc, sudo, borra, VERDE)
        self._titulo(cuerpo, "Avanzado — solo con modo experto")
        self.experto_var = ctk.BooleanVar(value=False)
        sw = ctk.CTkSwitch(
            cuerpo, text="Modo experto", variable=self.experto_var,
            command=lambda: self._mostrar_tab("herramientas"),
        )
        sw.pack(anchor="w", padx=12, pady=4)
        if self._modo_experto or self.experto_var.get():
            self._modo_experto = True
            for nombre, desc, sudo, borra in HERRAMIENTAS_AVANZADAS:
                self._tarjeta_herramienta(cuerpo, nombre, desc, sudo, borra, MORADO)
        else:
            self._nota(
                cuerpo,
                "Activa el modo experto para ver ddns-cloudflare, "
                "shadowgate y los scripts de CypherX (scan / conx / phd).",
            )
        self._titulo(cuerpo, "No va aquí")
        self._nota(
            cuerpo,
            "camhawk y camphish no van en Herramientas. Van en "
            "Estudio / Laboratorio, solo para estudio defensivo, "
            "solo admin, y no se distribuyen en el repo público.",
        )

    def _tarjeta_herramienta(self, cuerpo, nombre, desc, sudo, borra, color):
        tarjeta = ctk.CTkFrame(
            cuerpo, fg_color="#0a0a0a", corner_radius=8,
            border_width=1, border_color=BORDE,
        )
        tarjeta.pack(fill="x", padx=12, pady=4)
        ctk.CTkLabel(
            tarjeta, text=nombre,
            font=ctk.CTkFont(family="JetBrains Mono", size=12, weight="bold"),
            text_color=color,
        ).pack(anchor="w", padx=10, pady=(6, 0))
        ctk.CTkLabel(
            tarjeta, text=desc, font=ctk.CTkFont(size=11),
            text_color="white", wraplength=680, justify="left",
        ).pack(anchor="w", padx=10)
        ctk.CTkLabel(
            tarjeta, text=f"sudo: {sudo}  ·  puede borrar: {borra}",
            font=ctk.CTkFont(family="JetBrains Mono", size=10), text_color=GRIS,
        ).pack(anchor="w", padx=10, pady=(0, 4))
        ctk.CTkButton(
            tarjeta, text="Ejecutar — Fase de scripts", width=220,
            fg_color="transparent", border_width=1, border_color=color,
            text_color=color, state="disabled",
        ).pack(anchor="w", padx=10, pady=(0, 8))

    # -- Pestaña Sistema --------------------------------------------------
    def _tab_sistema(self, cuerpo):
        self._titulo(cuerpo, "Sistema")
        self.lbl_ollama = ctk.CTkLabel(
            cuerpo, text="Ollama: consultando…",
            font=ctk.CTkFont(family="JetBrains Mono", size=11), text_color=GRIS,
        )
        self.lbl_ollama.pack(anchor="w", padx=12, pady=2)
        self.lbl_red = ctk.CTkLabel(
            cuerpo, text="Red: consultando…",
            font=ctk.CTkFont(family="JetBrains Mono", size=11), text_color=GRIS,
        )
        self.lbl_red.pack(anchor="w", padx=12, pady=2)
        ctk.CTkButton(
            cuerpo, text="Actualizar estado",
            fg_color=self.color_turno, text_color="black",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._actualizar_sistema,
        ).pack(anchor="w", padx=12, pady=6)
        self._titulo(cuerpo, "Logs")
        self._nota(cuerpo, "Últimas líneas de logs/. El asistente solo genera log si tú lo pides (/log).")
        self.txt_logs = ctk.CTkTextbox(cuerpo, height=130, font=("JetBrains Mono", 11))
        self.txt_logs.pack(fill="x", padx=12, pady=4)
        self._cargar_logs()
        ctk.CTkLabel(
            cuerpo, text="SCS_App 0.1.0 Alpha \"Génesis\" — BigShadow Labs · TrinityOX",
            font=ctk.CTkFont(family="JetBrains Mono", size=10), text_color=GRIS,
        ).pack(anchor="w", padx=12, pady=8)
        threading.Thread(target=self._actualizar_sistema_hilo, daemon=True).start()

    def _cargar_logs(self):
        try:
            carpeta = _raiz() / "logs"
            textos = []
            if carpeta.is_dir():
                for ruta in sorted(carpeta.glob("*.log"))[-3:]:
                    try:
                        lineas = ruta.read_text(
                            encoding="utf-8", errors="ignore").splitlines()[-20:]
                        textos.append(f"== {ruta.name} ==\n" + "\n".join(lineas))
                    except Exception:
                        pass
            self.txt_logs.delete("0.0", "end")
            self.txt_logs.insert(
                "0.0", "\n\n".join(textos) if textos else "Sin logs todavía en logs/.")
        except Exception:
            pass

    def _actualizar_sistema(self):
        threading.Thread(target=self._actualizar_sistema_hilo, daemon=True).start()

    def _actualizar_sistema_hilo(self):
        ollama = "Ollama: sin conexión (127.0.0.1:11434)"
        try:
            with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=2) as r:
                if r.status == 200:
                    ollama = "Ollama: en línea (127.0.0.1:11434)"
        except Exception:
            pass
        red = "Red: sin conexión"
        try:
            with urllib.request.urlopen("https://api.ipify.org", timeout=4) as r:
                ip = r.read().decode("utf-8").strip()
                if ip:
                    red = f"Red: en línea · IP pública {ip}"
        except Exception:
            pass
        try:
            self.after(0, lambda: self.lbl_ollama.configure(
                text=ollama, text_color=VERDE if "en línea" in ollama else ROJO))
            self.after(0, lambda: self.lbl_red.configure(
                text=red, text_color=VERDE if "en línea" in red else ROJO))
        except Exception:
            pass


# Alias, por si el dashboard viejo lo busca como Configuración.
ExtrasFrameAlias = ExtrasFrame
ConfiguracionFrame = ExtrasFrame


def main():
    """Solo para probar Extras solo, sin el dashboard."""
    ctk.set_appearance_mode("dark")
    app = ctk.CTk()
    app.geometry("1000x600")
    app.title("Extras — prueba SCS_App")
    app.configure(fg_color=FONDO)
    ExtrasFrame(app, volver=lambda: app.destroy()).pack(fill="both", expand=True)
    app.mainloop()


if __name__ == "__main__":
    main()
