# core/sesion.py — Sesión actual de SCS (único punto de verdad alfa).
# Alfa monousuario de confianza: quien logra entrar por el login es el
# operador de su propia instalación, así que es_admin() = hay sesión
# válida registrada al loguearse. No hay que declarar nada en .env.
# Restricción opcional: si SCS_USUARIO_ADMIN=<usuario> existe en el
# entorno o en el .env local, SOLO ese usuario es admin (los demás
# logins quedan no-admin). Solo el nombre; ningún secreto aquí.
# Sin sesión registrada: fallback seguro no-admin.
# La beta traerá roles en base de datos; entonces solo cambia de dónde
# sale el rol en este archivo, ninguna pantalla se reescribe.
import os
from pathlib import Path

_estado = {"usuario": None, "rol": None}
_ROLES_ADMIN = {"admin", "administrador", "maximos", "máximos permisos"}


def _raiz():
    for base in [Path(__file__).resolve().parents[1], Path.cwd()]:
        if (base / "main.py").is_file():
            return base
    return Path.cwd()


def iniciar(usuario, rol=None):
    _estado["usuario"] = (usuario or "").strip() or None
    _estado["rol"] = (rol or "").strip().lower() or None
    try:
        from core import registro_eventos as _reg
        _reg.acceso("login", usuario=_estado["usuario"], resultado="ok")
        _reg.sistema("sesion_iniciada", detalle="login correcto")
    except Exception:
        pass


def cerrar():
    anterior = _estado["usuario"]
    _estado["usuario"] = None
    _estado["rol"] = None
    try:
        from core import registro_eventos as _reg
        _reg.acceso("logout", usuario=anterior, resultado="ok")
    except Exception:
        pass


def usuario():
    return _estado["usuario"]


def _admin_declarado():
    """Restricción opcional: único usuario admin si se declara en .env."""
    valor = os.environ.get("SCS_USUARIO_ADMIN", "").strip()
    if valor:
        return valor
    try:
        for linea in (_raiz() / ".env").read_text(
                encoding="utf-8", errors="ignore").splitlines():
            linea = linea.strip()
            if linea.startswith("export "):
                linea = linea[7:].strip()
            if "=" in linea:
                clave, val = linea.split("=", 1)
                if clave.strip() == "SCS_USUARIO_ADMIN":
                    return val.strip().strip("'\"")
    except OSError:
        pass
    return ""


def es_admin():
    """ÚNICO punto ¿máximos permisos? de toda la interfaz.

    Alfa: sesión válida del login = admin de su instalación, salvo
    restricción SCS_USUARIO_ADMIN a un nombre concreto. Un rol
    explícito no-admin (futuro) se respeta. Sin sesión: no-admin.
    """
    if not _estado["usuario"]:
        return False
    declarado = _admin_declarado()
    if declarado:
        return declarado == _estado["usuario"]
    if _estado["rol"]:
        return _estado["rol"] in _ROLES_ADMIN
    return True


def rol():
    if es_admin():
        return "Administrador · máximos permisos"
    return _estado["rol"].capitalize() if _estado["rol"] else "Operador"
