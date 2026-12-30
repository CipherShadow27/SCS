# ROLES-BD-V1
# core/roles_db.py — Base de datos local de roles de SCS (beta).
#
# Nombres tradicionales por dentro (admin/operator/viewer/lab_admin),
# nombres cyberpunk por fuera (FIXER/RUNNER/VIGÍA/GHOST). El código de
# pantallas pregunta por permiso (``tiene_permiso('prompts.edit')``),
# nunca por nombre de rol.
#
# Este módulo es la capa de datos: esquema SQLite en ``db/scs.db``
# (permisos 600, fuera de git), catálogo de roles/permisos y su matriz,
# hash de contraseñas con scrypt de la librería estándar, migración
# desde el alfa (``data/users.json`` y ``db/bigshadow.db`` legacy) y
# auditoría en ``audit_events`` + ``logs/roles.log``.
#
# Ninguna función pública devuelve hashes de contraseña ni códigos de
# recuperación. Los informes de migración solo llevan conteos y nombres
# de usuario.
#
# Destino en el repo: ``core/roles_db.py``. En ``roles_src/`` se llama
# ``core_roles_db.py`` para poder probarlo sin tocar el repo clonado;
# los imports de los módulos hermanos aceptan ambas ubicaciones.
import base64
import hashlib
import hmac
import importlib
import json
import os
import re
import secrets
import sqlite3
import sys
import threading
from datetime import datetime, timezone
from pathlib import Path

SCHEMA_VERSION = "1"
DB_RELATIVA = Path("db") / "scs.db"

# ---------------------------------------------------------------------------
# Catálogo: roles, permisos y matriz (diseño BD de roles, §1 y §3)
# ---------------------------------------------------------------------------

# Orden de presentación en UI: de máximos permisos a solo lectura.
ROLES = {
    "admin": {
        "ui_name": "FIXER",
        "description": "Máximos permisos. Administra usuarios, prompts y sistema.",
        "color": "rojo",
    },
    "operator": {
        "ui_name": "RUNNER",
        "description": "Opera módulos y scripts normales. Sin laboratorio ni prompts.",
        "color": "verde",
    },
    "viewer": {
        "ui_name": "VIGÍA",
        "description": "Solo lectura. Ve estado y documentos, pregunta a la Trinity, no ejecuta nada.",
        "color": "gris_azul",
    },
    "lab_admin": {
        "ui_name": "GHOST",
        "description": "Laboratorio autorizado. Ejecuta herramientas de estudio.",
        "color": "morado",
    },
}

# (clave, descripción legible, categoría/pantalla)
PERMISOS = (
    ("genesis.view", "Ver Génesis y dock", "genesis"),
    ("modules.run", "Ejecutar scripts PNX/XNX/CPX normales", "genesis"),
    ("scripts.root", "Acciones root CPX vía pkexec + confirmación", "genesis"),
    ("chat.use", "Chat con la Trinity", "chat"),
    ("chat.commands", "Comandos de chat (/ayuda, /engaño, …)", "chat"),
    ("kernel.view", "Entrar a KERNEL", "kernel"),
    ("kernel.prefs", "Sonido, idioma/formato, arranque, canal", "kernel"),
    ("kernel.cleanup", "Limpieza de caché/procesos hijos", "kernel"),
    ("updates.check", "Comprobar cambios manualmente", "kernel"),
    ("red_neural.view", "Ver roles/límites/estado nube-local", "red_neural"),
    ("prompts.view", "Ver módulos de prompt", "red_neural"),
    ("prompts.edit", "Editar prompts en el visor interno", "red_neural"),
    ("temperatures.edit", "Mover y guardar temperaturas", "red_neural"),
    ("util_deck.view", "Ver utilidades", "util_deck"),
    ("util_deck.run", "Ejecutar utilidades públicas", "util_deck"),
    ("lab.view", "Ver Laboratorio y «Ver qué hace»", "laboratorio"),
    ("lab.execute", "Ejecutar herramientas de laboratorio", "laboratorio"),
    ("hardware.view", "Telemetría y equipo/red enmascarado", "hardware"),
    ("hardware.detail", "Detalle de puertos y revelar IP/gateway/DNS", "hardware"),
    ("audit.view", "Registro de eventos con filtros", "hardware"),
    ("dossier.view", "Documentos internos DOSSIER", "dossier"),
    ("users.manage", "Altas/bajas/activar usuarios", "kernel"),
    ("roles.manage", "Conceder/quitar roles", "kernel"),
)
PERMISOS_CLAVES = tuple(p[0] for p in PERMISOS)

# Alcances: "total" (sin restricción), "propio" (solo lo propio:
# preferencias propias, registro propio), "lectura" (vista informativa
# sin ejecutar) y "solo_ayuda" (chat.commands limitado a /ayuda).
# La matriz del diseño marca esos casos con (✔); aquí se guardan como
# alcance en role_permissions.scope para no perder el matiz.
ALCANCES = ("total", "propio", "lectura", "solo_ayuda")
_PESO_ALCANCE = {"solo_ayuda": 1, "lectura": 2, "propio": 3, "total": 4}

