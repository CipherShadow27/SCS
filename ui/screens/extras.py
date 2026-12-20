# ui/screens/extras.py
# EXTRAS-ALFA-APLICADO v2 — Extras alfa cerrada (5 pestañas, una ventana).
# GENERAL / IA / HERRAMIENTAS / SISTEMA / ACERCA DE.
# Decisiones: usuario+rol SOLO en General (Génesis limpio); Acerca de
# abre la web en el navegador; IP/gateway/DNS revelados por admin se
# re-enmascaran a los 10 s; Sistema no repite el dock RED.
# Permisos: un solo punto, core.sesion.es_admin(). Sin dato = no-admin.
import ast
import os
import signal
import subprocess
import threading
import webbrowser
from datetime import datetime
from pathlib import Path

import customtkinter as ctk

try:
    from core.sonido_ia import sonar as _sonar_evento
except Exception:
    _sonar_evento = None
try:
    from core import sesion as _sesion
except Exception:
    _sesion = None
try:
    from core import extras_sistema as _sis
except Exception:
    _sis = None

VERDE, MORADO, ROJO, GRIS = "#00ff00", "#c86bff", "#ff3b30", "#aaaaaa"
FONDO, PANEL, BORDE = "#0a0a0a", "#111111", "#222222"
COLORES_IA = {"pnx": VERDE, "xnx": MORADO, "cpx": ROJO}
INFO_IA = {
    "pnx": ("PrimeNodeX", "Lógica · líder y mentor", "Nube (respaldo local)"),
    "xnx": ("XentinelX", "Visión · sentinel e intención", "Nube (respaldo local)"),
    "cpx": ("CypherX", "Defensa · guardián", "Local"),
}
HERRAMIENTAS_PUBLICAS = [
    ("scs_text2bin.sh", "Convierte texto a binario, para aprender cómo se guarda.", "No", "No"),
    ("scs_hex2ansi.sh", "Convierte colores hex a ANSI. Solo como apoyo de otros scripts.", "No", "No"),
    ("scs_legacy_check.sh", "Revisa si una ISO o USB arranca en modo Legacy o UEFI.", "No", "No"),
    ("scs_auditar_comprimidos.sh", "Revisa tus comprimidos viejos y marca los corruptos, sin descomprimir.", "No", "No — solo audita"),
    ("scs_buscar_duplicados.sh", "Busca archivos repetidos entre tus particiones y cuánto liberarías.", "No", "No — solo audita"),
    ("scs_shadow_usb_forge.sh", "Crea un USB booteable con una imagen ISO.", "Sí", "Sí — borra el USB, doble confirmación"),
    ("scs_transfer.sh", "Comparte una carpeta por tu red local en el puerto 8000.", "No", "No — en red compartida otros pueden verla"),
]
HERRAMIENTAS_LARGAS = {"scs_auditar_comprimidos.sh", "scs_buscar_duplicados.sh"}
HERRAMIENTAS_CONECTADAS = {
    "scs_text2bin.sh": ("Escribe un texto, ej. Hola lobo", None),
    "scs_hex2ansi.sh": ("Color HEX, ej. #6300FF", None),
    "scs_legacy_check.sh": ("Ruta de la ISO, ej. /home/.../kali.iso", "iso"),
}
# Avanzadas: solo admin con modo experto. Si el script no está en el
# repo, la tarjeta lo declara; nunca se inventa una ruta ejecutable.
HERRAMIENTAS_AVANZADAS = [
    ("ddns-cloudflare.sh", "Actualiza tu IP en Cloudflare si tienes dominio.", "No", "No"),
    ("shadowgate.sh", "Abre una puerta de acceso. Explica bien qué abre antes de usarlo.", "Sí", "No"),
    ("scan_cypherx.sh", "Escanea puertos y servicios. Es de CypherX.", "Sí", "No"),
    ("conx_cypherx.sh", "Contención de firewall. Es de CypherX.", "Sí", "Sí — puede cortar conexiones"),
    ("phd_cypherx.sh", "Valida TOR, firewall, proxy e iptables. Es de CypherX.", "Sí", "No"),
]
# Laboratorio: estudio defensivo, admin-only, jamás distribuido aquí.
# En alfa es vista informativa + terminal dedicada; ejecución de cada
# herramienta entra con la base de roles/Laboratorio de la beta.
LABORATORIO = [
    ("CamHawk / CamPhish", "Estudio defensivo de ingeniería social con cámara: "
     "qué ve la víctima, qué señales delatan el engaño y cómo defenderse."),
    ("L3MON / análisis Android", "Estudio defensivo de RATs Android: permisos, "
     "persistencia y señales de detección en tu propio equipo."),
    ("OSINT de laboratorio", "Consultas de estudio solo sobre datos propios o "
     "autorizados, sin envíos a terceros."),
]


def _raiz():
    for base in [Path(__file__).resolve().parents[2], Path.cwd()]:
        if (base / "main.py").is_file():
            return base
    return Path.cwd()


def _sonido(clave):
    if _sonar_evento is not None:
        try:
            _sonar_evento(clave)
        except Exception:
            pass


def _es_admin():
    try:
        return bool(_sesion and _sesion.es_admin())
    except Exception:
        return False


def _leer_sonido_env():
    try:
        for linea in (_raiz() / ".env").read_text(
                encoding="utf-8", errors="ignore").splitlines():
            linea = linea.strip()
            if linea.startswith("export "):
                linea = linea[7:].strip()
            if "=" in linea and linea.split("=", 1)[0].strip() == "SCS_SONIDO_IA":
                return linea.split("=", 1)[1].strip().strip("'\"") == "1"
    except OSError:
        pass
    return False


