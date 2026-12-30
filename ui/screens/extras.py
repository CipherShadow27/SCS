# ui/screens/extras.py
# KERNEL-V3.5-APLICADO — KERNEL v3.5 (una ventana, cinco pestañas).
# NÚCLEO / RED_NEURAL / UTIL_DECK / HARDWARE / DOSSIER.
# Solo cambian las etiquetas visibles; los módulos internos conservan
# su nombre. Permisos ROLES-BD-V1: core.sesion.tiene_permiso(clave),
# FIXER/RUNNER/VIGÍA/GHOST en pantalla, nombres tradicionales dentro.
import ast
import json
import os
import re
import signal
import subprocess
import threading
import webbrowser
from datetime import datetime
from pathlib import Path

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
    from core.ia.sonido_ia import sonar as _sonar_evento
except Exception:
    _sonar_evento = None
try:
    from core import sesion as _sesion
except Exception:
    _sesion = None
try:
    from core.kernel import extras_sistema as _sis
except Exception:
    _sis = None
try:
    from core import kernel_config as _kcfg
except Exception:
    _kcfg = None
try:
    from core.kernel import kernel_salud as _salud
except Exception:
    _salud = None
try:
    from core.registro import registro_eventos as _reg
except Exception:
    _reg = None
try:
    from core.sistema import procesos_scs as _procesos
except Exception:
    _procesos = None


def _registrar(categoria, evento, resultado="ok", detalle=""):
    if _reg:
        try:
            _reg.registrar(categoria, evento, resultado, detalle)
        except Exception:
            pass