_T = "total"
MATRIZ = {
    # FIXER: todo, incluido laboratorio y root.
    "admin": {clave: _T for clave in PERMISOS_CLAVES},
    "operator": {  # RUNNER
        "genesis.view": _T,
        "modules.run": _T,
        "chat.use": _T,
        "chat.commands": _T,
        "kernel.view": _T,
        "kernel.prefs": "propio",
        "updates.check": _T,
        "red_neural.view": _T,
        "util_deck.view": _T,
        "util_deck.run": _T,
        "lab.view": "lectura",
        "hardware.view": _T,
        "audit.view": "propio",
        "dossier.view": _T,
    },
    "viewer": {  # VIGÍA: ve y pregunta, no ejecuta.
        "genesis.view": _T,
        "chat.use": _T,
        "chat.commands": "solo_ayuda",
        "kernel.view": _T,
        "red_neural.view": _T,
        "util_deck.view": "lectura",
        "lab.view": "lectura",
        "hardware.view": _T,
        "dossier.view": _T,
    },
    "lab_admin": {  # GHOST: como RUNNER + laboratorio; root NO.
        "genesis.view": _T,
        "modules.run": _T,
        "chat.use": _T,
        "chat.commands": _T,
        "kernel.view": _T,
        "kernel.prefs": "propio",
        "updates.check": _T,
        "red_neural.view": _T,
        "util_deck.view": _T,
        "util_deck.run": _T,
        "lab.view": _T,
        "lab.execute": _T,
        "hardware.view": _T,
        "audit.view": "propio",
        "dossier.view": _T,
    },
}

# Alias aceptados al normalizar un rol (UI, legacy, sin acentos).
_ALIAS_ROL = {
    "admin": "admin", "administrador": "admin", "fixer": "admin",
    "maximos": "admin", "máximos": "admin", "maximos_permisos": "admin",
    "operator": "operator", "operador": "operator", "runner": "operator",
    "viewer": "viewer", "vigia": "viewer", "vigía": "viewer",
    "watcher": "viewer", "lectura": "viewer",
    "lab_admin": "lab_admin", "ghost": "lab_admin",
    "laboratorio": "lab_admin", "lab": "lab_admin",
}


class ErrorRoles(Exception):
    """Base de errores de roles/auth; el mensaje es apto para UI."""


class ValidacionError(ErrorRoles):
    pass


class PermisoDenegado(ErrorRoles):
    pass


class UsuarioNoExiste(ErrorRoles):
    pass


class UsuarioYaExiste(ErrorRoles):
    pass


class UltimoFixerProtegido(ErrorRoles):
    pass


def normalizar_rol(rol):
    """'FIXER'/'Vigía'/'admin' -> clave interna, o None si no existe."""
    if not rol:
        return None
    clave = str(rol).strip().lower().replace(" ", "_").replace("-", "_")
    return _ALIAS_ROL.get(clave)


def normalizar_roles(roles):
    """Lista de roles (internos o UI) -> lista interna sin duplicados.

    Lanza ValidacionError si alguno no existe: un rol inventado nunca
    se ignora en silencio.
    """
    if roles is None:
        return []
    if isinstance(roles, str):
        roles = [r for r in re.split(r"[+,/]", roles) if r.strip()]
    salida = []
    for rol in roles:
        interno = normalizar_rol(rol)
        if interno is None:
            raise ValidacionError("Rol no reconocido: %s" % str(rol)[:40])
        if interno not in salida:
            salida.append(interno)
    # Orden estable de presentación (FIXER primero).
    return [r for r in ROLES if r in salida]


def rol_ui(rol_interno):
    datos = ROLES.get(normalizar_rol(rol_interno) or "")
    return datos["ui_name"] if datos else "Sin rol"


def roles_ui(roles):
    return [ROLES[r]["ui_name"] for r in normalizar_roles(roles)]


def descripcion_rol(rol_interno):
    datos = ROLES.get(normalizar_rol(rol_interno) or "")
    return datos["description"] if datos else ""


def permisos_de_roles(roles):
    """Unión de permisos de varios roles: {clave: alcance_más_fuerte}."""
    union = {}
    for rol in normalizar_roles(roles):
        for clave, alcance in MATRIZ[rol].items():
            actual = union.get(clave)
            if actual is None or _PESO_ALCANCE[alcance] > _PESO_ALCANCE[actual]:
                union[clave] = alcance
    return union


def roles_con_permiso(clave, alcance="total"):
    """Roles UI que conceden un permiso (para «Requiere FIXER»)."""
    return [ROLES[r]["ui_name"] for r in ROLES
            if _PESO_ALCANCE.get(MATRIZ[r].get(clave), 0)
            >= _PESO_ALCANCE[alcance]]


def texto_requiere(clave):
    nombres = roles_con_permiso(clave)
    return "Requiere " + " o ".join(nombres) if nombres else "Sin acceso"


def catalogo_roles():
    return [{"key": k, "ui_name": v["ui_name"],
             "description": v["description"], "color": v["color"],
             "permisos": dict(MATRIZ[k])} for k, v in ROLES.items()]


def catalogo_permisos():
    return [{"key": c, "description": d, "category": cat}
            for c, d, cat in PERMISOS]


# ---------------------------------------------------------------------------
# Raíz de la instalación y conexión
# ---------------------------------------------------------------------------

def raiz_por_defecto():
    """Raíz SCS: padre de core/ en el repo; SCS_RAIZ si se declara."""
    declarada = os.environ.get("SCS_RAIZ", "").strip()
    if declarada:
        return Path(declarada).expanduser()
    aqui = Path(__file__).resolve().parent
    if aqui.name == "core":
        return aqui.parent
    return Path.cwd()


def ruta_db(raiz=None):
    return Path(raiz).expanduser() / DB_RELATIVA if raiz \
        else raiz_por_defecto() / DB_RELATIVA


def _ahora_iso(momento=None):
    momento = momento or datetime.now(timezone.utc)
    if momento.tzinfo is None:
        momento = momento.replace(tzinfo=timezone.utc)
    return momento.astimezone(timezone.utc).isoformat(timespec="seconds")


