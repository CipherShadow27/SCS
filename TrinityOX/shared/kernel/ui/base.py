"""KERNEL: imports y utilidades."""
# TrinityOX/shared/kernel/ui/pantalla.py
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
    from ui.screens.kernel_frame import sistema as _sis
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
    for base in [Path(__file__).resolve().parents[4], Path.cwd()]:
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

__all__ = [n for n in dir() if not n.startswith("__")]