def _guardar_sonido_env(activo):
    ruta = _raiz() / ".env"
    nueva = "SCS_SONIDO_IA=" + ("1" if activo else "0")
    try:
        lineas = ruta.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        lineas = []
    salida, puesta = [], False
    for linea in lineas:
        limpia = linea.strip()
        if limpia.startswith("export "):
            limpia = limpia[7:].strip()
        if "=" in limpia and limpia.split("=", 1)[0].strip() == "SCS_SONIDO_IA":
            if not puesta:
                salida.append(nueva); puesta = True
            continue
        salida.append(linea)
    if not puesta:
        salida.append(nueva)
    ruta.write_text("\n".join(salida) + "\n", encoding="utf-8")


# -- Fuente única de prompts/temperaturas: brain/chat_brain.py ----------
def _chat_brain_ast():
    ruta = _raiz() / "brain" / "chat_brain.py"
    texto = ruta.read_text(encoding="utf-8")
    return ruta, texto, ast.parse(texto)


def leer_prompts_temperaturas():
    """Lee PROMPTS y TEMPERATURAS reales del chat (no brain/prompts/)."""
    _ruta, _texto, arbol = _chat_brain_ast()
    prompts, temps = {}, {}
    for nodo in arbol.body:
        if not isinstance(nodo, ast.Assign) or len(nodo.targets) != 1:
            continue
        nombre = getattr(nodo.targets[0], "id", "")
        if nombre in ("PROMPTS", "TEMPERATURAS"):
            valor = ast.literal_eval(nodo.value)
            if nombre == "PROMPTS":
                prompts = dict(valor)
            else:
                temps = dict(valor)
    if not prompts or not temps:
        raise ValueError("PROMPTS/TEMPERATURAS no encontrados en chat_brain.py")
    return prompts, temps


def guardar_prompt_temperatura(clave, prompt=None, temperatura=None):
    """Reescribe SOLO la entrada de esa IA en chat_brain.py (AST, atómico
    con respaldo .bak). Aplica a la siguiente conversación."""
    ruta, texto, arbol = _chat_brain_ast()
    lineas = texto.splitlines(keepends=True)
    cambios = []
    for nodo in arbol.body:
        if not isinstance(nodo, ast.Assign) or len(nodo.targets) != 1:
            continue
        nombre = getattr(nodo.targets[0], "id", "")
        if nombre not in ("PROMPTS", "TEMPERATURAS") \
                or not isinstance(nodo.value, ast.Dict):
            continue
        for k, v in zip(nodo.value.keys, nodo.value.values):
            if isinstance(k, ast.Constant) and k.value == clave:
                if nombre == "PROMPTS" and prompt is not None:
                    cambios.append((v, repr(prompt)))
                if nombre == "TEMPERATURAS" and temperatura is not None:
                    t = float(temperatura)
                    if not 0.0 <= t <= 1.0:
                        raise ValueError("Temperatura fuera de 0.0–1.0")
                    cambios.append((v, repr(round(t, 2))))
    if not cambios:
        raise ValueError(f"No se encontró la entrada {clave} en chat_brain.py")
    # Reemplazo por posiciones, de atrás hacia adelante.
    desplazamientos = [0]
    for linea in lineas:
        desplazamientos.append(desplazamientos[-1] + len(linea))
    for nodo_valor, nuevo in sorted(
            cambios, key=lambda c: (c[0].lineno, c[0].col_offset),
            reverse=True):
        ini = desplazamientos[nodo_valor.lineno - 1] + nodo_valor.col_offset
        fin = (desplazamientos[nodo_valor.end_lineno - 1]
               + nodo_valor.end_col_offset)
        texto = texto[:ini] + nuevo + texto[fin:]
    ast.parse(texto)  # nunca dejar el chat roto
    respaldo = ruta.with_suffix(".py.bak-extras")
    respaldo.write_text(ruta.read_text(encoding="utf-8"), encoding="utf-8")
    temporal = ruta.with_suffix(".py.tmp-extras")
    temporal.write_text(texto, encoding="utf-8")
    temporal.replace(ruta)
    # Si el módulo ya está cargado, actualizar en memoria también.
    try:
        import brain.chat_brain as cb
        if prompt is not None:
            cb.PROMPTS[clave] = prompt
        if temperatura is not None:
            cb.TEMPERATURAS[clave] = round(float(temperatura), 2)
    except Exception:
        pass