def conectar(raiz=None):
    """Abre db/scs.db creando carpeta/archivo con permisos cerrados.

    El archivo nace 600 (umask temporal + chmod explícito, también si
    ya existía con permisos más abiertos: se corrigen). Journal en
    modo DELETE para no dejar -wal/-shm con datos junto a la BD.
    """
    ruta = ruta_db(raiz)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(ruta.parent, 0o700)
    except OSError:
        pass
    if not ruta.exists():
        fd = os.open(str(ruta), os.O_CREAT | os.O_WRONLY, 0o600)
        os.close(fd)
    conn = sqlite3.connect(str(ruta), timeout=10.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = DELETE")
    conn.execute("PRAGMA synchronous = FULL")
    conn.execute("PRAGMA busy_timeout = 5000")
    try:
        os.chmod(ruta, 0o600)
    except OSError:
        pass
    return conn


_ENTRADAS_GITIGNORE = (
    "db/scs.db", "db/scs.db-journal", "db/bigshadow.db",
    "data/users.json", "data/users.json.migrado*",
    "logs/roles.log",
)


def asegurar_gitignore(raiz=None):
    """Garantiza que BD/hashes/logs de roles queden fuera de git.

    Añade solo las líneas que falten (o crea .gitignore si no existe);
    nunca reescribe el resto del archivo.
    """
    base = Path(raiz).expanduser() if raiz else raiz_por_defecto()
    ruta = base / ".gitignore"
    try:
        texto = ruta.read_text(encoding="utf-8", errors="ignore") \
            if ruta.is_file() else ""
    except OSError:
        return False
    presentes = {linea.strip() for linea in texto.splitlines()}
    faltan = [e for e in _ENTRADAS_GITIGNORE if e not in presentes]
    if not faltan:
        return True
    bloque = "\n# SCS roles: base de datos y credenciales locales\n" \
        + "\n".join(faltan) + "\n"
    try:
        with ruta.open("a", encoding="utf-8") as fh:
            if texto and not texto.endswith("\n"):
                fh.write("\n")
            fh.write(bloque)
    except OSError:
        return False
    return True


# ---------------------------------------------------------------------------
# Esquema y siembra (idempotente)
# ---------------------------------------------------------------------------

_ESQUEMA = """
CREATE TABLE IF NOT EXISTS schema_meta (
    key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE NOT NULL COLLATE NOCASE,
    display_name TEXT,
    password_hash TEXT NOT NULL,
    password_algo TEXT NOT NULL,
    password_salt TEXT,
    is_active INTEGER NOT NULL DEFAULT 1,
    must_change_password INTEGER NOT NULL DEFAULT 0,
    failed_attempts INTEGER NOT NULL DEFAULT 0,
    locked_until TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    last_login_at TEXT);
CREATE TABLE IF NOT EXISTS roles (
    id INTEGER PRIMARY KEY,
    key TEXT UNIQUE NOT NULL,
    ui_name TEXT NOT NULL,
    description TEXT NOT NULL,
    is_system INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS permissions (
    id INTEGER PRIMARY KEY,
    key TEXT UNIQUE NOT NULL,
    description TEXT NOT NULL,
    category TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS role_permissions (
    role_id INTEGER NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
    permission_id INTEGER NOT NULL REFERENCES permissions(id)
        ON DELETE CASCADE,
    scope TEXT NOT NULL DEFAULT 'total',
    PRIMARY KEY (role_id, permission_id));
CREATE TABLE IF NOT EXISTS user_roles (
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role_id INTEGER NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
    granted_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
    granted_at TEXT NOT NULL,
    PRIMARY KEY (user_id, role_id));
CREATE TABLE IF NOT EXISTS audit_events (
    id INTEGER PRIMARY KEY,
    ts TEXT NOT NULL,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    username TEXT,
    category TEXT NOT NULL,
    event TEXT NOT NULL,
    result TEXT NOT NULL,
    detail TEXT);
CREATE INDEX IF NOT EXISTS idx_audit_ts ON audit_events(ts);
CREATE INDEX IF NOT EXISTS idx_audit_user ON audit_events(username, ts);
CREATE TABLE IF NOT EXISTS recovery_codes (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    code_hash TEXT NOT NULL,
    created_at TEXT NOT NULL,
    used_at TEXT,
    revoked_at TEXT);
CREATE TABLE IF NOT EXISTS authorized_nodes (
    id INTEGER PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    username_key TEXT NOT NULL DEFAULT '',
    node TEXT NOT NULL,
    source TEXT NOT NULL DEFAULT 'legacy',
    created_at TEXT NOT NULL,
    UNIQUE (username_key, node));
CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash TEXT NOT NULL,
    created_at TEXT NOT NULL,
    expires_at TEXT,
    revoked_at TEXT);
"""


def inicializar_esquema(conn):
    """Crea tablas si faltan y siembra roles/permisos/matriz.

    Idempotente y reparador: si una versión futura cambia la matriz en
    código, la siembra la deja como dice el catálogo (los roles de
    sistema son cerrados en beta). No toca usuarios ni auditoría.
    """
    conn.executescript(_ESQUEMA)
    for clave, datos in ROLES.items():
        conn.execute(
            "INSERT INTO roles(key, ui_name, description, is_system) "
            "VALUES(?,?,?,1) ON CONFLICT(key) DO UPDATE SET "
            "ui_name=excluded.ui_name, description=excluded.description",
            (clave, datos["ui_name"], datos["description"]))
    for clave, descripcion, categoria in PERMISOS:
        conn.execute(
            "INSERT INTO permissions(key, description, category) "
            "VALUES(?,?,?) ON CONFLICT(key) DO UPDATE SET "
            "description=excluded.description, category=excluded.category",
            (clave, descripcion, categoria))
    ids_rol = {f["key"]: f["id"] for f in conn.execute("SELECT id,key FROM roles")}
    ids_perm = {f["key"]: f["id"]
                for f in conn.execute("SELECT id,key FROM permissions")}
    for rol, permisos in MATRIZ.items():
        conn.execute("DELETE FROM role_permissions WHERE role_id=?",
                     (ids_rol[rol],))
        conn.executemany(
            "INSERT INTO role_permissions(role_id, permission_id, scope) "
            "VALUES(?,?,?)",
            [(ids_rol[rol], ids_perm[c], a) for c, a in permisos.items()])
    conn.execute(
        "INSERT INTO schema_meta(key, value) VALUES('schema_version',?) "
        "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
        (SCHEMA_VERSION,))
    conn.commit()


def _meta(conn, clave):
    fila = conn.execute("SELECT value FROM schema_meta WHERE key=?",
                        (clave,)).fetchone()
    return fila["value"] if fila else None


def _poner_meta(conn, clave, valor):
    conn.execute(
        "INSERT INTO schema_meta(key, value) VALUES(?,?) "
        "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
        (clave, str(valor)))


# ---------------------------------------------------------------------------
# Auditoría: audit_events + logs/roles.log (vía registro_eventos si puede)
# ---------------------------------------------------------------------------

_lock_log = threading.Lock()
_RE_IP = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
_RE_SECRETO = re.compile(
    r"(?i)\b(password|passwd|contrase\w*|token|api[_-]?key|secret\w*|"
    r"authorization|bearer|cookie|session|hash|codigo|code)\b"
    r"\s*[:=]\s*\S+")
_RE_LARGO = re.compile(r"\b[A-Za-z0-9_\-+/=]{32,}\b")
_RE_RUTA = re.compile(r"(?:/home/[^ \s|]+|/root/[^ \s|]+)")


def redactar(texto):
    """Una línea segura: sin secretos, hashes, IP ni rutas personales."""
    t = str(texto or "").replace("\r", " ").replace("\n", " ")
    t = _RE_SECRETO.sub(r"\1=[REDACTADO]", t)
    t = _RE_IP.sub("[IP]", t)
    t = _RE_RUTA.sub("[ruta]", t)
    t = _RE_LARGO.sub("[REDACTADO]", t)
    t = t.replace("|", "/")
    return " ".join(t.split())[:300]


def registrar_auditoria_db(conn, categoria, evento, resultado="ok",
                           detalle="", user_id=None, username=None,
                           momento=None):
    """Inserta en audit_events (el llamador decide el commit)."""
    conn.execute(
        "INSERT INTO audit_events(ts, user_id, username, category, "
        "event, result, detail) VALUES(?,?,?,?,?,?,?)",
        (_ahora_iso(momento), user_id,
         (str(username)[:64] if username else None),
         categoria, evento, resultado, redactar(detalle) or None))


def _modulo_registro():
    """core.registro_eventos si existe en la instalación (o inyectado)."""
    modulo = sys.modules.get("core.registro.registro_eventos")
    if modulo is not None:
        return modulo
    try:
        return importlib.import_module("core.registro.registro_eventos")
    except Exception:
        return None


def escribir_log_evento(raiz, categoria, evento, resultado="ok",
                        detalle="", username=None, nivel="info"):
    """Escribe la línea en logs/<categoria>.log sin duplicar.

    Si ``core.registro_eventos`` existe Y su CATEGORIAS ya incluye la
    categoría (p. ej. tras añadir "roles"), se le delega: él es el
    único escritor. Si existe pero aún no conoce "roles" (su registrar
    la mandaría a sistema.log), se escribe logs/roles.log directamente
    con su redactar() si lo ofrece y el mismo formato de línea.
    Nunca lanza: el registro no rompe la app.
    """
    try:
        registro = _modulo_registro()
        if registro is not None:
            categorias = getattr(registro, "CATEGORIAS", ())
            registrar = getattr(registro, "registrar", None)
            if categoria in categorias and callable(registrar):
                try:
                    registrar(categoria, evento, resultado=resultado,
                              detalle=detalle, usuario=username,
                              nivel=nivel, raiz=str(raiz))
                except TypeError:
                    registrar(categoria, evento, resultado=resultado,
                              detalle=detalle, usuario=username)
                return True
            redactar_ext = getattr(registro, "redactar", None)
            if callable(redactar_ext):
                detalle = redactar_ext(detalle)
        base = Path(raiz).expanduser() if raiz else raiz_por_defecto()
        carpeta = base / "logs"
        carpeta.mkdir(parents=True, exist_ok=True)
        ruta = carpeta / ("%s.log" % categoria)
        campo = lambda v: redactar(v).replace(" ", "_") or "-"
        linea = ("%s | %s | %s | %s | usuario=%s | resultado=%s | "
                 "detalle=%s\n" % (
                     datetime.now().astimezone().isoformat(
                         timespec="seconds"),
                     nivel.upper(), categoria, campo(evento),
                     campo(username or "-"), campo(resultado),
                     redactar(detalle) or "-"))
        with _lock_log:
            if ruta.is_file() and ruta.stat().st_size >= 512 * 1024:
                anterior = ruta.with_suffix(".log.1")
                anterior.unlink(missing_ok=True)
                ruta.replace(anterior)
            fd = os.open(str(ruta), os.O_CREAT | os.O_APPEND | os.O_WRONLY,
                         0o600)
            try:
                os.write(fd, linea.encode("utf-8"))
            finally:
                os.close(fd)
            try:
                os.chmod(ruta, 0o600)
            except OSError:
                pass
        return True
    except Exception:
        return False


def auditar(conn, raiz, categoria, evento, resultado="ok", detalle="",
            user_id=None, username=None, momento=None, nivel="info"):
    """Audit completo para llamadores simples: BD (commit) + log."""
    registrar_auditoria_db(conn, categoria, evento, resultado, detalle,
                           user_id=user_id, username=username,
                           momento=momento)
    conn.commit()
    escribir_log_evento(raiz, categoria, evento, resultado, detalle,
                        username=username, nivel=nivel)


# ---------------------------------------------------------------------------
# Contraseñas: scrypt (stdlib) + verificación legacy sha256/pbkdf2
# ---------------------------------------------------------------------------

SCRYPT_N = 2 ** 14
SCRYPT_R = 8
SCRYPT_P = 1
_DKLEN = 32
_MAXMEM = 64 * 1024 * 1024


def _b64(datos):
    return base64.b64encode(datos).decode("ascii")


def hash_password(password, n=SCRYPT_N, r=SCRYPT_R, p=SCRYPT_P, salt=None):
    """'scrypt$n$r$p$salt_b64$hash_b64' — parámetros junto al hash."""
    salt = salt or secrets.token_bytes(16)
    derivado = hashlib.scrypt(str(password).encode("utf-8"), salt=salt,
                              n=n, r=r, p=p, dklen=_DKLEN, maxmem=_MAXMEM)
    return "scrypt$%d$%d$%d$%s$%s" % (n, r, p, _b64(salt), _b64(derivado))


def _verificar_scrypt(password, codificado):
    try:
        _, n, r, p, salt_b64, hash_b64 = codificado.split("$")
        esperado = base64.b64decode(hash_b64)
        derivado = hashlib.scrypt(
            str(password).encode("utf-8"),
            salt=base64.b64decode(salt_b64), n=int(n), r=int(r), p=int(p),
            dklen=len(esperado), maxmem=_MAXMEM)
        return hmac.compare_digest(derivado, esperado), int(n)
    except Exception:
        return False, 0


def _verificar_pbkdf2(password, codificado):
    # Formatos: pbkdf2_sha256$iter$salt$hex|b64  (Django/Werkzeug-like)
    try:
        partes = codificado.split("$")
        if len(partes) != 4:
            return False
        _, iteraciones, salt, esperado = partes
        derivado = hashlib.pbkdf2_hmac(
            "sha256", str(password).encode("utf-8"),
            salt.encode("utf-8"), int(iteraciones))
        for candidato in (derivado.hex(), _b64(derivado)):
            if hmac.compare_digest(candidato, esperado):
                return True
        return False
    except Exception:
        return False


def _candidatos_sha256(password, salt):
    pw = str(password)
    textos = [pw]
    if salt:
        textos += [salt + pw, pw + salt, salt + ":" + pw, pw + ":" + salt]
    return [hashlib.sha256(t.encode("utf-8")).hexdigest() for t in textos]


def verificar_password(password, password_hash, password_algo=None,
                       password_salt=None, n_minimo=SCRYPT_N):
    """-> (ok, necesita_rehash). Tiempo constante en la comparación.

    Reconoce: scrypt propio, pbkdf2_sha256$…, y legacy sha256 en sus
    formas habituales (hex pelado, con sal en columna aparte en
    cualquier orden, o codificado sha256$sal$hex / sha256:sal:hex /
    sal:hex). Lo no reconocible devuelve (False, False): no se inventa
    una verificación que no existe.
    """
    codificado = str(password_hash or "").strip()
    algo = (password_algo or "").strip().lower()
    if not codificado:
        return False, False
    if codificado.startswith("scrypt$") or algo == "scrypt":
        ok, n = _verificar_scrypt(password, codificado)
        return ok, bool(ok and n < n_minimo)
    if codificado.startswith("pbkdf2") or algo.startswith("pbkdf2"):
        ok = _verificar_pbkdf2(password, codificado)
        return ok, ok
    # Legacy sha256.
    esperado = codificado.lower()
    salt = str(password_salt).strip() if password_salt else ""
    for separador in ("$", ":"):
        if esperado.startswith("sha256" + separador):
            resto = codificado[len("sha256") + 1:]
            partes = resto.rsplit(separador, 1)
            if len(partes) == 2 and re.fullmatch(r"[0-9a-fA-F]{64}",
                                                 partes[1]):
                salt = salt or partes[0]
                esperado = partes[1].lower()
            break
    else:
        if ":" in codificado:
            posible_salt, _, posible_hex = codificado.rpartition(":")
            if re.fullmatch(r"[0-9a-fA-F]{64}", posible_hex):
                salt = salt or posible_salt
                esperado = posible_hex.lower()
    if not re.fullmatch(r"[0-9a-f]{64}", esperado):
        return False, False
    ok = any(hmac.compare_digest(candidato, esperado)
             for candidato in _candidatos_sha256(password, salt))
    return ok, ok  # todo legacy correcto se re-hashea a scrypt


def clasificar_hash_legacy(valor, salt=None):
    """'legacy_sha256' / 'scrypt' / 'pbkdf2' / 'legacy_unknown'."""
    texto = str(valor or "").strip()
    if texto.startswith("scrypt$"):
        return "scrypt"
    if texto.startswith("pbkdf2"):
        return "pbkdf2"
    if re.fullmatch(r"[0-9a-fA-F]{64}", texto):
        return "legacy_sha256"
    if re.match(r"(?i)sha256[$:].*[$:][0-9a-f]{64}$", texto):
        return "legacy_sha256"
    if re.match(r".+:[0-9a-fA-F]{64}$", texto):
        return "legacy_sha256"
    return "legacy_unknown"


_ALFABETO_CODIGO = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # sin 0/O/1/I/L


def generar_codigo_recuperacion():
    """Código largo legible en grupos; se muestra una sola vez."""
    crudo = "".join(secrets.choice(_ALFABETO_CODIGO) for _ in range(20))
    return "-".join(crudo[i:i + 4] for i in range(0, 20, 4))


def normalizar_codigo(codigo):
    return re.sub(r"[^A-Za-z0-9]", "", str(codigo or "")).upper()


def hash_codigo(codigo, n=SCRYPT_N):
    return hash_password(normalizar_codigo(codigo), n=n)


def verificar_codigo(codigo, code_hash):
    ok, _ = _verificar_scrypt(normalizar_codigo(codigo),
                              str(code_hash or ""))
    return ok


def generar_password_temporal(longitud=18):
    """Temporal fuerte para cuentas de prueba: clases mezcladas."""
    minusculas = "abcdefghjkmnpqrstuvwxyz"
    mayusculas = "ABCDEFGHJKMNPQRSTUVWXYZ"
    digitos = "23456789"
    simbolos = "!@#$%*-_=+"
    alfabeto = minusculas + mayusculas + digitos + simbolos
    while True:
        candidata = "".join(secrets.choice(alfabeto)
                            for _ in range(longitud))
        if (any(c in minusculas for c in candidata)
                and any(c in mayusculas for c in candidata)
                and any(c in digitos for c in candidata)
                and any(c in simbolos for c in candidata)):
            return candidata


# ---------------------------------------------------------------------------
# Consultas de usuarios (sin hashes en la salida pública)
# ---------------------------------------------------------------------------

def normalizar_username(username):
    return str(username or "").strip().lower()


def fila_usuario(conn, username):
    """Fila completa (interna: incluye hash; no exponer en UI)."""
    return conn.execute(
        "SELECT * FROM users WHERE username=? COLLATE NOCASE",
        (normalizar_username(username),)).fetchone()


def roles_de_usuario(conn, user_id):
    filas = conn.execute(
        "SELECT r.key FROM user_roles ur JOIN roles r ON r.id=ur.role_id "
        "WHERE ur.user_id=?", (user_id,)).fetchall()
    claves = {f["key"] for f in filas}
    return [r for r in ROLES if r in claves]


def permisos_de_usuario(conn, user_id):
    """Desde la BD (role_permissions), no desde la constante."""
    filas = conn.execute(
        "SELECT p.key, rp.scope FROM user_roles ur "
        "JOIN role_permissions rp ON rp.role_id=ur.role_id "
        "JOIN permissions p ON p.id=rp.permission_id WHERE ur.user_id=?",
        (user_id,)).fetchall()
    union = {}
    for fila in filas:
        actual = union.get(fila["key"])
        if actual is None or _PESO_ALCANCE[fila["scope"]] > \
                _PESO_ALCANCE[actual]:
            union[fila["key"]] = fila["scope"]
    return union


def usuario_publico(conn, fila, incluir_algo=False):
    """Dict apto para UI/tarjeta: jamás password_hash ni sal."""
    roles = roles_de_usuario(conn, fila["id"])
    datos = {
        "id": fila["id"],
        "username": fila["username"],
        "display_name": fila["display_name"] or fila["username"],
        "roles": roles,
        "roles_ui": [ROLES[r]["ui_name"] for r in roles],
        "rol_ui": " + ".join(ROLES[r]["ui_name"] for r in roles)
                  or "Sin rol",
        "is_active": bool(fila["is_active"]),
        "must_change_password": bool(fila["must_change_password"]),
        "failed_attempts": fila["failed_attempts"],
        "locked_until": fila["locked_until"],
        "created_at": fila["created_at"],
        "last_login_at": fila["last_login_at"],
    }
    if incluir_algo:
        datos["password_algo"] = fila["password_algo"]
    return datos


def contar_fixers_activos(conn):
    fila = conn.execute(
        "SELECT COUNT(DISTINCT u.id) AS n FROM users u "
        "JOIN user_roles ur ON ur.user_id=u.id "
        "JOIN roles r ON r.id=ur.role_id "
        "WHERE r.key='admin' AND u.is_active=1").fetchone()
    return fila["n"]


def _id_rol(conn, clave):
    return conn.execute("SELECT id FROM roles WHERE key=?",
                        (clave,)).fetchone()["id"]


def asignar_roles_db(conn, user_id, roles, granted_by=None, momento=None):
    """Sustituye los roles del usuario (dentro de la transacción)."""
    conn.execute("DELETE FROM user_roles WHERE user_id=?", (user_id,))
    for rol in normalizar_roles(roles):
        conn.execute(
            "INSERT INTO user_roles(user_id, role_id, granted_by, "
            "granted_at) VALUES(?,?,?,?)",
            (user_id, _id_rol(conn, rol), granted_by, _ahora_iso(momento)))


def insertar_nodo(conn, node, username=None, user_id=None,
                  source="legacy", momento=None):
    node = str(node or "").strip()
    if not node or len(node) > 255:
        return False
    clave = normalizar_username(username) if username else ""
    if user_id is None and clave:
        fila = fila_usuario(conn, clave)
        user_id = fila["id"] if fila else None
    cursor = conn.execute(
        "INSERT OR IGNORE INTO authorized_nodes(user_id, username_key, "
        "node, source, created_at) VALUES(?,?,?,?,?)",
        (user_id, clave, node, source, _ahora_iso(momento)))
    return cursor.rowcount > 0


# ---------------------------------------------------------------------------
# Migración legacy: data/users.json + db/bigshadow.db (+ authorized_nodes)
# ---------------------------------------------------------------------------
# Reglas: nadie pierde su login; el primer usuario importado (si aún no
# hay FIXER activo) nace FIXER y el resto RUNNER; el hash legacy se
# copia tal cual con su algoritmo y se re-hashea a scrypt en el primer
# login correcto; users.json se renombra a .migrado (nunca se borra ni
# se sobrescribe un respaldo previo); bigshadow.db no se toca (puede
# guardar más datos), solo se marca la migración en schema_meta.
# La importación es idempotente: un usuario ya presente no se
# sobrescribe (ni hash ni rol), solo se le enlazan sus nodos.

_ALIAS_CAMPOS = {
    "username": ("username", "user", "usuario", "nombre_usuario", "login",
                 "name", "nombre"),
    "display_name": ("display_name", "nombre_visible", "full_name"),
    "password_hash": ("password_hash", "hash", "clave_hash",
                      "password_digest", "digest", "sha256"),
    "password": ("password", "contrasena", "contraseña", "clave", "pass"),
    "salt": ("salt", "sal", "password_salt"),
    "is_active": ("is_active", "activo", "active", "enabled"),
    "nodes": ("authorized_nodes", "nodos_autorizados", "nodes", "nodos",
              "authorized_node", "hostname", "host", "node"),
}


def _campo(datos, alias):
    for clave in alias:
        if clave in datos and datos[clave] not in (None, ""):
            return datos[clave]
    return None


def _lista_nodos(valor):
    if valor is None:
        return []
    if isinstance(valor, (list, tuple)):
        return [str(v).strip() for v in valor if str(v).strip()]
    texto = str(valor).strip()
    if texto.startswith("["):
        try:
            return _lista_nodos(json.loads(texto))
        except ValueError:
            pass
    return [p.strip() for p in re.split(r"[,;\n]", texto) if p.strip()]


def _normalizar_registro(datos, username_forzado=None):
    if isinstance(datos, str):  # {"usuario": "<hash>"}
        datos = {"password_hash": datos}
    if not isinstance(datos, dict):
        return None
    username = username_forzado or _campo(datos, _ALIAS_CAMPOS["username"])
    if not username or not str(username).strip():
        return None
    activo = _campo(datos, _ALIAS_CAMPOS["is_active"])
    return {
        "username": normalizar_username(username),
        "display_name": _campo(datos, _ALIAS_CAMPOS["display_name"])
                        or str(username).strip(),
        "password_hash": _campo(datos, _ALIAS_CAMPOS["password_hash"]),
        "password": _campo(datos, _ALIAS_CAMPOS["password"]),
        "salt": _campo(datos, _ALIAS_CAMPOS["salt"]),
        "is_active": True if activo is None else bool(activo) and
                     str(activo).lower() not in ("0", "false", "no"),
        "nodes": _lista_nodos(_campo(datos, _ALIAS_CAMPOS["nodes"])),
    }


def _extraer_de_json(datos):
    """-> (registros, nodos_globales) de las formas conocidas."""
    nodos = []
    if isinstance(datos, dict):
        for clave in ("authorized_nodes", "nodos_autorizados"):
            nodos += _lista_nodos(datos.get(clave))
        for clave in ("users", "usuarios", "accounts", "cuentas"):
            if clave in datos:
                registros, extra = _extraer_de_json(datos[clave])
                return registros, nodos + extra
        if _campo(datos, _ALIAS_CAMPOS["username"]) and (
                _campo(datos, _ALIAS_CAMPOS["password_hash"])
                or _campo(datos, _ALIAS_CAMPOS["password"])):
            registro = _normalizar_registro(datos)
            return ([registro] if registro else []), nodos
        registros = []
        for username, valor in datos.items():
            if username in ("authorized_nodes", "nodos_autorizados"):
                continue
            registro = _normalizar_registro(valor, username_forzado=username)
            if registro:
                registros.append(registro)
        return registros, nodos
    if isinstance(datos, list):
        registros = []
        for item in datos:
            registro = _normalizar_registro(item)
            if registro:
                registros.append(registro)
        return registros, nodos
    return [], nodos


def _leer_users_json(ruta):
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    return _extraer_de_json(datos)


def _leer_bigshadow_db(ruta):
    """Introspección de solo lectura: tablas de usuarios y de nodos.

    No se asume el esquema legacy: se buscan tablas con columnas de
    usuario+hash y tablas de nodos autorizados por nombre/columnas.
    Devuelve (registros, nodos[(node, username|None)]).
    """
    registros, nodos = [], []
    uri = "file:%s?mode=ro" % ruta.as_posix()
    legacy = sqlite3.connect(uri, uri=True, timeout=5.0)
    legacy.row_factory = sqlite3.Row
    try:
        tablas = [f["name"] for f in legacy.execute(
            "SELECT name FROM sqlite_master WHERE type='table' "
            "AND name NOT LIKE 'sqlite_%'")]
        id_a_username = {}
        for tabla in tablas:
            columnas = [f["name"] for f in legacy.execute(
                "PRAGMA table_info(%s)" % _ident(tabla))]
            minusculas = {c.lower(): c for c in columnas}
            tiene_usuario = any(a in minusculas
                                for a in _ALIAS_CAMPOS["username"])
            tiene_hash = any(a in minusculas for a in
                             _ALIAS_CAMPOS["password_hash"]
                             + _ALIAS_CAMPOS["password"])
            es_nodos = ("authorized_nodes" in tabla.lower()
                        or "nodos" in tabla.lower()
                        or (any(a in minusculas for a in
                                ("node", "hostname", "host"))
                            and not tiene_hash))
            filas = legacy.execute("SELECT * FROM %s" % _ident(tabla)) \
                .fetchall()
            if tiene_usuario and tiene_hash and not es_nodos:
                for fila in filas:
                    datos = {c.lower(): fila[c] for c in columnas}
                    registro = _normalizar_registro(datos)
                    if registro:
                        registros.append(registro)
                        if "id" in datos:
                            id_a_username[datos["id"]] = \
                                registro["username"]
            elif es_nodos:
                for fila in filas:
                    datos = {c.lower(): fila[c] for c in columnas}
                    node = _campo(datos, ("node", "hostname", "host",
                                          "nombre", "name",
                                          "authorized_node"))
                    if not node:
                        continue
                    username = _campo(datos, _ALIAS_CAMPOS["username"])
                    if not username and datos.get("user_id") in \
                            id_a_username:
                        username = id_a_username[datos["user_id"]]
                    nodos.append((str(node).strip(),
                                  normalizar_username(username)
                                  if username else None))
    finally:
        legacy.close()
    return registros, nodos


def _ident(nombre):
    return '"%s"' % str(nombre).replace('"', '""')


def _leer_nodos_txt(raiz):
    nodos = []
    for ruta in (raiz / "db" / "authorized_nodes.txt",
                 raiz / "authorized_nodes.txt",
                 raiz / "data" / "authorized_nodes.txt"):
        if ruta.is_file():
            for linea in ruta.read_text(encoding="utf-8",
                                        errors="ignore").splitlines():
                linea = linea.strip()
                if linea and not linea.startswith("#"):
                    nodos.append(linea.split()[0])
            break
    return nodos


def migrar_legacy(conn, raiz, momento=None, scrypt_n=SCRYPT_N):
    """Importa usuarios/nodos legacy si existen. Informe sin secretos.

    Debe llamarse con el esquema ya sembrado. Todo en una transacción;
    el renombrado de users.json ocurre solo tras el commit, y si el
    renombrado falla el informe lo dice (la BD ya es la fuente).
    """
    base = Path(raiz).expanduser() if raiz else raiz_por_defecto()
    informe = {
        "users_json": {"encontrado": False, "importados": 0,
                       "existentes": 0, "renombrado_a": None},
        "bigshadow_db": {"encontrado": False, "importados": 0,
                         "existentes": 0},
        "nodos_autorizados_importados": 0,
        "primer_fixer": None,
        "hashes_no_reconocidos": 0,
        "omitidos_sin_credencial": 0,
        "errores": [],
    }
    registros = []          # (registro, fuente)
    nodos = []              # (node, username|None, fuente)
    ruta_json = base / "data" / "users.json"
    json_leido = False
    if ruta_json.is_file():
        informe["users_json"]["encontrado"] = True
        try:
            regs, globales = _leer_users_json(ruta_json)
            registros += [(r, "users_json") for r in regs]
            nodos += [(n, None, "users_json") for n in globales]
            json_leido = True
        except Exception as exc:  # JSON corrupto: no renombrar nada
            informe["errores"].append(
                "users.json no se pudo leer (%s); se conserva intacto"
                % type(exc).__name__)
    ruta_big = base / "db" / "bigshadow.db"
    if ruta_big.is_file():
        informe["bigshadow_db"]["encontrado"] = True
        try:
            regs, nodos_big = _leer_bigshadow_db(ruta_big)
            registros += [(r, "bigshadow_db") for r in regs]
            nodos += [(n, u, "bigshadow_db") for n, u in nodos_big]
        except Exception as exc:
            informe["errores"].append(
                "bigshadow.db no se pudo leer (%s); se conserva intacto"
                % type(exc).__name__)
    nodos += [(n, None, "authorized_nodes.txt")
              for n in _leer_nodos_txt(base)]
    for registro, _fuente in registros:
        nodos += [(n, registro["username"], "legacy")
                  for n in registro["nodes"]]

    if not registros and not nodos:
        return informe

    hay_fixer = contar_fixers_activos(conn) > 0
    ahora = _ahora_iso(momento)
    try:
        conn.execute("BEGIN")
        for registro, fuente in registros:
            existente = fila_usuario(conn, registro["username"])
            if existente is not None:
                informe[fuente]["existentes"] += 1
                continue
            if registro["password_hash"]:
                hash_guardado = str(registro["password_hash"]).strip()
                algo = clasificar_hash_legacy(hash_guardado,
                                              registro["salt"])
                if algo == "legacy_unknown":
                    informe["hashes_no_reconocidos"] += 1
                must_change = 1 if algo == "legacy_unknown" else 0
            elif registro["password"]:
                # Texto plano legacy: se hashea ya, nunca se guarda así.
                hash_guardado = hash_password(registro["password"],
                                              n=scrypt_n)
                algo, must_change = "scrypt", 1
            else:
                informe["omitidos_sin_credencial"] += 1
                continue
            es_primero = not hay_fixer
            cursor = conn.execute(
                "INSERT INTO users(username, display_name, password_hash,"
                " password_algo, password_salt, is_active,"
                " must_change_password, created_at, updated_at) "
                "VALUES(?,?,?,?,?,?,?,?,?)",
                (registro["username"], registro["display_name"],
                 hash_guardado, algo,
                 str(registro["salt"]) if registro["salt"] else None,
                 1 if (registro["is_active"] or es_primero) else 0,
                 must_change, ahora, ahora))
            rol = "admin" if es_primero else "operator"
            asignar_roles_db(conn, cursor.lastrowid, [rol],
                             momento=momento)
            if es_primero:
                hay_fixer = True
                informe["primer_fixer"] = registro["username"]
            informe[fuente]["importados"] += 1
        for node, username, fuente in nodos:
            if insertar_nodo(conn, node, username=username,
                             source=fuente, momento=momento):
                informe["nodos_autorizados_importados"] += 1
        total_importados = (informe["users_json"]["importados"]
                            + informe["bigshadow_db"]["importados"])
        if total_importados or informe["nodos_autorizados_importados"]:
            registrar_auditoria_db(
                conn, "roles", "migracion_legacy", "ok",
                "importados=%d nodos=%d primer_fixer=%s" % (
                    total_importados,
                    informe["nodos_autorizados_importados"],
                    informe["primer_fixer"] or "-"),
                username=informe["primer_fixer"], momento=momento)
            _poner_meta(conn, "migracion_legacy", ahora)
        conn.commit()
    except Exception:
        conn.rollback()
        raise

    if total_importados or informe["nodos_autorizados_importados"]:
        escribir_log_evento(
            base, "roles", "migracion_legacy", "ok",
            "importados=%d nodos=%d primer_fixer=%s" % (
                total_importados,
                informe["nodos_autorizados_importados"],
                informe["primer_fixer"] or "-"),
            username=informe["primer_fixer"])

    # Cierre: users.json -> users.json.migrado (respaldo, no borrado).
    if json_leido and (informe["users_json"]["importados"]
                       or informe["users_json"]["existentes"]):
        destino = ruta_json.with_name("users.json.migrado")
        contador = 1
        while destino.exists():
            destino = ruta_json.with_name(
                "users.json.migrado.%d" % contador)
            contador += 1
        try:
            ruta_json.replace(destino)
            informe["users_json"]["renombrado_a"] = destino.name
        except OSError as exc:
            informe["errores"].append(
                "users.json importado pero no se pudo renombrar (%s)"
                % type(exc).__name__)
    return informe