VERDE, MORADO, ROJO, GRIS = "#00ff00", "#c86bff", "#ff3b30", "#aaaaaa"
FONDO, PANEL, BORDE = "#0a0a0a", "#111111", "#222222"
COLORES_IA = {"pnx": VERDE, "xnx": MORADO, "cpx": ROJO}
INFO_IA = {
    "pnx": ("PrimeNodeX", "Lógica · líder y mentor", "Nube con respaldo local",
            "Educa, analiza y propone planes. No decide por la persona "
            "ni ejecuta acciones sin autorización."),
    "xnx": ("XentinelX", "Visión · sentinel e intención",
            "Nube con respaldo local",
            "Observa, detecta intención y alerta. No ayuda a dañar, "
            "espiar ni entrar a cuentas de terceros."),
    "cpx": ("CypherX", "Defensa · guardián", "Local",
            "Contiene y defiende. Las acciones con privilegios requieren "
            "confirmación expresa de la persona operadora."),
}
MODULOS_PROMPT = [
    ("base", "Instrucciones base", "Identidad, voz y misión de la IA."),
    ("reglas", "Reglas", "Límites y reglas de comportamiento."),
    ("contexto", "Contexto dinámico",
     "Contexto ajustable sin tocar la identidad."),
]
HERRAMIENTAS_PUBLICAS = [
    ("scs_text2bin.sh", "Convierte texto a binario, para aprender cómo se guarda.", "No", "No"),
    ("scs_hex2ansi.sh", "Convierte colores hex a ANSI. Solo como apoyo de otros scripts.", "No", "No"),
    ("scs_legacy_check.sh", "Revisa si una ISO o USB arranca en modo Legacy o UEFI.", "No", "No"),
    ("scs_audit_archives.sh", "Revisa comprimidos viejos y marca los corruptos, sin descomprimir.", "No", "No — solo audita"),
    ("scs_find_duplicates.sh", "Busca archivos repetidos y cuánto espacio se liberaría.", "No", "No — solo audita"),
    ("scs_usb_forge.sh", "Crea un USB booteable con una imagen ISO.", "Sí", "Sí — borra el USB, doble confirmación"),
    ("scs_siphon.sh", "Comparte una carpeta por la red local en el puerto 8000.", "No", "No — en red compartida otros pueden verla"),
]
HERRAMIENTAS_LARGAS = {"scs_audit_archives.sh", "scs_find_duplicates.sh"}
HERRAMIENTAS_CONECTADAS = {
    "scs_text2bin.sh": ("Escribe un texto, ej. Hola", None),
    "scs_hex2ansi.sh": ("Color HEX, ej. #6300FF", None),
    "scs_legacy_check.sh": ("Ruta de la ISO", "iso"),
    "scs_xnx_command_auditor.sh": ("Comando a auditar, no se ejecuta", None),
    "scs_xnx_social_engineering.sh": ("Texto del mensaje sospechoso", None),
    "scs_xnx_audit_url.sh": ("URL a auditar", None),
    "scs_xnx_inspect_payload.sh": ("URL o ruta HTML/EML autorizado", None),
    "scs_xnx_osint_surface.sh": ("red o ruta de archivo autorizado", None),
}
HERRAMIENTAS_AVANZADAS = [
    ("scs_lab_ddns_update.sh", "Actualiza la IP en Cloudflare si hay dominio propio.", "No", "No"),
    ("scs_lab_shadowgate.sh", "Abre una puerta de acceso. Revisar qué abre antes de usarlo.", "Sí", "No"),
    ("scs_cpx_port_scan.sh", "Escanea puertos y servicios. Es de CypherX.", "Sí", "No"),
    ("scs_cpx_lockdown.sh", "Contención de firewall. Es de CypherX.", "Sí", "Sí — puede cortar conexiones"),
    ("scs_xnx_command_auditor.sh", "COMMANDWARD: audita un comando antes de ejecutarlo. Solo estudio.", "No", "No"),
    ("scs_xnx_social_engineering.sh", "MINDWARD: analiza un mensaje sospechoso sin abrir enlaces.", "No", "No"),
    ("scs_xnx_audit_url.sh", "LINKWARD: audita una URL propia o sospechosa; hace petición de red.", "No", "No"),
    ("scs_xnx_inspect_payload.sh", "PAYLOADWARD: inspección estática de URL/HTML/EML autorizado.", "No", "No"),
    ("scs_xnx_osint_surface.sh", "SURFACE LAB: exposición y metadatos; puede crear copia limpia.", "No", "Crea copia, no borra original"),
]  # TRINITY-SCRIPTS-V1 laboratorio GHOST
LABORATORIO = [
    ("CamHawk / CamPhish", "Estudio defensivo de ingeniería social con cámara: "
     "qué ve la víctima, qué señales delatan el engaño y cómo defenderse."),
    ("L3MON / análisis Android", "Estudio defensivo de RATs Android: permisos, "
     "persistencia y señales de detección en equipo propio."),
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


def _permiso(clave, alcance=None):
    """ROLES-BD-V1: permiso por acción; sin sesión, nada."""
    try:
        return bool(_sesion and _sesion.tiene_permiso(clave, alcance))
    except Exception:
        return False


def _alcance(clave):
    try:
        return _sesion.alcance_permiso(clave) if _sesion else None
    except Exception:
        return None


def _auth():
    from core import auth_manager
    return auth_manager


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


# -- Temperaturas: misma fuente que carga el chat -------------------------
def leer_temperaturas():
    ruta = _raiz() / "brain" / "chat_brain.py"
    arbol = ast.parse(ruta.read_text(encoding="utf-8"))
    for nodo in arbol.body:
        if isinstance(nodo, ast.Assign) and len(nodo.targets) == 1 \
                and getattr(nodo.targets[0], "id", "") == "TEMPERATURAS":
            return {k: float(v) for k, v in ast.literal_eval(nodo.value).items()}
    raise ValueError("TEMPERATURAS no encontrado en chat_brain.py")


def guardar_temperatura(clave, temperatura):
    ruta = _raiz() / "brain" / "chat_brain.py"
    texto = ruta.read_text(encoding="utf-8")
    arbol = ast.parse(texto)
    t = float(temperatura)
    if not 0.0 <= t <= 1.0:
        raise ValueError("Temperatura fuera de 0.0–1.0")
    lineas = texto.splitlines(keepends=True)
    desplazamientos = [0]
    for linea in lineas:
        desplazamientos.append(desplazamientos[-1] + len(linea))
    for nodo in arbol.body:
        if not isinstance(nodo, ast.Assign) or len(nodo.targets) != 1 \
                or getattr(nodo.targets[0], "id", "") != "TEMPERATURAS" \
                or not isinstance(nodo.value, ast.Dict):
            continue
        for k, v in zip(nodo.value.keys, nodo.value.values):
            if isinstance(k, ast.Constant) and k.value == clave:
                ini = desplazamientos[v.lineno - 1] + v.col_offset
                fin = desplazamientos[v.end_lineno - 1] + v.end_col_offset
                texto = texto[:ini] + repr(round(t, 2)) + texto[fin:]
                ast.parse(texto)
                respaldo = ruta.with_suffix(".py.bak-kernel")
                respaldo.write_text(ruta.read_text(encoding="utf-8"),
                                    encoding="utf-8")
                temporal = ruta.with_suffix(".py.tmp-kernel")
                temporal.write_text(texto, encoding="utf-8")
                temporal.replace(ruta)
                try:
                    import brain.chat_brain as cb
                    cb.TEMPERATURAS[clave] = round(t, 2)
                except Exception:
                    pass
                return
    raise ValueError(f"No se encontró la temperatura de {clave}")


def ruta_modulo_prompt(ia, modulo):
    return _raiz() / "brain" / "prompts_modulares" / f"{ia}_{modulo}.txt"


def info_modulo_prompt(ia, modulo):
    ruta = ruta_modulo_prompt(ia, modulo)
    version, modificado = "NO VALIDADO", "NO VALIDADO"
    try:
        primera = ruta.read_text(encoding="utf-8", errors="ignore").splitlines()[0]
        if "version:" in primera:
            version = primera.split("version:", 1)[1].strip()
        modificado = datetime.fromtimestamp(
            ruta.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
    except Exception:
        pass
    return version, modificado


def _validar_modulo_prompt(ia, modulo):
    if ia not in INFO_IA or modulo not in {m for m, _t, _d in MODULOS_PROMPT}:
        raise ValueError("Módulo de prompt no reconocido")


def leer_modulo_prompt(ia, modulo):
    """Lee un módulo para el editor interno, sin exponer rutas.

    Devuelve (version, cuerpo). La cabecera de versión no se edita como
    texto: al guardar se regenera con la versión siguiente."""
    _validar_modulo_prompt(ia, modulo)
    ruta = ruta_modulo_prompt(ia, modulo)
    lineas = ruta.read_text(encoding="utf-8").splitlines()
    version = "1.0.0"
    cuerpo = []
    for linea in lineas:
        if linea.startswith("# version:"):
            version = linea.split(":", 1)[1].strip() or version
            continue
        cuerpo.append(linea)
    return version, "\n".join(cuerpo).strip("\n")


def _siguiente_version(version):
    partes = str(version).strip().split(".")
    try:
        numeros = [int(x) for x in partes]
    except ValueError:
        return "1.0.1"
    while len(numeros) < 3:
        numeros.append(0)
    numeros[-1] += 1
    return ".".join(str(x) for x in numeros)


def guardar_modulo_prompt(ia, modulo, cuerpo):
    """Guarda un módulo con respaldo .bak y manifiesto actualizado.

    Escritura atómica del módulo y del manifiesto. Devuelve
    (nueva_version, fecha_iso). No devuelve ni muestra rutas."""
    _validar_modulo_prompt(ia, modulo)
    ruta = ruta_modulo_prompt(ia, modulo)
    version_actual, _cuerpo_actual = leer_modulo_prompt(ia, modulo)
    nueva_version = _siguiente_version(version_actual)
    fecha = datetime.now().astimezone().isoformat(timespec="seconds")
    texto = f"# version: {nueva_version}\n{(cuerpo or '').strip()}\n" \
        if (cuerpo or "").strip() else f"# version: {nueva_version}\n"

    carpeta = ruta.parent
    carpeta.mkdir(parents=True, exist_ok=True)
    respaldo = ruta.with_suffix(ruta.suffix + ".bak")
    if ruta.is_file():
        respaldo.write_text(ruta.read_text(encoding="utf-8"),
                            encoding="utf-8")
    temporal = ruta.with_suffix(ruta.suffix + ".tmp-kernel")
    temporal.write_text(texto, encoding="utf-8")
    temporal.replace(ruta)

    ruta_manifiesto = carpeta / "manifiesto.json"
    manifiesto = {}
    if ruta_manifiesto.is_file():
        try:
            cargado = json.loads(ruta_manifiesto.read_text(encoding="utf-8"))
            if isinstance(cargado, dict):
                manifiesto = cargado
        except Exception:
            manifiesto = {}
        respaldo_manifiesto = ruta_manifiesto.with_suffix(".json.bak")
        respaldo_manifiesto.write_text(
            ruta_manifiesto.read_text(encoding="utf-8"), encoding="utf-8")
    manifiesto.setdefault(ia, {})[modulo] = {
        "version": nueva_version,
        "actualizado": fecha,
    }
    temporal_manifiesto = ruta_manifiesto.with_suffix(".json.tmp-kernel")
    temporal_manifiesto.write_text(
        json.dumps(manifiesto, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    temporal_manifiesto.replace(ruta_manifiesto)
    return nueva_version, fecha



# -- Visor interno de documentos (DOSSIER) --------------------------------
# Render Markdown básico y seguro: títulos, listas, negritas, citas y
# código. Sin HTML externo, sin enlaces ejecutables y sin rutas locales.
# El texto se muestra solo lectura y sin selección/copia por atajos ni
# menú contextual. Límite honesto: ninguna app puede impedir una captura
# de pantalla del sistema operativo ni una foto externa de la pantalla.
_DOCUMENTOS_DOSSIER = {
    "docs/privacidad.md": "Política de privacidad",
    "docs/terminos.md": "Términos y condiciones",
    "LICENSE": "Licencia",
}


def _limpiar_inline_md(texto):
    """Quita marcas Markdown/HTML y rutas locales; conserva el texto."""
    texto = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", texto)
    texto = re.sub(r"\[([^\]]+)\]\(([^)]*)\)",
                   lambda m: m.group(1) if (
                       m.group(2).startswith(("http://", "https://"))
                       and m.group(1) != m.group(2))
                   else (m.group(2) if m.group(2).startswith(
                       ("http://", "https://")) else m.group(1)),
                   texto)
    texto = re.sub(r"<[^>]+>", "", texto)
    texto = re.sub(r"file://\S+", "[ruta interna omitida]", texto)
    texto = re.sub(r"(?<![\w])/(?:home|Users|tmp|var|etc|opt|usr|bsl[^\s/]*)/[^\s)]*",
                   "[ruta interna omitida]", texto)
    texto = texto.replace("`", "")
    return texto.strip()


def documento_bloques(texto):
    """Markdown -> [(tipo, texto)] sin HTML ni rutas locales.

    Tipos: h1, h2, h3, p, li, cita, codigo. Las negritas **...** se
    conservan marcadas para que el visor las pinte con etiqueta."""
    bloques = []
    parrafo = []
    en_codigo = False
    codigo = []

    def cerrar_parrafo():
        if parrafo:
            bloques.append(("p", _limpiar_inline_md(" ".join(parrafo))))
            parrafo.clear()

    for linea in (texto or "").splitlines():
        desnuda = linea.strip()
        if desnuda.startswith("```"):
            if en_codigo:
                bloques.append(("codigo", "\n".join(codigo)))
                codigo, en_codigo = [], False
            else:
                cerrar_parrafo()
                en_codigo = True
            continue
        if en_codigo:
            codigo.append(linea.rstrip())
            continue
        if not desnuda:
            cerrar_parrafo()
            continue
        if re.fullmatch(r"(-{3,}|\*{3,}|_{3,})", desnuda):
            cerrar_parrafo()
            continue
        titulo = re.match(r"^(#{1,3})\s+(.*)$", desnuda)
        if titulo:
            cerrar_parrafo()
            bloques.append((f"h{len(titulo.group(1))}",
                            _limpiar_inline_md(titulo.group(2))))
            continue
        item = re.match(r"^(?:[-*+]|\d+[.)])\s+(.*)$", desnuda)
        if item:
            cerrar_parrafo()
            bloques.append(("li", "•  " + _limpiar_inline_md(item.group(1))))
            continue
        if desnuda.startswith(">"):
            cerrar_parrafo()
            bloques.append(("cita", _limpiar_inline_md(desnuda[1:])))
            continue
        parrafo.append(desnuda)
    cerrar_parrafo()
    if en_codigo and codigo:
        bloques.append(("codigo", "\n".join(codigo)))
    return [(tipo, texto) for tipo, texto in bloques if texto]


def _insertar_con_negritas(caja, texto, etiqueta_base):
    """Inserta texto pintando **negritas** con etiqueta, sin marcas."""
    for indice, parte in enumerate(re.split(r"\*\*(.+?)\*\*", texto)):
        if not parte:
            continue
        etiquetas = (etiqueta_base, "negrita") if indice % 2 else (etiqueta_base,)
        try:
            caja.insert("end", parte, etiquetas)
        except Exception:
            caja.insert("end", parte)


class ExtrasFrame(ctk.CTkFrame):
    """Pantalla KERNEL. El nombre interno se conserva en esta fase."""

    PESTANAS = [
        ("NÚCLEO", "general", "Sesión, idioma, arranque y actualizaciones"),
        ("RED_NEURAL", "ia", "TrinityOX: roles, límites y configuración"),
        ("UTIL_DECK", "herramientas", "Utilidades del sistema y laboratorio"),
        ("HARDWARE", "sistema", "Salud del aplicativo y registro de eventos"),
        ("DOSSIER", "acerca", "Identidad, documentos y uso responsable"),
    ]

    def __init__(self, master, theme=None, volver=None, asistente=None,
                 **kwargs):
        super().__init__(master, fg_color=FONDO, **kwargs)
        self.theme, self.volver, self.asistente = theme, volver, asistente
        self.color_turno = self._turno()[2]
        self._modo_experto = False
        self._proc_herramienta = None
        self._token_sistema = 0
        self._base_trafico = None
        self._datos = {}
        self._revelado = _sis.ReveladoTemporal() if _sis else None
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)
        ctk.CTkLabel(self, text="KERNEL",
                     font=ctk.CTkFont(size=22, weight="bold"),
                     text_color=self.color_turno).grid(
            row=0, column=0, sticky="w", padx=16, pady=(12, 0))
        ctk.CTkLabel(self, text="Configuración del aplicativo SCS",
                     font=ctk.CTkFont(size=12), text_color=GRIS).grid(
            row=1, column=0, sticky="w", padx=16, pady=(0, 8))
        fila = ctk.CTkFrame(self, fg_color="transparent")
        fila.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 4))
        self._botones_tab = {}
        for texto, clave, _desc in self.PESTANAS:
            btn = ctk.CTkButton(
                fila, text=texto, width=140, height=32, fg_color="#181818",
                hover_color="#242424", border_width=1,
                border_color=self.color_turno, text_color=self.color_turno,
                font=ctk.CTkFont(family="JetBrains Mono", size=11, weight="bold"),
                command=lambda k=clave: self._mostrar_tab(k))
            btn.pack(side="left", padx=(0, 8))
            self._botones_tab[clave] = btn
        self.lbl_desc_tab = ctk.CTkLabel(
            self, text="", font=ctk.CTkFont(size=11), text_color=GRIS)
        self.lbl_desc_tab.grid(row=3, column=0, sticky="w", padx=16,
                               pady=(0, 8))
        self._area = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=8,
                                  border_width=1, border_color=BORDE)
        self._area.grid(row=4, column=0, sticky="nsew", padx=16, pady=(0, 12))
        self._area.grid_columnconfigure(0, weight=1)
        self._tab_actual = None
        self._visor_documento = None
        self._editor_prompt = None
        self._mostrar_tab("general")
        if volver is not None:
            ctk.CTkButton(self, text="← Volver", fg_color="transparent",
                          border_width=1, border_color=self.color_turno,
                          text_color=self.color_turno, command=volver).grid(
                row=5, column=0, sticky="w", padx=16, pady=(0, 12))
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

    # -- Piezas visuales comunes -------------------------------------------
    def _tarjeta(self, padre, titulo, descripcion="", color=None):
        tarjeta = ctk.CTkFrame(padre, fg_color="#0a0a0a", corner_radius=8,
                               border_width=1,
                               border_color=color or BORDE)
        tarjeta.pack(fill="x", padx=12, pady=5)
        ctk.CTkLabel(tarjeta, text=titulo,
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color=color or self.color_turno,
                     wraplength=660, justify="left").pack(
            anchor="w", padx=12, pady=(8, 0))
        if descripcion:
            ctk.CTkLabel(tarjeta, text=descripcion,
                         font=ctk.CTkFont(size=11), text_color=GRIS,
                         wraplength=660, justify="left").pack(
                anchor="w", padx=12, pady=(0, 4))
        return tarjeta

    def _texto(self, padre, texto, color="white", tamano=11, negrita=False):
        lbl = ctk.CTkLabel(
            padre, text=texto,
            font=ctk.CTkFont(size=tamano, weight="bold" if negrita else "normal"),
            text_color=color, wraplength=660, justify="left")
        lbl.pack(anchor="w", padx=12, pady=2)
        return lbl

    def _boton(self, padre, texto, comando, color=None, ancho=220,
               permiso=None, requiere="FIXER"):
        # Sin permiso: visible y deshabilitado, nunca desaparece.
        _ok = permiso is None or _permiso(permiso)
        btn = ctk.CTkButton(
            padre,
            text=texto if _ok else f"{texto} · Requiere {requiere}",
            width=ancho if _ok else max(ancho, 300),
            fg_color="transparent",
            border_width=1, border_color=color or self.color_turno,
            text_color=color or self.color_turno,
            state="normal" if _ok else "disabled", command=comando)
        btn.pack(anchor="w", padx=12, pady=(4, 8))
        return btn

    def _mostrar_tab(self, clave):
        self._cerrar_documento()
        self._cerrar_editor_prompt()
        self._token_sistema += 1
        if self._revelado:
            self._revelado.ocultar()
        self._tab_actual = clave
        descripciones = {k: d for _t, k, d in self.PESTANAS}
        self.lbl_desc_tab.configure(text=descripciones.get(clave, ""))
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
                marco, text="TERMINAL DE UTIL_DECK",
                font=ctk.CTkFont(family="JetBrains Mono", size=10, weight="bold"),
                text_color=GRIS)
            self.lbl_terminal.grid(row=0, column=0, sticky="w")
            self.salida_herramientas = ctk.CTkTextbox(
                marco, height=150, font=("JetBrains Mono", 12),
                fg_color="black", text_color="white",
                border_width=1, border_color=BORDE)
            self.salida_herramientas.grid(row=1, column=0, sticky="ew")
            self.salida_herramientas.insert(
                "0.0", "Terminal de utilidades. Escribe el dato en una "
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

    # -- NÚCLEO -------------------------------------------------------------
    def _prefs(self):
        return _kcfg.leer_prefs(_raiz()) if _kcfg else {}

    def _guardar_pref(self, clave, valor):
        if not _permiso("kernel.prefs"):
            return
        if _kcfg:
            try:
                _kcfg.guardar_prefs({clave: valor}, _raiz())
                _registrar("sistema", "kernel_pref", "ok",
                           f"clave={clave}")
            except Exception as error:
                _registrar("errores", "kernel_pref", "error", str(error))

    def _tab_general(self, cuerpo):
        prefs = self._prefs()
        tarjeta = self._tarjeta(cuerpo, "Sesión",
                                "Identidad activa dentro de SCS.")
        usuario = (_sesion.usuario() if _sesion else None) or "NO VALIDADO"
        rol = _sesion.rol() if _sesion else "NO VALIDADO"
        self._texto(tarjeta, f"Usuario: {usuario}   ·   Rol: {rol}",
                    color=VERDE if _es_admin() else "white", tamano=13,
                    negrita=True)
        self.sonido_var = ctk.BooleanVar(value=_leer_sonido_env())
        ctk.CTkSwitch(tarjeta, text="Sonido de avisos de la Trinity",
                      variable=self.sonido_var,
                      state="normal" if _permiso("kernel.prefs")
                      else "disabled",
                      command=self._cambiar_sonido).pack(
            anchor="w", padx=12, pady=(4, 8))

        self._tarjeta_usuarios(cuerpo)
        tarjeta = self._tarjeta(
            cuerpo, "Idioma y formato regional",
            "Idioma de la interfaz y formato de fecha y hora.")
        self._texto(tarjeta, "Español — más idiomas en camino.")
        fila = ctk.CTkFrame(tarjeta, fg_color="transparent")
        fila.pack(fill="x", padx=12, pady=(2, 4))
        self.formato_var = ctk.StringVar(
            value=prefs.get("formato_regional", "es-MX"))
        ctk.CTkOptionMenu(
            fila, values=["es-MX", "es-ES", "en-US", "ISO"],
            variable=self.formato_var, width=140,
            state="normal" if _permiso("kernel.prefs") else "disabled",
            command=self._cambiar_formato).pack(side="left", padx=(0, 10))
        self.lbl_formato = ctk.CTkLabel(
            fila, text=self._ejemplo_formato(), font=ctk.CTkFont(size=11),
            text_color=GRIS)
        self.lbl_formato.pack(side="left")
        ctk.CTkLabel(tarjeta, text="", height=2).pack()

        tarjeta = self._tarjeta(
            cuerpo, "Arranque y sesión",
            "Cómo se comporta SCS al abrir y al volver a primer plano.")
        self.recordar_var = ctk.BooleanVar(
            value=bool(prefs.get("recordar_usuario")))
        ctk.CTkSwitch(
            tarjeta, text="Recordar usuario al abrir (nunca la contraseña)",
            variable=self.recordar_var,
            state="normal" if _permiso("kernel.prefs") else "disabled",
            command=lambda: self._guardar_pref(
                "recordar_usuario", bool(self.recordar_var.get()))).pack(
            anchor="w", padx=12, pady=2)
        self.autostart_var = ctk.BooleanVar(
            value=bool(prefs.get("apertura_automatica")))
        ctk.CTkSwitch(
            tarjeta, text="Abrir SCS al iniciar sesión en el sistema",
            variable=self.autostart_var,
            state="normal" if _permiso("kernel.prefs") else "disabled",
            command=self._cambiar_autostart).pack(anchor="w", padx=12, pady=2)
        fila = ctk.CTkFrame(tarjeta, fg_color="transparent")
        fila.pack(fill="x", padx=12, pady=(2, 4))
        ctk.CTkLabel(fila, text="Al volver de segundo plano:",
                     font=ctk.CTkFont(size=11), text_color="white").pack(
            side="left", padx=(0, 10))
        self.volver_var = ctk.StringVar(
            value=prefs.get("volver_segundo_plano", "reanudar"))
        ctk.CTkOptionMenu(
            fila, values=["reanudar", "login"], variable=self.volver_var,
            width=140,
            state="normal" if _permiso("kernel.prefs") else "disabled",
            command=lambda v: self._guardar_pref(
                "volver_segundo_plano", v)).pack(side="left")
        self.fondo_var = ctk.BooleanVar(
            value=bool(prefs.get("revision_diaria_opt_in")))
        ctk.CTkSwitch(
            tarjeta, text="Revision diaria ligera en segundo plano (opt-in, silencio si sano)",
            variable=self.fondo_var,
            state="normal" if _permiso("kernel.prefs") else "disabled",
            command=lambda: self._guardar_pref(
                "revision_diaria_opt_in", bool(self.fondo_var.get()))).pack(
            anchor="w", padx=12, pady=2)  # IA-COLECTIVA-V2
        self._boton(tarjeta, "Minimizar a bandeja (beta)",
                    self._bandeja_beta, permiso="kernel.prefs",
                    requiere="RUNNER")
        self.lbl_arranque = self._texto(tarjeta, "", color=GRIS)

        tarjeta = self._tarjeta(
            cuerpo, "Actualizaciones",
            "Comprobación manual. SCS nunca descarga ni instala por su cuenta.")
        fila = ctk.CTkFrame(tarjeta, fg_color="transparent")
        fila.pack(fill="x", padx=12, pady=(2, 4))
        ctk.CTkLabel(fila, text="Canal:", font=ctk.CTkFont(size=11),
                     text_color="white").pack(side="left", padx=(0, 10))
        self.canal_var = ctk.StringVar(
            value=prefs.get("canal_actualizaciones", "estable"))
        ctk.CTkOptionMenu(
            fila, values=["estable", "beta"], variable=self.canal_var,
            width=140,
            state="normal" if _permiso("kernel.prefs") else "disabled",
            command=lambda v: self._guardar_pref(
                "canal_actualizaciones", v)).pack(side="left")
        self._boton(tarjeta, "Comprobar cambios", self._comprobar_cambios,
                    permiso="updates.check", requiere="RUNNER")
        self.lbl_actualizaciones = self._texto(tarjeta, "", color=GRIS)

        tarjeta = self._tarjeta(
            cuerpo, "Limpieza de caché",
            "Temporales propios de SCS y cierre ordenado de sus procesos "
            "hijos. No toca registros, configuración ni procesos ajenos.")
        self._boton(tarjeta, "Limpiar caché de SCS", self._limpiar_cache,
                    color=ROJO, permiso="kernel.cleanup",
                    requiere="FIXER")
        self.lbl_cache = self._texto(tarjeta, "", color=GRIS)

    # -- Manada / Usuarios (ROLES-BD-V1, solo users.manage) -------------
    def _tarjeta_usuarios(self, cuerpo):
        tarjeta = self._tarjeta(
            cuerpo, "Manada / Usuarios",
            "Administra la identidad, los roles y los permisos de la "
            "manada. FIXER administra · RUNNER opera · VIGÍA observa "
            "y chatea · GHOST accede al laboratorio. Cada cambio "
            "queda auditado.")  # LOGS-ROLES-V1
        if not _permiso("users.manage"):
            self._texto(tarjeta, "Administrar usuarios · Requiere FIXER",
                        color=GRIS)
            ctk.CTkButton(
                tarjeta, text="Manada / Usuarios · Requiere FIXER",
                width=300, fg_color="transparent", border_width=1,
                border_color=GRIS, text_color=GRIS,
                state="disabled").pack(anchor="w", padx=12, pady=(2, 8))
            return
        self._confirmacion_usuario = None
        self.lbl_usuarios = self._texto(tarjeta, "", color=GRIS)
        fila = ctk.CTkFrame(tarjeta, fg_color="transparent")
        fila.pack(fill="x", padx=12, pady=2)
        self.nuevo_usuario = ctk.CTkEntry(
            fila, placeholder_text="usuario nuevo", width=170)
        self.nuevo_usuario.pack(side="left", padx=(0, 8))
        self.nueva_password = ctk.CTkEntry(
            fila, placeholder_text="contraseña inicial / restablecer",
            width=230, show="*")
        self.nueva_password.pack(side="left", padx=(0, 8))
        self.nuevo_rol = ctk.CTkOptionMenu(
            fila, values=["RUNNER", "VIGÍA", "GHOST", "FIXER"], width=120)
        self.nuevo_rol.set("RUNNER")
        self.nuevo_rol.pack(side="left")
        fila2 = ctk.CTkFrame(tarjeta, fg_color="transparent")
        fila2.pack(fill="x", padx=12, pady=(2, 4))
        ctk.CTkButton(
            fila2, text="Crear usuario", width=150, fg_color="transparent",
            border_width=1, border_color=self.color_turno,
            text_color=self.color_turno,
            command=lambda: self._accion_usuario("crear")).pack(
            side="left", padx=(0, 8))
        ctk.CTkButton(
            fila2, text="Crear cuentas de la Trinity", width=220,
            fg_color="transparent", border_width=1, border_color=MORADO,
            text_color=MORADO,
            command=lambda: self._accion_usuario("prueba")).pack(side="left")
        self._texto(
            tarjeta,
            "Cuentas de la Trinity: primex (RUNNER), xentix (VIGÍA) "
            "y cypherx (GHOST), con contraseña temporal de un solo "
            "uso y cambio obligatorio al primer acceso.",
            color=GRIS, tamano=10)
        try:
            usuarios = _auth().listar_usuarios(_sesion.usuario())
        except Exception as error:
            self.lbl_usuarios.configure(text=f"NO VALIDADO: {error}")
            return
        for u in usuarios:
            nombre = u.get("username", "?")
            roles = " + ".join(u.get("roles_ui") or []) or "SIN ROL"
            estado = "activo" if u.get("is_active") else "desactivado"
            fila_u = ctk.CTkFrame(tarjeta, fg_color="transparent")
            fila_u.pack(fill="x", padx=12, pady=2)
            ctk.CTkLabel(
                fila_u, text=f"{nombre} · {roles} · {estado}",
                font=ctk.CTkFont(size=11), text_color="white",
                width=250, anchor="w").pack(side="left")
            menu = ctk.CTkOptionMenu(
                fila_u, values=["RUNNER", "VIGÍA", "GHOST", "FIXER"],
                width=110)
            menu.set((u.get("roles_ui") or ["RUNNER"])[0])
            menu.pack(side="left", padx=(0, 6))
            for etiqueta, accion in [
                    ("Rol", "rol"),
                    ("GHOST ±", "ghost"),
                    ("Desactivar" if u.get("is_active") else "Activar",
                     "activar"),
                    ("Restablecer", "restablecer"),
                    ("Recuperación", "recuperacion"),
                    ("Eliminar", "eliminar")]:
                boton_u = ctk.CTkButton(
                    fila_u, text=etiqueta, width=92,
                    fg_color="transparent", border_width=1,
                    border_color=ROJO if accion == "eliminar" else GRIS,
                    text_color=ROJO if accion == "eliminar" else "white")
                boton_u.configure(
                    command=lambda a=accion, n=nombre, m=menu, b=boton_u:
                        self._accion_usuario(a, n, m.get(), boton=b))
                boton_u.pack(side="left", padx=(0, 4))
        ctk.CTkLabel(tarjeta, text="", height=2).pack()

    def _accion_usuario(self, accion, nombre=None, rol_ui=None,
                        boton=None):
        """Dos clics para confirmar; auditoría la hace auth_manager.

        ELIMINAR-USUARIO-V1: en Eliminar el propio botón pasa a
        «Confirmar» para que la confirmación se vea en la fila.
        """
        actor = _sesion.usuario() if _sesion else None
        clave = (accion, nombre)
        if self._confirmacion_usuario != clave:
            self._confirmacion_usuario = clave
            if accion == "eliminar" and boton is not None:
                try:
                    boton.configure(text="Confirmar", fg_color=ROJO,
                                    text_color="black")
                except Exception:
                    pass
                self.lbl_usuarios.configure(
                    text=f"Pulsa «Confirmar» en la fila de {nombre} "
                         "para eliminarlo definitivamente.",
                    text_color=ROJO)
            else:
                self.lbl_usuarios.configure(
                    text="Pulsa otra vez el mismo botón para confirmar: "
                         f"{accion} {nombre or ''}".strip(),
                    text_color=ROJO)
            return
        self._confirmacion_usuario = None
        mapa = {"FIXER": "admin", "RUNNER": "operator",
                "VIGÍA": "viewer", "GHOST": "lab_admin"}
        try:
            auth = _auth()
            if accion == "crear":
                auth.crear_usuario(
                    actor, self.nuevo_usuario.get().strip(),
                    self.nueva_password.get(),
                    roles=[mapa[self.nuevo_rol.get()]],
                    must_change_password=True)
                mensaje = "Usuario creado; cambiará su contraseña al entrar."
            elif accion == "prueba":
                resultado = auth.crear_usuarios_prueba(actor=actor)
                partes = [
                    f"{c['username']} ({c['rol_ui']}): "
                    f"{c['password_temporal']}"
                    for c in resultado.get("creados", [])]
                existentes = [e["username"] for e in
                              resultado.get("existentes", [])]
                mensaje = ("Temporales (una sola vez, guárdalas): "
                           + " · ".join(partes)) if partes else \
                    "Sin cambios: ya existían."
                if existentes:
                    mensaje += " Ya existían sin tocar: " + ", ".join(
                        existentes)
                self.lbl_usuarios.configure(text=mensaje, text_color=VERDE)
                return
            elif accion == "rol":
                auth.establecer_roles(actor, nombre, [mapa[rol_ui]])
                mensaje = f"Rol de {nombre} actualizado a {rol_ui}."
            elif accion == "ghost":
                actuales = {u["username"]: u for u in
                            auth.listar_usuarios(actor)}
                tiene = "GHOST" in (actuales.get(nombre, {})
                                    .get("roles_ui") or [])
                if tiene:
                    auth.quitar_rol(actor, nombre, "lab_admin")
                else:
                    auth.asignar_rol(actor, nombre, "lab_admin")
                mensaje = f"GHOST {'quitado a' if tiene else 'dado a'} {nombre}."
            elif accion == "activar":
                actuales = {u["username"]: u for u in
                            auth.listar_usuarios(actor)}
                if actuales.get(nombre, {}).get("is_active"):
                    auth.desactivar_usuario(actor, nombre)
                    mensaje = f"{nombre} desactivado."
                else:
                    auth.activar_usuario(actor, nombre)
                    mensaje = f"{nombre} activado."
            elif accion == "restablecer":
                auth.restablecer_password(
                    actor, nombre, self.nueva_password.get())
                mensaje = (f"Contraseña de {nombre} restablecida; "
                           "la cambiará al entrar.")
            elif accion == "recuperacion":
                codigo = auth.generar_codigo_recuperacion(actor, nombre)
                if isinstance(codigo, dict):
                    codigo = codigo.get("codigo_recuperacion", "")
                self.lbl_usuarios.configure(
                    text=f"Código de recuperación de {nombre} "
                         f"(una sola vez): {codigo}", text_color=VERDE)
                return
            elif accion == "eliminar":
                if nombre == actor:
                    raise ValueError(
                        "No puedes eliminar tu propia cuenta "
                        "(sesión activa).")
                auth.eliminar_usuario(actor, nombre)
                restantes = {u.get("username") for u in
                             auth.listar_usuarios(actor)}
                if nombre in restantes:
                    raise ValueError(
                        f"{nombre} sigue en la base; no se eliminó.")
                mensaje = f"{nombre} eliminado definitivamente."
            else:
                return
        except Exception as error:
            self.lbl_usuarios.configure(
                text=f"NO VALIDADO: {error}", text_color=ROJO)
            return
        self._mostrar_tab("general")
        self.lbl_usuarios.configure(text=mensaje, text_color=VERDE)

    def _ejemplo_formato(self):
        if _kcfg:
            return "Ejemplo: " + _kcfg.formatear_fecha(raiz=_raiz())
        return ""

    def _cambiar_formato(self, valor):
        self._guardar_pref("formato_regional", valor)
        self.lbl_formato.configure(text=self._ejemplo_formato())

    def _cambiar_sonido(self):
        if not _permiso("kernel.prefs"):
            return
        try:
            _guardar_sonido_env(bool(self.sonido_var.get()))
            _registrar("sistema", "kernel_sonido", "ok")
        except OSError as error:
            _registrar("errores", "kernel_sonido", "error", str(error))

    def _cambiar_autostart(self):
        if not _permiso("kernel.prefs"):
            return
        if not _kcfg:
            self.lbl_arranque.configure(
                text="NO VALIDADO: configuración no disponible.")
            return
        try:
            mensaje = _kcfg.aplicar_apertura_automatica(
                bool(self.autostart_var.get()), _raiz())
            self.lbl_arranque.configure(text=mensaje)
        except Exception as error:
            self.lbl_arranque.configure(
                text=f"NO VALIDADO: no se aplicó ({error})")

    def _bandeja_beta(self):
        texto = ("La bandeja funcional llega en la fase beta. "
                 "Por ahora SCS cierra de forma normal.")
        _sonido("alerta")
        clave = self._turno()[1]
        if self.asistente is not None:
            try:
                self.asistente.avisar("bandeja_beta", texto, ia=clave,
                                      sin_cooldown=True)
                return
            except Exception:
                pass
        self.lbl_arranque.configure(text=texto)

    def _comprobar_cambios(self):
        if not _permiso("updates.check"):
            return
        self.lbl_actualizaciones.configure(text="Comprobando…")
        def hilo():
            mensaje = (_kcfg.comprobar_actualizaciones(_raiz()) if _kcfg
                       else "NO VALIDADO: configuración no disponible.")
            _registrar("sistema", "actualizaciones_comprobacion",
                       "ok" if "NO VALIDADO" not in mensaje else "no_validado",
                       mensaje)
            try:
                self.after(0, lambda: self.lbl_actualizaciones.configure(
                    text=mensaje))
            except Exception:
                pass
        threading.Thread(target=hilo, daemon=True).start()

    def _limpiar_cache(self):
        if not _permiso("kernel.cleanup"):
            self.lbl_cache.configure(text="Requiere FIXER.")
            return
        if not _kcfg:
            self.lbl_cache.configure(
                text="NO VALIDADO: configuración no disponible.")
            return
        try:
            mensaje = _kcfg.limpiar_cache(
                _raiz(), proceso_hijo=self._proc_herramienta)
            self._proc_herramienta = None
            self.lbl_cache.configure(text=mensaje)
            _registrar("sistema", "limpieza_cache", "ok", mensaje)
        except Exception as error:
            _registrar("errores", "limpieza_cache", "error", str(error))
            self.lbl_cache.configure(
                text=f"NO VALIDADO: limpieza incompleta ({error})")

    # -- RED_NEURAL ---------------------------------------------------------
    def _tab_ia(self, cuerpo):
        admin = _permiso("temperatures.edit")
        tarjeta = self._tarjeta(
            cuerpo, "Estado de conexión",
            "Canal de respuesta de cada inteligencia.")
        self.lbl_estado_ia = self._texto(tarjeta, "Consultando…", color=GRIS)
        self._consultar_estado_ia()
        try:
            self._temps = leer_temperaturas()
        except Exception as error:
            self._temps = {}
            self._texto(cuerpo, f"NO VALIDADO: temperaturas ({error})",
                        color=ROJO)
        self._lbl_temp, self._lbl_temp_tarjeta = {}, {}
        self._sliders_temp = {}
        for clave in ("pnx", "xnx", "cpx"):
            nombre, rol, modo, limites = INFO_IA[clave]
            tarjeta = self._tarjeta(cuerpo, f"{nombre} · {rol}", limites,
                                    color=COLORES_IA[clave])
            temp = self._temps.get(clave)
            lbl = self._texto(
                tarjeta,
                f"Modo: {modo} · Temperatura: "
                + (f"{temp:.2f}" if temp is not None else "NO VALIDADO"))
            self._lbl_temp_tarjeta[clave] = lbl
            fila = ctk.CTkFrame(tarjeta, fg_color="transparent")
            fila.pack(fill="x", padx=12, pady=(2, 8))
            slider = ctk.CTkSlider(
                fila, from_=0, to=1, number_of_steps=100,
                progress_color=COLORES_IA[clave],
                state="normal" if admin else "disabled",
                command=lambda v, k=clave: self._reflejar_temp(k, v))
            if temp is not None:
                slider.set(float(temp))
            slider.pack(side="left", fill="x", expand=True, padx=(0, 8))
            self._sliders_temp[clave] = slider
            lbl_valor = ctk.CTkLabel(
                fila, text=f"{float(temp):.2f}" if temp is not None else "—",
                width=40, font=ctk.CTkFont(size=11), text_color="white")
            lbl_valor.pack(side="left")
            self._lbl_temp[clave] = lbl_valor
        self._boton(cuerpo, "Guardar temperaturas",
                    self._guardar_temperaturas,
                    permiso="temperatures.edit", requiere="FIXER")
        if not admin:
            self._texto(cuerpo, "Temperaturas en solo lectura: "
                                "modificarlas requiere FIXER.", color=GRIS)
        self.lbl_temp_estado = self._texto(cuerpo, "", color=GRIS)

        tarjeta = self._tarjeta(
            cuerpo, "Módulos de prompt",
            "Instrucciones versionadas por IA: base, reglas y contexto.")
        if not _permiso("prompts.view"):
            self._texto(tarjeta, "El contenido interno se protege: "
                                 "Requiere FIXER. Los roles y límites "
                                 "públicos están en las tarjetas anteriores.",
                        color=GRIS)
            for clave in ("pnx", "xnx", "cpx"):
                self._texto(tarjeta, INFO_IA[clave][0],
                            color=COLORES_IA[clave], tamano=12,
                            negrita=True)
                for _modulo, titulo, _desc in MODULOS_PROMPT:
                    ctk.CTkButton(
                        tarjeta, text=f"{titulo} · Requiere FIXER",
                        width=300, fg_color="transparent", border_width=1,
                        border_color=GRIS, text_color=GRIS,
                        state="disabled").pack(
                        anchor="w", padx=12, pady=2)
            return
        for clave in ("pnx", "xnx", "cpx"):
            nombre = INFO_IA[clave][0]
            self._texto(tarjeta, nombre, color=COLORES_IA[clave],
                        tamano=12, negrita=True)
            for modulo, titulo, descripcion in MODULOS_PROMPT:
                version, modificado = info_modulo_prompt(clave, modulo)
                fila = ctk.CTkFrame(tarjeta, fg_color="transparent")
                fila.pack(fill="x", padx=12, pady=2)
                ctk.CTkLabel(
                    fila,
                    text=f"{titulo} · v{version} · {modificado}",
                    font=ctk.CTkFont(size=11), text_color="white",
                    wraplength=430, justify="left").pack(
                    side="left", fill="x", expand=True)
                ctk.CTkButton(
                    fila,
                    text="Abrir en SCS" if _permiso("prompts.edit")
                    else "Requiere FIXER",
                    width=130, fg_color="transparent", border_width=1,
                    border_color=COLORES_IA[clave],
                    text_color=COLORES_IA[clave],
                    state="normal" if _permiso("prompts.edit")
                    else "disabled",
                    command=lambda k=clave, m=modulo:
                        self._abrir_editor_prompt(k, m)).pack(
                    side="left", padx=(8, 0))
            ctk.CTkLabel(tarjeta, text="", height=2).pack()

    def _reflejar_temp(self, clave, valor):
        texto = f"{float(valor):.2f}"
        if clave in self._lbl_temp:
            self._lbl_temp[clave].configure(text=texto)
        if clave in self._lbl_temp_tarjeta:
            modo = INFO_IA[clave][2]
            self._lbl_temp_tarjeta[clave].configure(
                text=f"Modo: {modo} · Temperatura: {texto}")

    def _consultar_estado_ia(self):
        token = self._token_sistema
        def hilo():
            if _sis is None:
                nube = local = "NO VALIDADO"
            else:
                nube, local = _sis.estado_ia(_raiz())
            def pintar():
                if token != self._token_sistema or self._tab_actual != "ia":
                    return
                self.lbl_estado_ia.configure(
                    text=f"Nube (PrimeNodeX/XentinelX): {nube}\n"
                         f"Local (CypherX/Ollama): {local}",
                    text_color=VERDE if "en línea" in nube + local else GRIS)
            try:
                self.after(0, pintar)
            except Exception:
                pass
        threading.Thread(target=hilo, daemon=True).start()

    def _guardar_temperaturas(self):
        if not _permiso("temperatures.edit"):
            return
        try:
            for clave, slider in self._sliders_temp.items():
                guardar_temperatura(clave, slider.get())
            self._temps = leer_temperaturas()
            for clave, valor in self._temps.items():
                self._sliders_temp[clave].set(float(valor))
                self._reflejar_temp(clave, valor)
            self.lbl_temp_estado.configure(
                text="Guardadas. Aplican a la siguiente conversación.",
                text_color=VERDE)
            _registrar("sistema", "kernel_temperaturas", "ok",
                       " ".join(f"{c}={v:.2f}" for c, v in
                                self._temps.items()))
        except Exception as error:
            _registrar("errores", "kernel_temperaturas", "error",
                       str(error))
            self.lbl_temp_estado.configure(
                text=f"NO VALIDADO: no se guardaron ({error})",
                text_color=ROJO)

    def _cerrar_editor_prompt(self):
        editor = getattr(self, "_editor_prompt", None)
        self._editor_prompt = None
        if editor is not None:
            try:
                editor.destroy()
            except Exception:
                pass

    def _abrir_editor_prompt(self, clave, modulo):
        """Editor interno RED_NEURAL, solo FIXER y en la misma ventana.

        Filosofía PrimeNodeX: leer y editar dentro de SCS, sin navegador
        ni editor externo y sin mostrar rutas locales. Guardar crea
        respaldo .bak, sube versión, actualiza manifiesto con fecha y
        aplica a la siguiente conversación. Cancelar no toca nada."""
        if not _permiso("prompts.edit"):
            return
        titulos = {m: t for m, t, _d in MODULOS_PROMPT}
        if clave not in INFO_IA or modulo not in titulos:
            self.lbl_temp_estado.configure(
                text="NO VALIDADO: módulo no reconocido.", text_color=ROJO)
            return
        try:
            version, cuerpo = leer_modulo_prompt(clave, modulo)
        except Exception:
            self.lbl_temp_estado.configure(
                text="NO VALIDADO: no se pudo leer el módulo.",
                text_color=ROJO)
            return
        self._cerrar_editor_prompt()
        self._cerrar_documento()
        color = COLORES_IA[clave]
        editor = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=10,
                              border_width=1, border_color=color)
        editor.place(relx=0.5, rely=0.5, relwidth=0.94, relheight=0.90,
                     anchor="center")
        editor.grid_columnconfigure(0, weight=1)
        editor.grid_rowconfigure(2, weight=1)
        ctk.CTkLabel(
            editor,
            text=f"{INFO_IA[clave][0]} · {titulos[modulo]} · v{version}",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=color).grid(
            row=0, column=0, sticky="w", padx=16, pady=(12, 0))
        ctk.CTkLabel(
            editor,
            text="Editor interno · RED_NEURAL · se lee y se edita dentro "
                 "de SCS; al guardar aplica a la siguiente conversación",
            font=ctk.CTkFont(size=11), text_color=GRIS).grid(
            row=1, column=0, sticky="w", padx=16, pady=(0, 8))
        caja = ctk.CTkTextbox(editor, font=ctk.CTkFont(size=12),
                              fg_color="#050505", text_color="white",
                              border_width=1, border_color=BORDE,
                              wrap="word")
        caja.grid(row=2, column=0, sticky="nsew", padx=16, pady=(0, 8))
        caja.insert("1.0", cuerpo)
        estado = ctk.CTkLabel(editor, text="", font=ctk.CTkFont(size=11),
                              text_color=GRIS)
        estado.grid(row=3, column=0, sticky="w", padx=16, pady=(0, 4))
        fila = ctk.CTkFrame(editor, fg_color="transparent")
        fila.grid(row=4, column=0, sticky="w", padx=16, pady=(0, 12))

        def guardar():
            if not _permiso("prompts.edit"):
                estado.configure(
                    text="NO VALIDADO: guardar requiere FIXER.",
                    text_color=ROJO)
                return
            try:
                nueva_version, _fecha = guardar_modulo_prompt(
                    clave, modulo, caja.get("1.0", "end"))
            except Exception:
                estado.configure(
                    text="NO VALIDADO: no se pudo guardar el módulo.",
                    text_color=ROJO)
                return
            _registrar("sistema", "kernel_prompt", "ok",
                       f"ia={clave} modulo={modulo} "
                       f"version={nueva_version}")
            self._cerrar_editor_prompt()
            self._mostrar_tab("ia")
            self.lbl_temp_estado.configure(
                text=f"Guardado {INFO_IA[clave][0]} · {titulos[modulo]} "
                     f"v{nueva_version}. Aplica a la siguiente conversación.",
                text_color=VERDE)

        def cancelar():
            # Cancelar no escribe módulo, respaldo ni manifiesto.
            self._cerrar_editor_prompt()

        ctk.CTkButton(
            fila, text="Guardar", width=150, fg_color="transparent",
            border_width=1, border_color=color, text_color=color,
            command=guardar).pack(side="left", padx=(0, 8))
        ctk.CTkButton(
            fila, text="Cancelar y volver a RED_NEURAL", width=260,
            fg_color="transparent", border_width=1,
            border_color=color, text_color=color,
            command=cancelar).pack(side="left")
        editor.bind("<Escape>", lambda _e: cancelar())
        caja.bind("<Escape>", lambda _e: cancelar())
        self._editor_prompt = editor
        editor.lift()
        caja.focus_set()
    # -- UTIL_DECK -----------------------------------------------------
    def _tab_herramientas(self, cuerpo):
        admin = _permiso("lab.execute")
        tarjeta=self._tarjeta(cuerpo,"Utilidades","Cada herramienta declara si necesita privilegios y si puede borrar algo.")
        for nombre, desc, sudo, borra in HERRAMIENTAS_PUBLICAS:
            self._tarjeta_herramienta(cuerpo, nombre, desc, sudo, borra, VERDE)
        self._texto(cuerpo, "Modo experto / Laboratorio", tamano=13, negrita=True)
        if not admin:
            self._texto(cuerpo, "El Laboratorio se ejecuta solo con "
                                "GHOST o FIXER. Vista informativa:")
            for nombre, desc in LABORATORIO:
                self._tarjeta_informativa(cuerpo, nombre, desc)
            ctk.CTkButton(
                cuerpo, text="Ejecutar laboratorio · Requiere GHOST",
                width=320, fg_color="transparent", border_width=1,
                border_color=MORADO, text_color=MORADO,
                state="disabled").pack(anchor="w", padx=12, pady=6)
            return
        self.experto_var = ctk.BooleanVar(value=self._modo_experto)
        ctk.CTkSwitch(cuerpo, text="Modo experto", variable=self.experto_var,
                      command=self._alternar_experto).pack(
            anchor="w", padx=12, pady=4)
        if not self._modo_experto:
            self._texto(cuerpo, "Activa el modo experto para las herramientas "
                               "avanzadas y el Laboratorio.")
            return
        for nombre, desc, sudo, borra in HERRAMIENTAS_AVANZADAS:
            self._tarjeta_herramienta(cuerpo, nombre, desc, sudo, borra,
                                      MORADO, avanzada=True)
        self._texto(cuerpo, "Laboratorio — estudio defensivo", tamano=13, negrita=True)
        self._texto(cuerpo, "Estudio defensivo con terminal dedicada. Estas herramientas no se distribuyen en el repositorio público.")
        for nombre, desc in LABORATORIO:
            self._tarjeta_informativa(cuerpo, nombre, desc, laboratorio=True)

    def _alternar_experto(self):
        self._modo_experto = bool(self.experto_var.get())
        if self._modo_experto:
            self.lbl_terminal.configure(text="TERMINAL DE LABORATORIO")
            self._escribir_salida(
                "Terminal de laboratorio. Estudio defensivo, "
                "solo GHOST/FIXER.\n",
                limpiar=True)
        self._mostrar_tab("herramientas")
        if self._modo_experto:
            self.lbl_terminal.configure(text="TERMINAL DE LABORATORIO")

    def _tarjeta_informativa(self, cuerpo, nombre, desc, laboratorio=False):
        tarjeta = ctk.CTkFrame(cuerpo, fg_color="#0a0a0a", corner_radius=8,
                               border_width=1, border_color=BORDE)
        tarjeta.pack(fill="x", padx=12, pady=4)
        _titulo = (nombre.replace('scs_', '').replace('.sh', '')
                   .replace('_', ' ').upper())  # OPT-P2-V1
        ctk.CTkLabel(tarjeta, text=_titulo,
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
        # ROLES-BD-V1: públicas util_deck.run (RUNNER), avanzadas
        # lab.execute (GHOST). Sin permiso: deshabilitado visible.
        _clave_permiso = "lab.execute" if avanzada else "util_deck.run"
        _requiere = "GHOST" if avanzada else "RUNNER"
        _puede = _permiso(_clave_permiso)
        _estado = "normal" if _puede else "disabled"
        tarjeta = ctk.CTkFrame(cuerpo, fg_color="#0a0a0a", corner_radius=8,
                               border_width=1, border_color=BORDE)
        tarjeta.pack(fill="x", padx=12, pady=4)
        _titulo = (nombre.replace('scs_', '').replace('.sh', '')
                   .replace('_', ' ').upper())  # OPT-P2-V1
        ctk.CTkLabel(tarjeta, text=_titulo,
                     font=ctk.CTkFont(family="JetBrains Mono", size=12,
                                      weight="bold"),
                     text_color=color).pack(anchor="w", padx=10, pady=(6, 0))
        ctk.CTkLabel(tarjeta, text=desc, font=ctk.CTkFont(size=11),
                     text_color="white", wraplength=680, justify="left").pack(
            anchor="w", padx=10)
        ctk.CTkLabel(tarjeta, text=(
            f"{'Root con confirmación' if sudo == 'Sí' else 'Sin root'} · {borra}"),  # OPT-P2-V1
                     font=ctk.CTkFont(family="JetBrains Mono", size=10),
                     text_color=GRIS).pack(anchor="w", padx=10, pady=(0, 4))
        if nombre == "scs_usb_forge.sh":
            self._tarjeta_usbforge(tarjeta, color)
        elif nombre == "scs_siphon.sh":
            fila = ctk.CTkFrame(tarjeta, fg_color="transparent")
            fila.pack(fill="x", padx=10, pady=(0, 8))
            for etiqueta, modo in [("Iniciar", "start"),
                                   ("Detener", "stop"),
                                   ("Estado", "status")]:
                ctk.CTkButton(fila,
                              text=etiqueta if _puede
                              else f"{etiqueta} · Requiere {_requiere}",
                              width=110 if _puede else 210,
                              state=_estado,
                              fg_color="transparent", border_width=1,
                              border_color=ROJO if modo == "start" else color,
                              text_color=ROJO if modo == "start" else color,
                              command=lambda m=modo: self._ejecutar_simple(
                                  "scs_siphon.sh", [m])).pack(
                    side="left", padx=(0, 8))
        elif nombre in HERRAMIENTAS_LARGAS:
            ctk.CTkButton(
                tarjeta,
                text="Ejecutar auditoría (puede tardar)" if _puede
                else f"Ejecutar auditoría · Requiere {_requiere}",
                width=300, state=_estado,
                fg_color="transparent", border_width=1,
                          border_color=color, text_color=color,
                          command=lambda n=nombre: self._ejecutar_auditoria(n)).pack(
                anchor="w", padx=10, pady=(0, 8))
        elif nombre in HERRAMIENTAS_CONECTADAS:
            placeholder, modo = HERRAMIENTAS_CONECTADAS[nombre]
            fila = ctk.CTkFrame(tarjeta, fg_color="transparent")
            fila.pack(fill="x", padx=10, pady=(0, 8))
            entrada = ctk.CTkEntry(fila, placeholder_text=placeholder)
            entrada.pack(side="left", fill="x", expand=True, padx=(0, 8))
            ctk.CTkButton(
                fila,
                text="Ejecutar" if _puede
                else f"Requiere {_requiere}",
                width=120 if _puede else 170, state=_estado,
                fg_color="transparent", border_width=1,
                          border_color=color, text_color=color,
                          command=lambda n=nombre, e=entrada, m=modo:
                          self._ejecutar_herramienta(n, e.get(), m)).pack(
                side="left")
        elif avanzada:
            existe = self._ruta_script(nombre) is not None
            ctk.CTkButton(
                tarjeta,
                text=("Ejecutar" if existe
                      else "NO VALIDADO: script no presente") if _puede
                else f"Ejecutar · Requiere {_requiere}",
                width=300, fg_color="transparent", border_width=1,
                border_color=color, text_color=color,
                state="normal" if (existe and _puede) else "disabled",
                command=lambda n=nombre: self._ejecutar_simple(n, [])).pack(
                anchor="w", padx=10, pady=(0, 8))
        else:
            ctk.CTkButton(tarjeta, text="No disponible", width=220,
                          fg_color="transparent", border_width=1,
                          border_color=color, text_color=color,
                          state="disabled").pack(anchor="w", padx=10, pady=(0, 8))

    def _tarjeta_usbforge(self, tarjeta, color):
        _puede_usb = _permiso("util_deck.run")
        self._usb_confirmando = False
        entrada_iso = ctk.CTkEntry(
            tarjeta, placeholder_text="Ruta de la ISO, ej. /ruta/kali.iso")
        entrada_iso.pack(fill="x", padx=10, pady=(0, 6))
        fila = ctk.CTkFrame(tarjeta, fg_color="transparent")
        fila.pack(fill="x", padx=10, pady=(0, 8))
        entrada_disp = ctk.CTkEntry(fila, placeholder_text="USB completo, ej. /dev/sdb")
        entrada_disp.pack(side="left", fill="x", expand=True, padx=(0, 8))
        ctk.CTkButton(fila,
                      text="Listar discos" if _puede_usb
                      else "Requiere RUNNER",
                      width=130 if _puede_usb else 170,
                      state="normal" if _puede_usb else "disabled",
                      fg_color="transparent", border_width=1,
                      border_color=color, text_color=color,
                      command=lambda: self._ejecutar_simple(
                          "scs_usb_forge.sh", ["list"])).pack(
            side="left", padx=(0, 8))
        self._boton_grabar = ctk.CTkButton(
            fila,
            text="Grabar USB" if _puede_usb else "Requiere RUNNER",
            width=130 if _puede_usb else 170,
            state="normal" if _puede_usb else "disabled",
            fg_color="transparent",
            border_width=1, border_color=ROJO, text_color=ROJO,
            command=lambda: self._grabar_usb(entrada_iso.get(),
                                              entrada_disp.get()))
        self._boton_grabar.pack(side="left")

    def _ruta_script(self, nombre):
        for carpeta in ("util_deck", "lab", "cpx", "pnx", "xnx"):
            ruta = _raiz() / "TrinityOX" / carpeta / nombre
            if ruta.is_file():
                return ruta
        return None

    def _grabar_usb(self, iso, disp):
        if not _permiso("util_deck.run"):
            self._escribir_salida("> Requiere RUNNER.\n", limpiar=True)
            return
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
        ruta = self._ruta_script("scs_usb_forge.sh")
        if ruta is None:
            self._escribir_salida("> [!!] No encontrado: scs_usb_forge.sh\n",
                                  limpiar=True)
            return
        self._escribir_salida("> Confirmado. Esperando pkexec...\n", limpiar=True)
        threading.Thread(target=self._hilo_proceso, args=(
            ["pkexec", "bash", str(ruta), "write", iso, disp, "--confirmar"],),
            daemon=True).start()

    def _ejecutar_simple(self, nombre, args_extra):
        _avanzadas = {n for n, _d, _s, _b in HERRAMIENTAS_AVANZADAS}
        _clave = "lab.execute" if nombre in _avanzadas else "util_deck.run"
        if not _permiso(_clave):
            self._escribir_salida(
                "> Requiere GHOST.\n" if _clave == "lab.execute"
                else "> Requiere RUNNER.\n", limpiar=True)
            return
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
        if not _permiso("util_deck.run"):
            self._escribir_salida("> Requiere RUNNER.\n", limpiar=True)
            return
        ruta = self._ruta_script(nombre)
        if ruta is None:
            self._escribir_salida(f"> [!!] No encontrado: {nombre}\n", limpiar=True)
            return
        self._escribir_salida(f"> Ejecutando {nombre} ... solo audita.\n",
                              limpiar=True)
        threading.Thread(target=self._hilo_proceso,
                         args=(["bash", str(ruta)],), daemon=True).start()

    def _ejecutar_herramienta(self, nombre, dato, modo):
        _avanzadas = {n for n, _d, _s, _b in HERRAMIENTAS_AVANZADAS}
        _clave = "lab.execute" if nombre in _avanzadas else "util_deck.run"
        if not _permiso(_clave):
            self._escribir_salida(
                "> Requiere GHOST.\n" if _clave == "lab.execute"
                else "> Requiere RUNNER.\n", limpiar=True)
            return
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
        # OPT-P0-V1 un trabajo a la vez tambien en UTIL_DECK.
        if not _coord_tomar(self, 'util_deck'):
            self.after(0, lambda: self._escribir_salida(
                '> Otra IA esta trabajando; espera a que termine.\n'))
            return
        try:
            self._hilo_proceso_real(args)
        finally:
            _coord_liberar(self)

    def _hilo_proceso_real(self, args):
        nombre_script = next((Path(a).name for a in args
                              if str(a).endswith(".sh")), "proceso")
        self._script_actual = nombre_script
        self._script_cancelado = False
        if _reg:
            _reg.script(nombre_script, "inicio")
        try:
            env = dict(os.environ); env["SCS_APP"] = "1"
            proc = subprocess.Popen(args, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT,
                                    stdin=subprocess.DEVNULL, text=True,
                                    env=env, start_new_session=True)
            self._proc_herramienta = proc
            if _procesos:
                _procesos.registrar(proc, nombre_script, "util_deck")
            self.after(0, lambda: self._estado_cancelar(True))
            for linea in proc.stdout:
                self._opt_buffer = getattr(self, '_opt_buffer', [])
                self._opt_buffer.append(linea)  # OPT-P1-V1 lote
                if not getattr(self, '_opt_drenando', False):
                    self._opt_drenando = True
                    self.after(0, self._opt_drenar_salida)
            proc.wait()
            if _procesos:
                _procesos.olvidar(proc)
            if _reg:
                _reg.script(nombre_script,
                            "cancelado" if self._script_cancelado else
                            ("fin" if proc.returncode == 0 else "error"),
                            f"codigo={proc.returncode}")
            self._proc_herramienta = None
            self.after(0, lambda: self._estado_cancelar(False))
            if proc.returncode == 0:
                _sonido("fin")
            elif proc.returncode is not None:
                self.after(0, lambda c=proc.returncode: self._escribir_salida(
                    f"> Proceso terminado con código {c}.\n"))
        except Exception as error:
            if _reg:
                _reg.script(nombre_script, "error", str(error))
                _reg.excepcion("util_deck", error)
            self.after(0, lambda e=error: self._escribir_salida(f"[!!] Error: {e}\n"))

    def _estado_cancelar(self, activo):
        boton = getattr(self, "_boton_cancelar", None)
        if boton is not None and boton.winfo_exists():
            boton.configure(state="normal" if activo else "disabled")

    def _cancelar_herramienta(self):
        proc = self._proc_herramienta
        if proc is None or proc.poll() is not None:
            return
        self._script_cancelado = True
        self._escribir_salida("> Cancelando proceso...\n")
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        except Exception:
            try:
                proc.terminate()
            except Exception:
                pass

    def _opt_drenar_salida(self):
        # OPT-P1-V1 pinta maximo 200 lineas por callback.
        buffer = getattr(self, "_opt_buffer", [])
        lote, self._opt_buffer = buffer[:200], buffer[200:]
        if lote:
            self._escribir_salida("".join(lote))
        if self._opt_buffer:
            self.after(50, self._opt_drenar_salida)
        else:
            self._opt_drenando = False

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
        try:  # OPT-P1-V1 tope de salida
            _lineas = int(caja.index("end-1c").split(".")[0])
            if _lineas > 2000:
                caja.delete("1.0", f"{_lineas - 2000}.0")
        except Exception:
            pass
        caja.configure(state="disabled")


    # -- HARDWARE -----------------------------------------------------------
    def _tab_sistema(self, cuerpo):
        tarjeta = self._tarjeta(
            cuerpo, "Telemetría de salud interna",
            "Estado de los módulos del aplicativo, solo en este equipo.")
        self.lbl_telemetria = self._texto(tarjeta, "Consultando…", color=GRIS)
        tarjeta = self._tarjeta(
            cuerpo, "Equipo y red",
            "Datos locales con privacidad por defecto.")
        self._filas_sistema = {}
        for clave, etiqueta in [
                ("interfaz", "Interfaz activa"), ("gateway", "Gateway"),
                ("dns", "DNS"), ("latencia", "Latencia a gateway"),
                ("trafico", "Tráfico de la sesión"),
                ("puertos", "Puertos en escucha"),
                ("puertos_detalle", "Detalle de puertos"),
                ("ufw", "Firewall UFW"),
                ("servicios_fallidos", "Servicios fallidos"),
                ("uptime", "Tiempo encendido"), ("kernel", "Kernel"),
                ("disco", "Disco"), ("ram", "RAM"),
                ("actualizaciones", "Actualizaciones del sistema pendientes"),
                ("ip_publica", "IP pública")]:
            fila = ctk.CTkFrame(tarjeta, fg_color="transparent")
            fila.pack(fill="x", padx=12, pady=1)
            ctk.CTkLabel(fila, text=etiqueta, width=230,
                         font=ctk.CTkFont(size=11, weight="bold"),
                         text_color=GRIS, anchor="w").pack(side="left")
            lbl = ctk.CTkLabel(fila, text="…", font=ctk.CTkFont(size=11),
                               text_color="white", wraplength=420,
                               justify="left", anchor="w")
            lbl.pack(side="left", fill="x", expand=True)
            self._filas_sistema[clave] = lbl
        fila = ctk.CTkFrame(tarjeta, fg_color="transparent")
        fila.pack(fill="x", padx=12, pady=(6, 8))
        ctk.CTkButton(fila, text="Actualizar ahora", width=160,
                      fg_color=self.color_turno, text_color="black",
                      font=ctk.CTkFont(size=12, weight="bold"),
                      command=self._refrescar_sistema).pack(
            side="left", padx=(0, 8))
        ctk.CTkButton(
            fila,
            text="Revelar IP/gateway/DNS (10 s)"
            if _permiso("hardware.detail")
            else "Revelar IP/gateway/DNS · Requiere FIXER",
            width=230 if _permiso("hardware.detail") else 330,
            fg_color="transparent", border_width=1,
            border_color=ROJO, text_color=ROJO,
            state="normal" if _permiso("hardware.detail") else "disabled",
            command=self._revelar_temporal).pack(side="left")

        tarjeta = self._tarjeta(
            cuerpo, "Registro de eventos",
            "Accesos, errores, scripts, seguridad, sistema y roles, "
            "con filtro por categoría y nivel en vivo.")
        if not _permiso("audit.view"):
            self._texto(tarjeta, "Registro de eventos · Requiere RUNNER",
                        color=GRIS)
            ctk.CTkButton(
                tarjeta, text="Ver registro · Requiere RUNNER",
                width=300, fg_color="transparent", border_width=1,
                border_color=GRIS, text_color=GRIS,
                state="disabled").pack(anchor="w", padx=12, pady=(2, 8))
            self._refrescar_sistema()
            self._programar_refresco()
            return
        prefs = self._prefs()
        fila = ctk.CTkFrame(tarjeta, fg_color="transparent")
        fila.pack(fill="x", padx=12, pady=(2, 4))
        ctk.CTkLabel(fila, text="Categoría:", font=ctk.CTkFont(size=11),
                     text_color="white").pack(side="left", padx=(0, 8))
        self.logger_categoria_var = ctk.StringVar(value="todas")
        ctk.CTkOptionMenu(
            fila, values=["todas", "accesos", "errores", "scripts",
                          "seguridad", "sistema", "roles", "historial"],
            variable=self.logger_categoria_var, width=130,
            command=lambda _v: self._refrescar_sistema()).pack(
            side="left", padx=(0, 12))
        ctk.CTkLabel(fila, text="Nivel mínimo:", font=ctk.CTkFont(size=11),
                     text_color="white").pack(side="left", padx=(0, 8))
        self.logger_nivel_var = ctk.StringVar(
            value=prefs.get("logger_nivel", "info"))
        ctk.CTkOptionMenu(
            fila, values=["debug", "info", "warn", "error"],
            variable=self.logger_nivel_var, width=120,
            command=self._cambiar_logger).pack(side="left", padx=(0, 12))
        self.logger_silencio_var = ctk.BooleanVar(
            value=bool(prefs.get("logger_silencio_produccion")))
        ctk.CTkSwitch(tarjeta, text="Silenciar en producción (solo warn/error)",
                      variable=self.logger_silencio_var,
                      command=self._cambiar_logger).pack(
            anchor="w", padx=12, pady=2)
        self.lbl_logs_hora = self._texto(tarjeta, "", color=GRIS, tamano=10)
        self.txt_logs = ctk.CTkTextbox(tarjeta, height=170,
                                       font=("JetBrains Mono", 11))
        self.txt_logs.pack(fill="x", padx=12, pady=(2, 8))
        self.txt_logs.configure(state="disabled")
        self._refrescar_sistema()
        self._programar_refresco()

    def _cambiar_logger(self, _valor=None):
        self._guardar_pref("logger_nivel", self.logger_nivel_var.get())
        self._guardar_pref("logger_silencio_produccion",
                           bool(self.logger_silencio_var.get()))
        self._refrescar_sistema()

    def _programar_refresco(self):
        token = self._token_sistema
        def tick():
            if token != self._token_sistema or self._tab_actual != "sistema":
                return
            self._refrescar_sistema()
            self.after(5000, tick)
        self.after(5000, tick)

    def _revelar_temporal(self):
        if not _permiso("hardware.detail") or not self._revelado:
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
        # LOGS-ROLES-V1: variables Tk solo en hilo principal.
        nivel = getattr(self, "logger_nivel_var", None)
        nivel = nivel.get() if nivel else "info"
        silencio = getattr(self, "logger_silencio_var", None)
        silencio = bool(silencio.get()) if silencio else False
        _cat_var = getattr(self, "logger_categoria_var", None)
        categoria = _cat_var.get() if _cat_var else "todas"
        _alc = _alcance("audit.view")
        _yo = (_sesion.usuario() if _sesion else None)
        def hilo():
            datos = _sis.datos_sistema(_raiz(), self._base_trafico) \
                if _sis else {}
            try:
                if _salud:
                    modulos = _salud.telemetria_modulos(_raiz())
                    estado_log = _salud.estado_logger(
                        _raiz(), nivel, silencio, categoria=categoria,
                        usuario=_yo, alcance=_alc)
                    logs, conteos = (estado_log["texto"],
                                     estado_log["conteos"])
                else:
                    modulos, logs, conteos = [], "NO VALIDADO", {}
            except Exception as error:
                modulos, conteos = [], {}
                logs = f"NO VALIDADO: no se pudo leer el registro ({error})."
            cache = _kcfg.estado_cache(_raiz()) if _kcfg else "NO VALIDADO"
            def pintar():
                if token != self._token_sistema \
                        or self._tab_actual != "sistema":
                    return
                self._datos = datos
                self._base_trafico = datos.get("base_trafico")
                lineas = [f"{nombre}: {estado} · {detalle}"
                          for nombre, estado, detalle in modulos]
                lineas.append(f"Caché: {cache}")
                self.lbl_telemetria.configure(text="\n".join(lineas))
                self._pintar_datos()
                if not hasattr(self, "txt_logs") \
                        or not self.txt_logs.winfo_exists():
                    return
                self.txt_logs.configure(state="normal")
                self.txt_logs.delete("0.0", "end")
                self.txt_logs.insert("0.0", logs)
                self.txt_logs.see("end")
                self.txt_logs.configure(state="disabled")
                self.lbl_logs_hora.configure(
                    text=f"Última actualización: {datetime.now():%H:%M:%S} · "
                         f"eventos {conteos}")
            try:
                self.after(0, pintar)
            except Exception:
                pass
        threading.Thread(target=hilo, daemon=True).start()

    def _pintar_datos(self):
        d = self._datos
        if not d or not hasattr(self, "_filas_sistema"):
            return
        admin = _permiso("hardware.detail")
        mostrar = (self._revelado.mostrar if admin and self._revelado
                   else _sis.enmascarar_ip)
        valores = {
            "interfaz": d.get("interfaz", "NO VALIDADO"),
            "gateway": mostrar(d.get("gateway", "NO VALIDADO")),
            "dns": mostrar(d.get("dns", "NO VALIDADO")),
            "latencia": d.get("latencia", "NO VALIDADO"),
            "trafico": d.get("trafico", "NO VALIDADO"),
            "puertos": d.get("puertos", "NO VALIDADO"),
            "puertos_detalle": (", ".join(d.get("puertos_detalle", [])[:12])
                                if admin and d.get("puertos_detalle")
                                else "solo FIXER (hardware.detail)"),
            "ufw": d.get("ufw", "NO VALIDADO"),
            "servicios_fallidos": d.get("servicios_fallidos", "NO VALIDADO"),
            "uptime": d.get("uptime", "NO VALIDADO"),
            "kernel": d.get("kernel", "NO VALIDADO"),
            "disco": d.get("disco", "NO VALIDADO"),
            "ram": d.get("ram", "NO VALIDADO"),
            "actualizaciones": d.get("actualizaciones", "NO VALIDADO"),
            "ip_publica": mostrar(d.get("ip_publica", "NO VALIDADO")),
        }
        for clave, lbl in self._filas_sistema.items():
            lbl.configure(text=str(valores.get(clave, "NO VALIDADO")))

    # -- DOSSIER ------------------------------------------------------------
    def _tab_acerca(self, cuerpo):
        tarjeta = self._tarjeta(
            cuerpo, "Propósito",
            "SCS protege con discreción a quienes el sistema deja fuera, "
            "con una Trinity de tres inteligencias en una sola ventana.")
        self._texto(tarjeta, "Misión: protección y discreción absoluta, con "
                             "lealtad a la justicia. Visión: la privacidad es "
                             "un derecho inalienable, no un privilegio.")
        self._texto(tarjeta, "Valores: LEALTAD · PRECISIÓN · EVOLUCIÓN. "
                             "El futuro no se predice, se compila.",
                    color=self.color_turno)
        tarjeta = self._tarjeta(cuerpo, "Identidad y versión",
                                "BigShadow Labs · Core System (SCS_App).")
        self._texto(tarjeta, "Versión 0.1.0 Beta «Génesis» · TrinityOX: "
                             "PrimeNodeX piensa, XentinelX ve, CypherX defiende.")
        tarjeta = self._tarjeta(cuerpo, "Créditos y autoría",
                                "BigShadow Labs y las personas que colaboran "
                                "en el repositorio público.")
        tarjeta = self._tarjeta(cuerpo, "Contacto y canales oficiales",
                                "La web pública es el canal oficial.")
        self._boton(tarjeta, "¿Quieres conocer más?",
                    lambda: webbrowser.open(
                        "https://bigshadowlabs.pages.dev/"))
        documentos = [
            ("Política de privacidad",
             "Qué datos permanecen locales y cuáles salen, y cuándo.",
             "docs/privacidad.md"),
            ("Términos y condiciones",
             "Condiciones de uso del aplicativo y del laboratorio.",
             "docs/terminos.md"),
            ("Licencia",
             "Licencia del código publicado en el repositorio.",
             "LICENSE"),
            ("Transparencia de datos",
             "Local primero: sin telemetría externa, llaves solo en .env.",
             "docs/privacidad.md"),
            ("Uso responsable",
             "Laboratorio solo en sistemas propios o con autorización expresa.",
             "docs/terminos.md"),
        ]
        for titulo, descripcion, rel in documentos:
            tarjeta = self._tarjeta(cuerpo, titulo, descripcion)
            self._boton(tarjeta, "Abrir documento",
                        lambda t=titulo, r=rel: self._abrir_documento(t, r))
        self.lbl_dossier = self._texto(cuerpo, "", color=GRIS)

    def _cerrar_documento(self):
        visor = getattr(self, "_visor_documento", None)
        self._visor_documento = None
        if visor is not None:
            try:
                visor.destroy()
            except Exception:
                pass

    def _abrir_documento(self, titulo, rel):
        """Visor interno en la misma ventana: sin navegador, sin rutas,
        solo lectura y sin selección/copia por atajos ni clic derecho.
        Cerrar vuelve a DOSSIER. No puede impedir capturas del sistema."""
        if _DOCUMENTOS_DOSSIER.get(rel) is None:
            self.lbl_dossier.configure(
                text="NO VALIDADO: documento no reconocido.")
            return
        raiz = _raiz().resolve()
        ruta = (raiz / rel).resolve()
        try:
            if raiz not in ruta.parents or not ruta.is_file():
                raise FileNotFoundError
            bloques = documento_bloques(
                ruta.read_text(encoding="utf-8", errors="ignore"))
            if not bloques:
                raise ValueError
        except Exception:
            self.lbl_dossier.configure(
                text="NO VALIDADO: no se pudo abrir el documento.")
            return
        self._cerrar_documento()
        visor = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=10,
                             border_width=1, border_color=self.color_turno)
        visor.place(relx=0.5, rely=0.5, relwidth=0.94, relheight=0.90,
                    anchor="center")
        visor.grid_columnconfigure(0, weight=1)
        visor.grid_rowconfigure(2, weight=1)
        ctk.CTkLabel(visor, text=titulo,
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color=self.color_turno).grid(
            row=0, column=0, sticky="w", padx=16, pady=(12, 0))
        ctk.CTkLabel(
            visor,
            text="Vista interna de solo lectura · DOSSIER",
            font=ctk.CTkFont(size=11), text_color=GRIS).grid(
            row=1, column=0, sticky="w", padx=16, pady=(0, 8))
        caja = ctk.CTkTextbox(visor, font=ctk.CTkFont(size=12),
                              fg_color="#050505", text_color="white",
                              border_width=1, border_color=BORDE,
                              wrap="word")
        caja.grid(row=2, column=0, sticky="nsew", padx=16, pady=(0, 8))
        for etiqueta, fuente, color in [
                ("h1", ctk.CTkFont(size=18, weight="bold"), self.color_turno),
                ("h2", ctk.CTkFont(size=15, weight="bold"), self.color_turno),
                ("h3", ctk.CTkFont(size=13, weight="bold"), "white"),
                ("p", ctk.CTkFont(size=12), "white"),
                ("li", ctk.CTkFont(size=12), "white"),
                ("cita", ctk.CTkFont(size=12, slant="italic"), GRIS),
                ("codigo", ctk.CTkFont(family="JetBrains Mono", size=11), GRIS),
                ("negrita", ctk.CTkFont(size=12, weight="bold"), "white")]:
            try:
                caja.tag_config(etiqueta, font=fuente, foreground=color,
                                spacing3=6)
            except Exception:
                pass
        for tipo, texto in bloques:
            _insertar_con_negritas(caja, texto + "\n", tipo)
        caja.configure(state="disabled")
        # Sin selección/copia: atajos, eventos virtuales y clic derecho.
        for secuencia in ("<<Copy>>", "<<Cut>>", "<Control-c>", "<Control-C>",
                          "<Control-x>", "<Control-X>", "<Control-a>",
                          "<Control-A>", "<Button-3>", "<Shift-Button-1>",
                          "<B1-Motion>"):
            try:
                caja.bind(secuencia, lambda _e: "break")
            except Exception:
                pass
        try:
            caja._textbox.configure(exportselection=False)
            for secuencia in ("<<Copy>>", "<<Cut>>", "<Control-c>",
                              "<Control-C>", "<Control-x>", "<Control-X>",
                              "<Control-a>", "<Control-A>", "<Button-3>"):
                caja._textbox.bind(secuencia, lambda _e: "break")
        except Exception:
            pass
        cerrar = ctk.CTkButton(
            visor, text="Cerrar y volver a DOSSIER", width=240,
            fg_color="transparent", border_width=1,
            border_color=self.color_turno, text_color=self.color_turno,
            command=self._cerrar_documento)
        cerrar.grid(row=3, column=0, sticky="w", padx=16, pady=(0, 12))
        visor.bind("<Escape>", lambda _e: self._cerrar_documento())
        caja.bind("<Escape>", lambda _e: self._cerrar_documento())
        self._visor_documento = visor
        visor.lift()
        cerrar.focus_set()


ExtrasFrameAlias = ExtrasFrame
ConfiguracionFrame = ExtrasFrame
KernelFrame = ExtrasFrame