class ExtrasFrame(ctk.CTkFrame):
    def __init__(self, master, theme=None, volver=None, asistente=None,
                 **kwargs):
        super().__init__(master, fg_color=FONDO, **kwargs)
        self.theme, self.volver, self.asistente = theme, volver, asistente
        self.color_turno = self._turno()[2]
        self._ia_prompt = "pnx"
        self._modo_experto = False
        self._proc_herramienta = None
        self._token_sistema = 0
        self._base_trafico = None
        self._datos = {}
        self._revelado = _sis.ReveladoTemporal() if _sis else None
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)
        ctk.CTkLabel(self, text="EXTRAS",
                     font=ctk.CTkFont(size=22, weight="bold"),
                     text_color=self.color_turno).grid(
            row=0, column=0, sticky="w", padx=16, pady=(12, 0))
        ctk.CTkLabel(self, text="Configuración por pestañas · Sin ventanas emergentes",
                     font=ctk.CTkFont(size=12), text_color=GRIS).grid(
            row=1, column=0, sticky="w", padx=16, pady=(0, 8))
        fila = ctk.CTkFrame(self, fg_color="transparent")
        fila.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 8))
        self._botones_tab = {}
        for texto, clave in [("GENERAL", "general"), ("IA", "ia"),
                             ("HERRAMIENTAS", "herramientas"),
                             ("SISTEMA", "sistema"),
                             ("ACERCA DE", "acerca")]:
            btn = ctk.CTkButton(
                fila, text=texto, width=140, height=32, fg_color="#181818",
                hover_color="#242424", border_width=1,
                border_color=self.color_turno, text_color=self.color_turno,
                font=ctk.CTkFont(family="JetBrains Mono", size=11, weight="bold"),
                command=lambda k=clave: self._mostrar_tab(k))
            btn.pack(side="left", padx=(0, 8))
            self._botones_tab[clave] = btn
        self._area = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=8,
                                  border_width=1, border_color=BORDE)
        self._area.grid(row=3, column=0, sticky="nsew", padx=16, pady=(0, 12))
        self._area.grid_columnconfigure(0, weight=1)
        self._tab_actual = None
        self._mostrar_tab("general")
        if volver is not None:
            ctk.CTkButton(self, text="← Volver", fg_color="transparent",
                          border_width=1, border_color=self.color_turno,
                          text_color=self.color_turno, command=volver).grid(
                row=4, column=0, sticky="w", padx=16, pady=(0, 12))
        self.bind("<Destroy>", self._al_destruir)

    def _al_destruir(self, _evento=None):
        self._token_sistema += 1

    def _turno(self):
        hora = datetime.now().hour
        if 6 <= hora < 12:
            return ("TURNO DIURNO", "pnx", VERDE)
        if 12 <= hora < 19:
            return ("TURNO VESPERTINO", "xnx", MORADO)
        return ("TURNO NOCTURNO", "cpx", ROJO)

    def _titulo(self, padre, texto, color=None):
        ctk.CTkLabel(padre, text=texto, font=ctk.CTkFont(size=14, weight="bold"),
                     text_color=color or self.color_turno).pack(
            anchor="w", padx=12, pady=(10, 2))

    def _nota(self, padre, texto):
        ctk.CTkLabel(padre, text=texto, font=ctk.CTkFont(size=11),
                     text_color=GRIS, wraplength=680, justify="left").pack(
            anchor="w", padx=12, pady=(0, 6))

    def _mostrar_tab(self, clave):
        self._token_sistema += 1  # detiene refrescos de la pestaña anterior
        if self._revelado:
            self._revelado.ocultar()
        self._tab_actual = clave
        for k, btn in self._botones_tab.items():
            try:
                btn.configure(
                    fg_color=self.color_turno if k == clave else "#181818",
                    text_color="black" if k == clave else self.color_turno)
            except Exception:
                pass
        for hijo in self._area.winfo_children():
            hijo.destroy()
        if clave == "herramientas":
            self._area.grid_rowconfigure(0, weight=0)
            self._area.grid_rowconfigure(1, weight=1)
            marco = ctk.CTkFrame(self._area, fg_color="transparent")
            marco.grid(row=0, column=0, sticky="ew", padx=8, pady=(8, 4))
            marco.grid_columnconfigure(0, weight=1)
            self.lbl_terminal = ctk.CTkLabel(
                marco, text="TERMINAL DE HERRAMIENTAS",
                font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
                text_color=GRIS)
            self.lbl_terminal.grid(row=0, column=0, sticky="w")
            self.salida_herramientas = ctk.CTkTextbox(
                marco, height=150, font=("JetBrains Mono", 12),
                fg_color="black", text_color="white",
                border_width=1, border_color=BORDE)
            self.salida_herramientas.grid(row=1, column=0, sticky="ew")
            self.salida_herramientas.insert(
                "0.0", "Terminal de herramientas. Escribe el dato en una "
                       "tarjeta y pulsa Ejecutar.\n")
            self.salida_herramientas.configure(state="disabled")
            self._boton_cancelar = ctk.CTkButton(
                marco, text="Cancelar proceso", width=160, fg_color="transparent",
                border_width=1, border_color=ROJO, text_color=ROJO,
                state="disabled", command=self._cancelar_herramienta)
            self._boton_cancelar.grid(row=2, column=0, sticky="e", pady=(4, 0))
            cuerpo = ctk.CTkScrollableFrame(self._area, fg_color="transparent",
                                            width=720, height=300)
            cuerpo.grid(row=1, column=0, sticky="nsew", padx=4, pady=4)
        else:
            self._area.grid_rowconfigure(0, weight=1)
            self._area.grid_rowconfigure(1, weight=0)
            cuerpo = ctk.CTkScrollableFrame(self._area, fg_color="transparent",
                                            width=720, height=360)
            cuerpo.grid(row=0, column=0, sticky="nsew", padx=4, pady=4)
        cuerpo.grid_columnconfigure(0, weight=1)
        {"general": self._tab_general, "ia": self._tab_ia,
         "herramientas": self._tab_herramientas,
         "sistema": self._tab_sistema,
         "acerca": self._tab_acerca}[clave](cuerpo)

    # -- GENERAL ----------------------------------------------------------
    def _tab_general(self, cuerpo):
        self._titulo(cuerpo, "General")
        self._titulo(cuerpo, "Sesión")
        usuario = (_sesion.usuario() if _sesion else None) or "NO VALIDADO"
        rol = _sesion.rol() if _sesion else "NO VALIDADO"
        ctk.CTkLabel(cuerpo, text=f"Usuario: {usuario}   ·   Rol: {rol}",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color=VERDE if _es_admin() else "white").pack(
            anchor="w", padx=12, pady=4)
        self._nota(cuerpo, "El usuario solo se muestra aquí, no en Génesis: "
                           "privacidad si alguien ve la pantalla principal.")
        self._titulo(cuerpo, "Sonido de la Trinity")
        self.sonido_var = ctk.BooleanVar(value=_leer_sonido_env())
        ctk.CTkSwitch(cuerpo, text="Sonido de avisos",
                      variable=self.sonido_var,
                      command=self._cambiar_sonido).pack(
            anchor="w", padx=12, pady=4)
        self._titulo(cuerpo, "Bandeja del sistema")
        ctk.CTkButton(cuerpo, text="Minimizar a bandeja (beta)",
                      fg_color="transparent", border_width=1,
                      border_color=self.color_turno,
                      text_color=self.color_turno,
                      command=self._bandeja_beta).pack(
            anchor="w", padx=12, pady=4)
        self.lbl_bandeja = ctk.CTkLabel(cuerpo, text="", font=ctk.CTkFont(size=11),
                                        text_color=GRIS, wraplength=680,
                                        justify="left")
        self.lbl_bandeja.pack(anchor="w", padx=12)
        self._titulo(cuerpo, "Respaldo / punto de retorno")
        self._nota(cuerpo, "El punto de retorno es Timeshift, fuera de SCS. "
                           "Haz el snapshot antes de cambiar código o probar scripts.")

    def _cambiar_sonido(self):
        try:
            _guardar_sonido_env(bool(self.sonido_var.get()))
        except OSError:
            pass

    def _bandeja_beta(self):
        texto = ("Estamos en fase beta: la bandeja funcional se habilita "
                 "pronto. Por ahora SCS cierra normal.")
        _sonido("alerta")
        clave = self._turno()[1]
        if self.asistente is not None:
            try:
                self.asistente.avisar("bandeja_beta", texto, ia=clave,
                                      sin_cooldown=True)
                return
            except Exception:
                pass
        self.lbl_bandeja.configure(text=texto)

    # -- IA ---------------------------------------------------------------
    def _tab_ia(self, cuerpo):
        admin = _es_admin()
        self._titulo(cuerpo, "IA — TrinityOX")
        self._nota(cuerpo, "La información no se esconde; la modificación se "
                           "protege. La llave de API va en .env y nunca se muestra.")
        try:
            self._prompts, self._temps = leer_prompts_temperaturas()
        except Exception as error:
            self._prompts, self._temps = {}, {}
            self._nota(cuerpo, f"NO VALIDADO: no se pudo leer chat_brain.py ({error})")
        for clave in ("pnx", "xnx", "cpx"):
            nombre, rol, modo = INFO_IA[clave]
            tarjeta = ctk.CTkFrame(cuerpo, fg_color="#0a0a0a", corner_radius=8,
                                   border_width=1, border_color=COLORES_IA[clave])
            tarjeta.pack(fill="x", padx=12, pady=4)
            ctk.CTkLabel(tarjeta, text=f"{nombre} · {rol}",
                         font=ctk.CTkFont(size=13, weight="bold"),
                         text_color=COLORES_IA[clave]).pack(
                anchor="w", padx=10, pady=(6, 0))
            ctk.CTkLabel(tarjeta, text=f"Modo: {modo} · Temperatura: "
                                       f"{self._temps.get(clave, 'NO VALIDADO')}",
                         font=ctk.CTkFont(size=11), text_color="white").pack(
                anchor="w", padx=10, pady=(0, 6))
        self._titulo(cuerpo, "Temperatura por IA")
        self._sliders_temp, self._lbl_temp = {}, {}
        for clave in ("pnx", "xnx", "cpx"):
            fila = ctk.CTkFrame(cuerpo, fg_color="transparent")
            fila.pack(fill="x", padx=12, pady=2)
            ctk.CTkLabel(fila, text=clave.upper(), width=50,
                         font=ctk.CTkFont(family="JetBrains Mono", size=11),
                         text_color=COLORES_IA[clave]).pack(side="left")
            slider = ctk.CTkSlider(
                fila, from_=0, to=1, number_of_steps=20,
                progress_color=COLORES_IA[clave],
                state="normal" if admin else "disabled",
                command=lambda v, k=clave: self._lbl_temp[k].configure(
                    text=f"{float(v):.2f}"))
            slider.set(float(self._temps.get(clave, 0.5)))
            slider.pack(side="left", fill="x", expand=True, padx=8)
            self._sliders_temp[clave] = slider
            lbl = ctk.CTkLabel(fila, text=f"{float(self._temps.get(clave, 0)):.2f}",
                               width=40, font=ctk.CTkFont(size=11),
                               text_color="white")
            lbl.pack(side="left")
            self._lbl_temp[clave] = lbl
        if admin:
            ctk.CTkButton(cuerpo, text="Guardar temperaturas",
                          fg_color=self.color_turno, text_color="black",
                          font=ctk.CTkFont(size=12, weight="bold"),
                          command=self._guardar_temperaturas).pack(
                anchor="w", padx=12, pady=6)
        else:
            self._nota(cuerpo, "Temperaturas en solo lectura: modificarlas "
                               "requiere máximos permisos.")
        self._titulo(cuerpo, "Prompt de la IA")
        if not admin:
            self._nota(cuerpo, "El prompt solo se muestra con máximos permisos: "
                               "revelarlo daría ventaja a quien quiera engañar "
                               "a la Trinity. La información pública está arriba.")
            return
        fila = ctk.CTkFrame(cuerpo, fg_color="transparent")
        fila.pack(fill="x", padx=12, pady=4)
        for clave in ("pnx", "xnx", "cpx"):
            ctk.CTkButton(fila, text=clave.upper(), width=90,
                          fg_color=COLORES_IA[clave], text_color="black",
                          font=ctk.CTkFont(size=12, weight="bold"),
                          command=lambda k=clave: self._cargar_prompt(k)).pack(
                side="left", padx=(0, 8))
        self.lbl_ia = ctk.CTkLabel(cuerpo, text=INFO_IA["pnx"][0],
                                   font=ctk.CTkFont(size=12, weight="bold"),
                                   text_color=VERDE)
        self.lbl_ia.pack(anchor="w", padx=12, pady=(6, 2))
        self.txt_prompt = ctk.CTkTextbox(cuerpo, height=160,
                                         font=("JetBrains Mono", 11))
        self.txt_prompt.pack(fill="x", padx=12, pady=4)
        self._cargar_prompt("pnx")
        ctk.CTkButton(cuerpo, text="Guardar prompt (fuente única: chat_brain.py)",
                      fg_color=VERDE, text_color="black",
                      font=ctk.CTkFont(size=12, weight="bold"),
                      command=self._guardar_prompt).pack(
            anchor="w", padx=12, pady=6)
        self.lbl_prompt_estado = ctk.CTkLabel(cuerpo, text="",
                                              font=ctk.CTkFont(size=11),
                                              text_color=GRIS, wraplength=680,
                                              justify="left")
        self.lbl_prompt_estado.pack(anchor="w", padx=12)

    def _cargar_prompt(self, clave):
        self._ia_prompt = clave
        self.lbl_ia.configure(text=INFO_IA[clave][0],
                              text_color=COLORES_IA[clave])
        self.txt_prompt.delete("0.0", "end")
        self.txt_prompt.insert("0.0", self._prompts.get(clave, "NO VALIDADO"))

    def _guardar_prompt(self):
        if not _es_admin():
            return
        try:
            guardar_prompt_temperatura(
                self._ia_prompt,
                prompt=self.txt_prompt.get("0.0", "end").strip())
            self._prompts, self._temps = leer_prompts_temperaturas()
            self.lbl_prompt_estado.configure(
                text="Guardado en brain/chat_brain.py. Aplica a la siguiente "
                     "conversación de esta IA; las otras dos no cambian.",
                text_color=VERDE)
        except Exception as error:
            self.lbl_prompt_estado.configure(
                text=f"NO VALIDADO: no se guardó ({error})", text_color=ROJO)

    def _guardar_temperaturas(self):
        if not _es_admin():
            return
        try:
            for clave, slider in self._sliders_temp.items():
                guardar_prompt_temperatura(clave, temperatura=slider.get())
            self._prompts, self._temps = leer_prompts_temperaturas()
            self._mostrar_tab("ia")
        except Exception:
            pass

    # -- HERRAMIENTAS -----------------------------------------------------
    def _tab_herramientas(self, cuerpo):
        admin = _es_admin()
        self._titulo(cuerpo, "Herramientas — para un usuario promedio")
        self._nota(cuerpo, "Cada script lleva su descripción en una línea, si "
                           "necesita sudo y si puede borrar algo.")
        for nombre, desc, sudo, borra in HERRAMIENTAS_PUBLICAS:
            self._tarjeta_herramienta(cuerpo, nombre, desc, sudo, borra, VERDE)
        self._titulo(cuerpo, "Modo experto / Laboratorio")
        if not admin:
            self._nota(cuerpo, "El Laboratorio se ejecuta solo con máximos "
                               "permisos. Vista informativa:")
            for nombre, desc in LABORATORIO:
                self._tarjeta_informativa(cuerpo, nombre, desc)
            return
        self.experto_var = ctk.BooleanVar(value=self._modo_experto)
        ctk.CTkSwitch(cuerpo, text="Modo experto", variable=self.experto_var,
                      command=self._alternar_experto).pack(
            anchor="w", padx=12, pady=4)
        if not self._modo_experto:
            self._nota(cuerpo, "Activa el modo experto para las herramientas "
                               "avanzadas y el Laboratorio.")
            return
        for nombre, desc, sudo, borra in HERRAMIENTAS_AVANZADAS:
            self._tarjeta_herramienta(cuerpo, nombre, desc, sudo, borra,
                                      MORADO, avanzada=True)
        self._titulo(cuerpo, "Laboratorio — estudio defensivo (admin)")
        self._nota(cuerpo, "Terminal de laboratorio dedicada arriba: misma "
                           "salida limpia y mismo Cancelar proceso. La "
                           "ejecución de cada herramienta de estudio entra "
                           "con la base de roles de la beta; nunca se "
                           "distribuyen en el repo público.")
        for nombre, desc in LABORATORIO:
            self._tarjeta_informativa(cuerpo, nombre, desc, laboratorio=True)

    def _alternar_experto(self):
        self._modo_experto = bool(self.experto_var.get())
        if self._modo_experto:
            self.lbl_terminal.configure(text="TERMINAL DE LABORATORIO")
            self._escribir_salida(
                "Terminal de laboratorio. Estudio defensivo, solo admin.\n",
                limpiar=True)
        self._mostrar_tab("herramientas")
        if self._modo_experto:
            self.lbl_terminal.configure(text="TERMINAL DE LABORATORIO")

    def _tarjeta_informativa(self, cuerpo, nombre, desc, laboratorio=False):
        tarjeta = ctk.CTkFrame(cuerpo, fg_color="#0a0a0a", corner_radius=8,
                               border_width=1, border_color=BORDE)
        tarjeta.pack(fill="x", padx=12, pady=4)
        ctk.CTkLabel(tarjeta, text=nombre,
                     font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=MORADO if laboratorio else "white").pack(
            anchor="w", padx=10, pady=(6, 0))
        lbl = ctk.CTkLabel(tarjeta, text="", font=ctk.CTkFont(size=11),
                           text_color="white", wraplength=680, justify="left")
        ctk.CTkButton(tarjeta, text="Ver qué hace", width=140,
                      fg_color="transparent", border_width=1,
                      border_color=MORADO, text_color=MORADO,
                      command=lambda: lbl.configure(text=desc)).pack(
            anchor="w", padx=10, pady=(2, 2))
        lbl.pack(anchor="w", padx=10, pady=(0, 6))

    def _tarjeta_herramienta(self, cuerpo, nombre, desc, sudo, borra, color,
                             avanzada=False):
        tarjeta = ctk.CTkFrame(cuerpo, fg_color="#0a0a0a", corner_radius=8,
                               border_width=1, border_color=BORDE)
        tarjeta.pack(fill="x", padx=12, pady=4)
        ctk.CTkLabel(tarjeta, text=nombre,
                     font=ctk.CTkFont(family="JetBrains Mono", size=12,
                                      weight="bold"),
                     text_color=color).pack(anchor="w", padx=10, pady=(6, 0))
        ctk.CTkLabel(tarjeta, text=desc, font=ctk.CTkFont(size=11),
                     text_color="white", wraplength=680, justify="left").pack(
            anchor="w", padx=10)
        ctk.CTkLabel(tarjeta, text=f"sudo: {sudo} · puede borrar: {borra}",
                     font=ctk.CTkFont(family="JetBrains Mono", size=10),
                     text_color=GRIS).pack(anchor="w", padx=10, pady=(0, 4))
        if nombre == "scs_shadow_usb_forge.sh":
            self._tarjeta_usbforge(tarjeta, color)
        elif nombre == "scs_transfer.sh":
            fila = ctk.CTkFrame(tarjeta, fg_color="transparent")
            fila.pack(fill="x", padx=10, pady=(0, 8))
            for etiqueta, modo in [("Iniciar", "iniciar"),
                                   ("Detener", "detener"),
                                   ("Estado", "estado")]:
                ctk.CTkButton(fila, text=etiqueta, width=110,
                              fg_color="transparent", border_width=1,
                              border_color=ROJO if modo == "iniciar" else color,
                              text_color=ROJO if modo == "iniciar" else color,
                              command=lambda m=modo: self._ejecutar_simple(
                                  "scs_transfer.sh", [m])).pack(
                    side="left", padx=(0, 8))
        elif nombre in HERRAMIENTAS_LARGAS:
            ctk.CTkButton(tarjeta, text="Ejecutar auditoría (puede tardar)",
                          width=300, fg_color="transparent", border_width=1,
                          border_color=color, text_color=color,
                          command=lambda n=nombre: self._ejecutar_auditoria(n)).pack(
                anchor="w", padx=10, pady=(0, 8))
        elif nombre in HERRAMIENTAS_CONECTADAS:
            placeholder, modo = HERRAMIENTAS_CONECTADAS[nombre]
            fila = ctk.CTkFrame(tarjeta, fg_color="transparent")
            fila.pack(fill="x", padx=10, pady=(0, 8))
            entrada = ctk.CTkEntry(fila, placeholder_text=placeholder)
            entrada.pack(side="left", fill="x", expand=True, padx=(0, 8))
            ctk.CTkButton(fila, text="Ejecutar", width=120,
                          fg_color="transparent", border_width=1,
                          border_color=color, text_color=color,
                          command=lambda n=nombre, e=entrada, m=modo:
                          self._ejecutar_herramienta(n, e.get(), m)).pack(
                side="left")
        elif avanzada:
            existe = self._ruta_script(nombre) is not None
            ctk.CTkButton(
                tarjeta,
                text="Ejecutar" if existe else "NO VALIDADO: script no presente",
                width=300, fg_color="transparent", border_width=1,
                border_color=color, text_color=color,
                state="normal" if existe else "disabled",
                command=lambda n=nombre: self._ejecutar_simple(n, [])).pack(
                anchor="w", padx=10, pady=(0, 8))
        else:
            ctk.CTkButton(tarjeta, text="Ejecutar — siguiente fase", width=220,
                          fg_color="transparent", border_width=1,
                          border_color=color, text_color=color,
                          state="disabled").pack(anchor="w", padx=10, pady=(0, 8))

    def _tarjeta_usbforge(self, tarjeta, color):
        self._usb_confirmando = False
        entrada_iso = ctk.CTkEntry(
            tarjeta, placeholder_text="Ruta de la ISO, ej. /ruta/kali.iso")
        entrada_iso.pack(fill="x", padx=10, pady=(0, 6))
        fila = ctk.CTkFrame(tarjeta, fg_color="transparent")
        fila.pack(fill="x", padx=10, pady=(0, 8))
        entrada_disp = ctk.CTkEntry(fila, placeholder_text="USB completo, ej. /dev/sdb")
        entrada_disp.pack(side="left", fill="x", expand=True, padx=(0, 8))
        ctk.CTkButton(fila, text="Listar discos", width=130,
                      fg_color="transparent", border_width=1,
                      border_color=color, text_color=color,
                      command=lambda: self._ejecutar_simple(
                          "scs_shadow_usb_forge.sh", ["listar"])).pack(
            side="left", padx=(0, 8))
        self._boton_grabar = ctk.CTkButton(
            fila, text="Grabar USB", width=130, fg_color="transparent",
            border_width=1, border_color=ROJO, text_color=ROJO,
            command=lambda: self._grabar_usb(entrada_iso.get(),
                                              entrada_disp.get()))
        self._boton_grabar.pack(side="left")

    def _ruta_script(self, nombre):
        for carpeta in ("ext", "cpx", "pnx", "xnx"):
            ruta = _raiz() / "TrinityOX" / carpeta / nombre
            if ruta.is_file():
                return ruta
        ruta = Path("/bsl-sctx/SCS/TrinityOX/ext") / nombre
        return ruta if ruta.is_file() else None

    def _grabar_usb(self, iso, disp):
        iso, disp = (iso or "").strip(), (disp or "").strip()
        if not iso or not disp:
            self._escribir_salida("> Escribe la ruta de la ISO y el USB.\n",
                                  limpiar=True)
            return
        if not self._usb_confirmando:
            self._usb_confirmando = True
            self._boton_grabar.configure(text="Confirmar: BORRAR USB")
            self._escribir_salida(
                f"> ATENCIÓN: se borrará TODO {disp} para grabar {iso}.\n"
                "> Pulsa 'Confirmar: BORRAR USB' para seguir.\n", limpiar=True)
            return
        self._usb_confirmando = False
        self._boton_grabar.configure(text="Grabar USB")
        ruta = self._ruta_script("scs_shadow_usb_forge.sh")
        if ruta is None:
            self._escribir_salida("> [!!] No encontrado: scs_shadow_usb_forge.sh\n",
                                  limpiar=True)
            return
        self._escribir_salida("> Confirmado. Esperando pkexec...\n", limpiar=True)
        threading.Thread(target=self._hilo_proceso, args=(
            ["pkexec", "bash", str(ruta), "grabar", iso, disp, "--confirmar"],),
            daemon=True).start()

    def _ejecutar_simple(self, nombre, args_extra):
        ruta = self._ruta_script(nombre)
        if ruta is None:
            self._escribir_salida(f"> [!!] No encontrado: {nombre}\n", limpiar=True)
            return
        self._escribir_salida(f"> Ejecutando {nombre} {' '.join(args_extra)} ...\n",
                              limpiar=True)
        threading.Thread(target=self._hilo_proceso,
                         args=(["bash", str(ruta)] + args_extra,),
                         daemon=True).start()

    def _ejecutar_auditoria(self, nombre):
        ruta = self._ruta_script(nombre)
        if ruta is None:
            self._escribir_salida(f"> [!!] No encontrado: {nombre}\n", limpiar=True)
            return
        self._escribir_salida(f"> Ejecutando {nombre} ... solo audita.\n",
                              limpiar=True)
        threading.Thread(target=self._hilo_proceso,
                         args=(["bash", str(ruta)],), daemon=True).start()

    def _ejecutar_herramienta(self, nombre, dato, modo):
        dato = (dato or "").strip()
        if not dato:
            self._escribir_salida(f"> Escribe un dato para {nombre} primero.\n")
            return
        ruta = self._ruta_script(nombre)
        if ruta is None:
            self._escribir_salida(f"> [!!] No encontrado: {nombre}\n")
            return
        args = ["bash", str(ruta)] + ([modo] if modo else []) + [dato]
        self._escribir_salida(f"> Ejecutando {nombre} ...\n", limpiar=True)
        threading.Thread(target=self._hilo_proceso, args=(args,),
                         daemon=True).start()

    def _hilo_proceso(self, args):
        try:
            env = dict(os.environ); env["SCS_APP"] = "1"
            proc = subprocess.Popen(args, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT,
                                    stdin=subprocess.DEVNULL, text=True,
                                    env=env, start_new_session=True)
            self._proc_herramienta = proc
            self.after(0, lambda: self._estado_cancelar(True))
            for linea in proc.stdout:
                self.after(0, lambda l=linea: self._escribir_salida(l))
            proc.wait()
            self._proc_herramienta = None
            self.after(0, lambda: self._estado_cancelar(False))
            if proc.returncode == 0:
                _sonido("fin")
            elif proc.returncode is not None:
                self.after(0, lambda c=proc.returncode: self._escribir_salida(
                    f"> Proceso terminado con código {c}.\n"))
        except Exception as error:
            self.after(0, lambda: self._escribir_salida(f"[!!] Error: {error}\n"))

    def _estado_cancelar(self, activo):
        boton = getattr(self, "_boton_cancelar", None)
        if boton is not None and boton.winfo_exists():
            boton.configure(state="normal" if activo else "disabled")

    def _cancelar_herramienta(self):
        proc = self._proc_herramienta
        if proc is None or proc.poll() is not None:
            return
        self._escribir_salida("> Cancelando proceso...\n")
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        except Exception:
            try:
                proc.terminate()
            except Exception:
                pass

    def _escribir_salida(self, texto, limpiar=False):
        texto = "".join(c for c in texto if ord(c) <= 0xFFFF and ord(c) != 0xFE0F)
        caja = getattr(self, "salida_herramientas", None)
        if caja is None or not caja.winfo_exists():
            return
        caja.configure(state="normal")
        if limpiar:
            caja.delete("0.0", "end")
        caja.insert("end", texto)
        caja.see("end")
        caja.configure(state="disabled")

    # -- SISTEMA ----------------------------------------------------------
    def _tab_sistema(self, cuerpo):
        self._titulo(cuerpo, "Sistema")
        self._nota(cuerpo, "Sin repetir el dock: aquí va lo que el dock no "
                           "muestra. Dato ilegible = NO VALIDADO.")
        self.lbl_estado_ia = ctk.CTkLabel(
            cuerpo, text="IA nube/local: consultando…",
            font=ctk.CTkFont(family="JetBrains Mono", size=11), text_color=GRIS)
        self.lbl_estado_ia.pack(anchor="w", padx=12, pady=2)
        self.lbl_datos = ctk.CTkLabel(
            cuerpo, text="Consultando sistema…",
            font=ctk.CTkFont(family="JetBrains Mono", size=11),
            text_color="white", justify="left")
        self.lbl_datos.pack(anchor="w", padx=12, pady=4)
        fila = ctk.CTkFrame(cuerpo, fg_color="transparent")
        fila.pack(fill="x", padx=12, pady=4)
        ctk.CTkButton(fila, text="Actualizar ahora", width=160,
                      fg_color=self.color_turno, text_color="black",
                      font=ctk.CTkFont(size=12, weight="bold"),
                      command=self._refrescar_sistema).pack(side="left", padx=(0, 8))
        if _es_admin():
            ctk.CTkButton(fila, text="Revelar IP/gateway/DNS (10 s)", width=230,
                          fg_color="transparent", border_width=1,
                          border_color=ROJO, text_color=ROJO,
                          command=self._revelar_temporal).pack(side="left")
        self._titulo(cuerpo, "Logs (se actualizan solos)")
        self.lbl_logs_hora = ctk.CTkLabel(
            cuerpo, text="", font=ctk.CTkFont(size=10), text_color=GRIS)
        self.lbl_logs_hora.pack(anchor="w", padx=12)
        self.txt_logs = ctk.CTkTextbox(cuerpo, height=150,
                                       font=("JetBrains Mono", 11))
        self.txt_logs.pack(fill="x", padx=12, pady=4)
        self._refrescar_sistema()
        self._programar_refresco()

    def _programar_refresco(self):
        token = self._token_sistema
        def tick():
            if token != self._token_sistema or self._tab_actual != "sistema":
                return
            self._refrescar_sistema()
            self.after(5000, tick)
        self.after(5000, tick)

    def _revelar_temporal(self):
        if not _es_admin() or not self._revelado:
            return
        self._revelado.revelar()
        self._pintar_datos()
        token = self._token_sistema
        def ocultar():
            if self._revelado:
                self._revelado.ocultar()
            if token == self._token_sistema and self._tab_actual == "sistema":
                self._pintar_datos()
        self.after(_sis.REVELADO_SEGUNDOS * 1000, ocultar)

    def _refrescar_sistema(self):
        token = self._token_sistema
        def hilo():
            if _sis is None:
                return
            datos = _sis.datos_sistema(_raiz(), self._base_trafico)
            nube, local = _sis.estado_ia(_raiz())
            logs = _sis.leer_logs(_raiz())
            def pintar():
                if token != self._token_sistema \
                        or self._tab_actual != "sistema":
                    return
                self._datos = datos
                self._base_trafico = datos.get("base_trafico")
                self.lbl_estado_ia.configure(
                    text=f"IA nube (PNX/XNX): {nube} · IA local (CPX/Ollama): {local}",
                    text_color=VERDE if "en línea" in nube + local else GRIS)
                self._pintar_datos()
                self.txt_logs.delete("0.0", "end")
                self.txt_logs.insert("0.0", logs)
                self.txt_logs.see("end")
                self.lbl_logs_hora.configure(
                    text=f"Última actualización: {datetime.now():%H:%M:%S}")
            try:
                self.after(0, pintar)
            except Exception:
                pass
        threading.Thread(target=hilo, daemon=True).start()

    def _pintar_datos(self):
        d = self._datos
        if not d or not hasattr(self, "lbl_datos"):
            return
        admin = _es_admin()
        mostrar = (self._revelado.mostrar if admin and self._revelado
                   else _sis.enmascarar_ip)
        lineas = [
            f"Interfaz activa: {d['interfaz']}",
            f"Gateway: {mostrar(d['gateway'])} · DNS: {mostrar(d['dns'])}",
            f"Latencia a gateway: {d['latencia']}",
            f"Tráfico de la sesión: {d['trafico']}",
            f"Puertos en escucha: {d['puertos']}",
        ]
        if admin and d.get("puertos_detalle"):
            lineas.append("Detalle puertos: "
                          + ", ".join(d["puertos_detalle"][:12]))
        lineas += [
            f"Firewall UFW: {d['ufw']}",
            f"Servicios fallidos: {d['servicios_fallidos']}",
            f"Uptime: {d['uptime']} · Kernel: {d['kernel']}",
            f"Disco: {d['disco']}",
            f"RAM: {d['ram']}",
            f"Actualizaciones pendientes: {d['actualizaciones']}",
            f"IP pública: {mostrar(d['ip_publica'])}",
        ]
        self.lbl_datos.configure(text="\n".join(lineas))

    # -- ACERCA DE --------------------------------------------------------
    def _tab_acerca(self, cuerpo):
        self._titulo(cuerpo, "Acerca de — BigShadow Labs")
        self._nota(cuerpo,
                   "Quiénes somos: BigShadow Labs protege con discreción a "
                   "quienes el sistema deja fuera. TrinityOX es una sola "
                   "mente con tres formas: PrimeNodeX piensa, XentinelX ve, "
                   "CypherX defiende.")
        self._nota(cuerpo,
                   "Misión: protección y discreción absoluta, con lealtad a "
                   "la justicia. Visión: la privacidad es un derecho "
                   "inalienable, no un privilegio.")
        self._nota(cuerpo, "Valores: LEALTAD · PRECISIÓN · EVOLUCIÓN. "
                           "El futuro no se predice, se compila.")
        self._nota(cuerpo, "Contacto: a través de la web pública de BigShadow Labs.")
        self._nota(cuerpo, "SCS_App 0.1.0 Alpha «Génesis» · fase alfa, "
                           "esqueleto funcional de la Trinity.")
        ctk.CTkButton(cuerpo, text="¿Quieres conocer más?",
                      fg_color=self.color_turno, text_color="black",
                      font=ctk.CTkFont(size=13, weight="bold"),
                      command=lambda: webbrowser.open(
                          "https://bigshadowlabs.pages.dev/")).pack(
            anchor="w", padx=12, pady=8)


ExtrasFrameAlias = ExtrasFrame
ConfiguracionFrame = ExtrasFrame
