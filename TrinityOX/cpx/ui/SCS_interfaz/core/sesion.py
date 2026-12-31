# ROLES-BD-V1
# core/sesion.py — Sesión actual de SCS (único punto de verdad).
#
# Beta: el login (core/auth_manager.py) autentica contra db/scs.db y
# registra aquí usuario + roles + permisos. Las pantallas preguntan
# ``tiene_permiso('prompts.edit')``; ``es_admin()`` se conserva para el
# código alfa que aún lo usa y equivale a tener rol FIXER. Sin sesión
# o sin roles: ningún permiso (fallback seguro, nunca admin por
# defecto — eso era el alfa monousuario y ya no aplica).
#
# Usuario y rol se muestran solo en KERNEL > NÚCLEO, nunca en el dock
# ni en el ticker.
#
# Destino en el repo: ``core/sesion.py``.
import threading

try:  # repo: core/roles_db.py junto a este archivo
    from .kernel import roles_db as _db
except Exception:
    try:  # roles_src/: módulos planos core_*.py
        import core_roles_db as _db
    except Exception:
        try:
            from core.kernel import roles_db as _db
        except Exception:  # sin catálogo: sesión cerrada, sin permisos
            _db = None

_lock = threading.Lock()
_estado = {
    "usuario": None, "user_id": None, "display_name": None,
    "roles": (), "permisos": {}, "must_change_password": False,
}


def _roles_desde(rol, roles):
    """Acepta rol suelto (alfa/UI/interno) y/o lista de roles."""
    candidatos = []
    if roles:
        candidatos += [roles] if isinstance(roles, str) else list(roles)
    if rol:
        candidatos += [rol] if isinstance(rol, str) else list(rol)
    if _db is None or not candidatos:
        return ()
    try:
        return tuple(_db.normalizar_roles(candidatos))
    except Exception:
        return ()


def iniciar(usuario, rol=None, roles=None, permisos=None, user_id=None,
            display_name=None, must_change_password=False):
    """Registra la sesión tras un login correcto.

    ``roles``: claves internas o UI (['operator', 'lab_admin']).
    ``permisos``: dict {clave: alcance} de la BD; si no se pasa, se
    calcula de la matriz del catálogo. El registro del login lo hace
    auth_manager (auditoría), aquí no se escribe log para no duplicar.
    """
    roles_norm = _roles_desde(rol, roles)
    if permisos is None:
        permisos_norm = _db.permisos_de_roles(roles_norm) if _db else {}
    elif isinstance(permisos, dict):
        permisos_norm = dict(permisos)
    else:  # iterable de claves -> alcance total
        permisos_norm = {str(c): "total" for c in permisos}
    with _lock:
        _estado.update({
            "usuario": (str(usuario).strip() or None) if usuario else None,
            "user_id": user_id,
            "display_name": display_name,
            "roles": roles_norm,
            "permisos": permisos_norm,
            "must_change_password": bool(must_change_password),
        })
    return estado()


def cerrar():
    """Limpia la sesión; devuelve el usuario que había (para auditoría)."""
    with _lock:
        anterior = _estado["usuario"]
        _estado.update({"usuario": None, "user_id": None,
                        "display_name": None, "roles": (),
                        "permisos": {}, "must_change_password": False})
    return anterior


def usuario():
    return _estado["usuario"]


def user_id():
    return _estado["user_id"]


def display_name():
    return _estado["display_name"] or _estado["usuario"]


def hay_sesion():
    return _estado["usuario"] is not None


def roles():
    """Claves internas: ['operator', 'lab_admin']."""
    return list(_estado["roles"])


def roles_ui():
    """Nombres en pantalla: ['RUNNER', 'GHOST']."""
    if _db is None:
        return []
    return [_db.ROLES[r]["ui_name"] for r in _estado["roles"]]


def rol():
    """Texto para KERNEL > NÚCLEO: 'FIXER — máximos permisos'."""
    if not _estado["roles"]:
        return "Sin rol"
    nombres = " + ".join(roles_ui())
    if es_admin():
        return "%s — máximos permisos" % nombres
    return nombres


def descripcion_rol():
    if _db is None or not _estado["roles"]:
        return ""
    return " ".join(_db.descripcion_rol(r) for r in _estado["roles"])


def tiene_rol(rol_buscado):
    if _db is None:
        return False
    interno = _db.normalizar_rol(rol_buscado)
    return interno is not None and interno in _estado["roles"]


def es_admin():
    """Compatibilidad alfa: ¿máximos permisos? = rol FIXER (admin)."""
    return "admin" in _estado["roles"]


es_fixer = es_admin


def alcance_permiso(clave):
    """'total'/'propio'/'lectura'/'solo_ayuda' o None si no lo tiene."""
    return _estado["permisos"].get(clave)


def tiene_permiso(clave, alcance_minimo=None):
    """Único punto ¿puede hacer X? de toda la interfaz.

    Sin alcance: cualquier concesión (incluida lectura/propio).
    Con alcance_minimo='total': solo concesión plena (p. ej. editar
    prompts, ejecutar laboratorio, root). 'propio' acepta propio o
    total; 'lectura' acepta lectura, propio o total.
    """
    alcance = alcance_permiso(clave)
    if alcance is None:
        return False
    if alcance_minimo is None:
        return True
    pesos = {"solo_ayuda": 1, "lectura": 2, "propio": 3, "total": 4}
    return pesos.get(alcance, 0) >= pesos.get(alcance_minimo, 99)


def puede_comando_chat(comando):
    """VIGÍA: chat sí, comandos solo /ayuda; el resto, según matriz."""
    if not tiene_permiso("chat.use"):
        return False
    alcance = alcance_permiso("chat.commands")
    if alcance == "total":
        return True
    if alcance == "solo_ayuda":
        limpio = str(comando or "").strip().lower().lstrip("/")
        return limpio in ("ayuda", "help", "engaño", "engano", "plan")  # IA-COLECTIVA-V2
    return False


def permisos():
    return dict(_estado["permisos"])


def must_change_password():
    return bool(_estado["must_change_password"])


def texto_requiere(clave):
    """'Requiere FIXER' para botones deshabilitados (no se esconden)."""
    return _db.texto_requiere(clave) if _db else "Sin acceso"


def requerir_permiso(clave, alcance_minimo="total"):
    if not tiene_permiso(clave, alcance_minimo):
        raise PermissionError(texto_requiere(clave))
    return True


def estado():
    """Dict apto para UI (NÚCLEO): sin secretos."""
    return {
        "usuario": _estado["usuario"],
        "user_id": _estado["user_id"],
        "display_name": display_name(),
        "roles": roles(),
        "roles_ui": roles_ui(),
        "rol": rol(),
        "es_admin": es_admin(),
        "permisos": permisos(),
        "must_change_password": must_change_password(),
    }
