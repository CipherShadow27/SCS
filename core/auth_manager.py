# ROLES-BD-V1
# core/auth_manager.py — Login, usuarios, roles y recuperación de SCS.
#
# API para login/UI (ver README_API.md en roles_src/):
#   inicializar(raiz)                -> esquema + migración legacy
#   necesita_crear_fixer(raiz)       -> primer arranque sin usuarios
#   crear_primer_fixer(u, pw, raiz)  -> cuenta FIXER + código recuperación
#   autenticar(u, pw, raiz)          -> resultado dict; deja sesión puesta
#   cerrar_sesion(raiz)
#   listar_usuarios / crear_usuario / eliminar_usuario / activar /
#   desactivar / asignar_rol / quitar_rol / establecer_roles
#   crear_usuarios_prueba(actor=None, raiz=None)  (primex/xentix/cypherx)
#   cambiar_password / restablecer_password
#   generar_codigo_recuperacion / usar_codigo_recuperacion
#   listar_auditoria / nodos autorizados
#
# Reglas que este módulo hace cumplir siempre, venga la llamada de
# donde venga: permiso del actor comprobado contra la BD (no se fía
# del dict que pase la UI), último FIXER activo protegido, lockout con
# freno creciente, mensajes de login que no revelan si el usuario
# existe, y auditoría de cada cambio en audit_events + logs/roles.log.
# Ninguna salida incluye hashes; las contraseñas temporales y el
# código de recuperación se devuelven una sola vez al llamador local.
#
# Destino en el repo: ``core/auth_manager.py``.
import re
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path
import importlib
try:  # repo: core/roles_db.py + core/sesion.py
    from .kernel import roles_db as db
    from . import sesion
except (ImportError, AttributeError):
    try:  # roles_src/: módulos planos core_*.py
        db = importlib.import_module("core_roles_db")
        sesion = importlib.import_module("core_sesion")
    except ImportError:
        db = importlib.import_module("core.roles_db")
        sesion = importlib.import_module("core.sesion")

# Re-exportados para que la UI capture un solo módulo.
ErrorRoles = db.ErrorRoles
ValidacionError = db.ValidacionError
PermisoDenegado = db.PermisoDenegado
UsuarioNoExiste = db.UsuarioNoExiste
UsuarioYaExiste = db.UsuarioYaExiste
UltimoFixerProtegido = db.UltimoFixerProtegido

MENSAJE_LOGIN_FALLO = "Usuario o contraseña incorrectos."
_RE_USERNAME_NUEVO = re.compile(r"^[a-z0-9][a-z0-9._-]{2,31}$")

# Cuentas de prueba por rol (tarjeta «Manada / Usuarios» de NÚCLEO).
USUARIOS_PRUEBA = (
    ("primex", "operator"),
    ("xentix", "viewer"),
    ("cypherx", "lab_admin"),
)


def _validar_username_nuevo(username):
    limpio = db.normalizar_username(username)
    if not _RE_USERNAME_NUEVO.match(limpio):
        raise ValidacionError(
            "Usuario inválido: minúsculas, dígitos, . _ - (3-32).")
    return limpio


def _validar_password(password, username=""):
    texto = str(password or "")
    if len(texto) < 8:
        raise ValidacionError("La contraseña necesita al menos 8 caracteres.")
    if len(texto) > 256:
        raise ValidacionError("La contraseña es demasiado larga.")
    if username and texto.lower() == username.lower():
        raise ValidacionError("La contraseña no puede ser el usuario.")
    return texto


class AuthManager:
    """Una instancia por instalación (raiz). Seguro entre hilos."""

    def __init__(self, raiz=None, reloj=None, max_intentos=5,
                 bloqueo_base_min=5, bloqueo_max_min=60,
                 scrypt_n=db.SCRYPT_N):
        self.raiz = Path(raiz).expanduser() if raiz \
            else db.raiz_por_defecto()
        self._reloj = reloj or (lambda: datetime.now(timezone.utc))
        self.max_intentos = max(1, int(max_intentos))
        self.bloqueo_base_min = max(1, int(bloqueo_base_min))
        self.bloqueo_max_min = max(self.bloqueo_base_min,
                                   int(bloqueo_max_min))
        self.scrypt_n = int(scrypt_n)
        self._lock = threading.RLock()
        self._inicializado = False
        self._informe_migracion = None
        self._hash_dummy = None

    # -- infraestructura ------------------------------------------------
    def _ahora(self):
        momento = self._reloj()
        if momento.tzinfo is None:
            momento = momento.replace(tzinfo=timezone.utc)
        return momento.astimezone(timezone.utc)

    def _conectar(self):
        return db.conectar(self.raiz)

    def inicializar(self, forzar_migracion=False):
        """Esquema + siembra + gitignore + migración legacy (idempotente)."""
        with self._lock:
            if self._inicializado and not forzar_migracion:
                return self._estado_inicial()
            db.asegurar_gitignore(self.raiz)
            conn = self._conectar()
            try:
                db.inicializar_esquema(conn)
                self._informe_migracion = db.migrar_legacy(
                    conn, self.raiz, momento=self._ahora(),
                    scrypt_n=self.scrypt_n)
            finally:
                conn.close()
            self._inicializado = True
            return self._estado_inicial()

    def _estado_inicial(self):
        conn = self._conectar()
        try:
            total = conn.execute("SELECT COUNT(*) AS n FROM users") \
                .fetchone()["n"]
            fixers = db.contar_fixers_activos(conn)
        finally:
            conn.close()
        return {
            "db": "db/scs.db",
            "total_usuarios": total,
            "fixers_activos": fixers,
            "necesita_crear_fixer": total == 0,
            "migracion": self._informe_migracion,
        }

    def necesita_crear_fixer(self):
        return self.inicializar()["necesita_crear_fixer"]

    def _asegurar(self):
        if not self._inicializado:
            self.inicializar()

    def _auditar(self, conn, categoria, evento, resultado="ok",
                 detalle="", user_id=None, username=None, nivel="info",
                 log_tras_commit=True):
        """Inserta en audit_events; el log se escribe tras el commit.

        Devuelve una función que escribe la línea de log: el llamador
        la invoca después de conn.commit() para no dejar en el .log un
        evento que la BD revirtió.
        """
        db.registrar_auditoria_db(conn, categoria, evento, resultado,
                                  detalle, user_id=user_id,
                                  username=username, momento=self._ahora())

        def escribir():
            if log_tras_commit:
                db.escribir_log_evento(self.raiz, categoria, evento,
                                       resultado, detalle,
                                       username=username, nivel=nivel)
        return escribir

    def _auditar_suelto(self, categoria, evento, resultado, detalle="",
                        user_id=None, username=None, nivel="warn"):
        """Auditoría de denegaciones/fallos: commit propio, siempre queda."""
        conn = self._conectar()
        try:
            escribir = self._auditar(conn, categoria, evento, resultado,
                                     detalle, user_id=user_id,
                                     username=username, nivel=nivel)
            conn.commit()
        finally:
            conn.close()
        escribir()

    # -- actor ------------------------------------------------------------
    def _resolver_actor(self, conn, actor, permitir_local=False):
        """Actor verificado contra BD. None = sesión actual.

        ``permitir_local`` (solo crear_usuarios_prueba): sin sesión se
        acepta al llamador local del proceso — quien puede ejecutar
        código con acceso a db/scs.db (600) ya es el dueño de la
        máquina; la tarjeta de UI pasa actor/sesión y ahí sí manda el
        permiso. Nunca exponer esa vía a red/Telegram.
        """
        username = None
        if actor is None:
            username = sesion.usuario()
            if not username and permitir_local:
                return {"username": "local", "id": None, "local": True,
                        "roles": [], "permisos": {"users.manage": "total",
                                                  "roles.manage": "total"}}
        elif isinstance(actor, str):
            username = actor
        elif isinstance(actor, dict):
            username = actor.get("username") or actor.get("usuario")
        else:  # objeto tipo sesión con .usuario()
            metodo = getattr(actor, "usuario", None)
            username = metodo() if callable(metodo) else None
        if not username:
            raise PermisoDenegado("Se requiere sesión de FIXER.")
        fila = db.fila_usuario(conn, username)
        if fila is None or not fila["is_active"]:
            raise PermisoDenegado("Se requiere sesión de FIXER.")
        return {"username": fila["username"], "id": fila["id"],
                "local": False,
                "roles": db.roles_de_usuario(conn, fila["id"]),
                "permisos": db.permisos_de_usuario(conn, fila["id"])}

    def _exigir(self, conn, actor, permiso, permitir_local=False,
                evento="accion_denegada"):
        datos = self._resolver_actor(conn, actor,
                                     permitir_local=permitir_local)
        if datos["permisos"].get(permiso) != "total":
            self._auditar_suelto(
                "roles", evento, "denied",
                "permiso=%s requiere=%s" % (
                    permiso, db.texto_requiere(permiso)),
                user_id=datos["id"], username=datos["username"])
            raise PermisoDenegado(db.texto_requiere(permiso) + ".")
        return datos


    # -- primer FIXER -----------------------------------------------------
    def crear_primer_fixer(self, username, password, display_name=None):
        """Solo con la BD vacía (tras migrar legacy, si lo había).

        Devuelve {usuario, codigo_recuperacion}: el código se muestra
        UNA vez; en BD queda solo su hash scrypt.
        """
        with self._lock:
            self._asegurar()
            username = _validar_username_nuevo(username)
            password = _validar_password(password, username)
            conn = self._conectar()
            try:
                total = conn.execute("SELECT COUNT(*) AS n FROM users") \
                    .fetchone()["n"]
                if total:
                    raise PermisoDenegado(
                        "Ya existen usuarios; el primer FIXER ya nació.")
                if (self.raiz / "data" / "users.json").is_file():
                    raise PermisoDenegado(
                        "Hay un users.json sin migrar; resuélvelo antes "
                        "de crear cuentas nuevas.")
                codigo = db.generar_codigo_recuperacion()
                ahora = db._ahora_iso(self._ahora())
                cursor = conn.execute(
                    "INSERT INTO users(username, display_name, "
                    "password_hash, password_algo, is_active, "
                    "must_change_password, created_at, updated_at) "
                    "VALUES(?,?,?,'scrypt',1,0,?,?)",
                    (username, display_name or username,
                     db.hash_password(password, n=self.scrypt_n),
                     ahora, ahora))
                user_id = cursor.lastrowid
                db.asignar_roles_db(conn, user_id, ["admin"],
                                    momento=self._ahora())
                conn.execute(
                    "INSERT INTO recovery_codes(user_id, code_hash, "
                    "created_at) VALUES(?,?,?)",
                    (user_id, db.hash_codigo(codigo, n=self.scrypt_n),
                     ahora))
                escribir = self._auditar(
                    conn, "roles", "primer_fixer_creado", "ok",
                    "rol=FIXER codigo_recuperacion=generado",
                    user_id=user_id, username=username)
                conn.commit()
                fila = db.fila_usuario(conn, username)
                usuario = db.usuario_publico(conn, fila)
            finally:
                conn.close()
            escribir()
            return {"usuario": usuario, "codigo_recuperacion": codigo}

    # -- login --------------------------------------------------------------
    def _fallo_login(self, conn, fila, username, codigo, contar=True):
        """Registra el fallo, aplica lockout y devuelve resultado genérico."""
        bloqueado_hasta = None
        intentos = None
        if fila is not None and contar:
            intentos = fila["failed_attempts"] + 1
            if intentos >= self.max_intentos:
                minutos = min(
                    self.bloqueo_max_min,
                    self.bloqueo_base_min
                    * (2 ** (intentos - self.max_intentos)))
                bloqueado_hasta = self._ahora() + timedelta(
                    minutes=minutos)
            conn.execute(
                "UPDATE users SET failed_attempts=?, locked_until=?, "
                "updated_at=? WHERE id=?",
                (intentos,
                 db._ahora_iso(bloqueado_hasta) if bloqueado_hasta
                 else fila["locked_until"],
                 db._ahora_iso(self._ahora()), fila["id"]))
        escribir = self._auditar(
            conn, "accesos", "login_fallido", "denied",
            "codigo=%s intentos=%s" % (codigo, intentos or "-"),
            user_id=fila["id"] if fila else None,
            username=username, nivel="warn")
        conn.commit()
        escribir()
        return {"ok": False, "codigo": codigo,
                "mensaje": MENSAJE_LOGIN_FALLO, "usuario": None,
                "must_change_password": False, "rehash_realizado": False,
                "bloqueado_hasta": db._ahora_iso(bloqueado_hasta)
                if bloqueado_hasta else None}

    def autenticar(self, username, password, iniciar_sesion=True):
        """Login contra BD con migración/rehash/lockout transparentes.

        El mensaje de fallo es siempre el mismo (no revela si el
        usuario existe, está inactivo o bloqueado); ``codigo`` es para
        lógica local/UI, no para mostrar tal cual.
        """
        with self._lock:
            self._asegurar()
            username = db.normalizar_username(username)
            conn = self._conectar()
            try:
                fila = db.fila_usuario(conn, username) if username else None
                if fila is None:
                    # Coste parecido al de un usuario real (enumeración).
                    if self._hash_dummy is None:
                        self._hash_dummy = db.hash_password(
                            "cuenta-inexistente", n=self.scrypt_n)
                    db.verificar_password(password or "", self._hash_dummy,
                                          "scrypt", n_minimo=self.scrypt_n)
                    return self._fallo_login(conn, None, username,
                                             "credenciales_invalidas")
                if not fila["is_active"]:
                    return self._fallo_login(conn, fila, username,
                                             "inactivo", contar=False)
                if fila["locked_until"]:
                    hasta = datetime.fromisoformat(fila["locked_until"])
                    if hasta.tzinfo is None:
                        hasta = hasta.replace(tzinfo=timezone.utc)
                    if hasta > self._ahora():
                        # Ni la contraseña correcta entra bloqueado; no
                        # se incrementa (el bloqueo no se auto-renueva).
                        escribir = self._auditar(
                            conn, "accesos", "login_bloqueado", "denied",
                            "bloqueo_temporal_activo", user_id=fila["id"],
                            username=username, nivel="warn")
                        conn.commit()
                        escribir()
                        return {"ok": False, "codigo": "bloqueado",
                                "mensaje": MENSAJE_LOGIN_FALLO,
                                "usuario": None,
                                "must_change_password": False,
                                "rehash_realizado": False,
                                "bloqueado_hasta": fila["locked_until"]}
                ok, necesita_rehash = db.verificar_password(
                    password or "", fila["password_hash"],
                    fila["password_algo"], fila["password_salt"],
                    n_minimo=self.scrypt_n)
                if not ok:
                    return self._fallo_login(conn, fila, username,
                                             "credenciales_invalidas")
                ahora = db._ahora_iso(self._ahora())
                if necesita_rehash:
                    conn.execute(
                        "UPDATE users SET password_hash=?, "
                        "password_algo='scrypt', password_salt=NULL, "
                        "failed_attempts=0, locked_until=NULL, "
                        "last_login_at=?, updated_at=? WHERE id=?",
                        (db.hash_password(password, n=self.scrypt_n),
                         ahora, ahora, fila["id"]))
                else:
                    conn.execute(
                        "UPDATE users SET failed_attempts=0, "
                        "locked_until=NULL, last_login_at=?, "
                        "updated_at=? WHERE id=?",
                        (ahora, ahora, fila["id"]))
                roles = db.roles_de_usuario(conn, fila["id"])
                permisos = db.permisos_de_usuario(conn, fila["id"])
                escribir = self._auditar(
                    conn, "accesos", "login", "ok",
                    "rol=%s rehash=%s" % (
                        "+".join(db.roles_ui(roles)) or "sin_rol",
                        "si" if necesita_rehash else "no"),
                    user_id=fila["id"], username=username)
                conn.commit()
                fila = db.fila_usuario(conn, username)
                usuario = db.usuario_publico(conn, fila)
                usuario["permisos"] = permisos
            finally:
                conn.close()
            escribir()
            if iniciar_sesion:
                sesion.iniciar(
                    usuario["username"], roles=usuario["roles"],
                    permisos=permisos, user_id=usuario["id"],
                    display_name=usuario["display_name"],
                    must_change_password=usuario["must_change_password"])
            return {"ok": True, "codigo": "ok", "mensaje": "",
                    "usuario": usuario,
                    "must_change_password":
                        usuario["must_change_password"],
                    "rehash_realizado": necesita_rehash,
                    "bloqueado_hasta": None}

    def cerrar_sesion(self):
        with self._lock:
            self._asegurar()
            anterior = sesion.cerrar()
            if anterior:
                self._auditar_suelto("accesos", "logout", "ok",
                                     username=anterior, nivel="info")
            return anterior


    # -- CRUD usuarios / roles ---------------------------------------------
    def _proteger_ultimo_fixer(self, conn, fila, accion):
        """Denegar (auditado) dejar la instalación sin FIXER."""
        roles = db.roles_de_usuario(conn, fila["id"])
        if "admin" not in roles:
            return
        total_admins = conn.execute(
            "SELECT COUNT(DISTINCT u.id) AS n FROM users u "
            "JOIN user_roles ur ON ur.user_id=u.id "
            "JOIN roles r ON r.id=ur.role_id WHERE r.key='admin'"
        ).fetchone()["n"]
        if (fila["is_active"] and db.contar_fixers_activos(conn) <= 1) \
                or total_admins <= 1:
            self._auditar_suelto(
                "roles", "ultimo_fixer_protegido", "denied",
                "accion=%s objetivo=%s" % (accion, fila["username"]),
                user_id=fila["id"], username=fila["username"])
            raise UltimoFixerProtegido(
                "No se puede %s al último FIXER de la instalación."
                % accion)

    def listar_usuarios(self, actor):
        with self._lock:
            self._asegurar()
            conn = self._conectar()
            try:
                self._exigir(conn, actor, "users.manage",
                             evento="listar_usuarios_denegado")
                filas = conn.execute(
                    "SELECT * FROM users ORDER BY username").fetchall()
                return [db.usuario_publico(conn, f, incluir_algo=True)
                        for f in filas]
            finally:
                conn.close()

    def obtener_usuario(self, actor, username):
        with self._lock:
            self._asegurar()
            conn = self._conectar()
            try:
                datos_actor = self._resolver_actor(conn, actor)
                fila = db.fila_usuario(conn, username)
                if fila is None:
                    raise UsuarioNoExiste("Ese usuario no existe.")
                if datos_actor["username"] != fila["username"] and \
                        datos_actor["permisos"].get("users.manage") \
                        != "total":
                    raise PermisoDenegado(db.texto_requiere("users.manage"))
                return db.usuario_publico(conn, fila, incluir_algo=True)
            finally:
                conn.close()

    def crear_usuario(self, actor, username, password,
                      roles=("operator",), display_name=None,
                      must_change_password=False):
        with self._lock:
            self._asegurar()
            username = _validar_username_nuevo(username)
            password = _validar_password(password, username)
            roles = db.normalizar_roles(roles) or ["operator"]
            conn = self._conectar()
            try:
                datos_actor = self._exigir(
                    conn, actor, "users.manage",
                    evento="crear_usuario_denegado")
                if "admin" in roles:
                    self._exigir(conn, actor, "roles.manage",
                                 evento="crear_usuario_denegado")
                if db.fila_usuario(conn, username) is not None:
                    raise UsuarioYaExiste("Ese usuario ya existe.")
                ahora = db._ahora_iso(self._ahora())
                cursor = conn.execute(
                    "INSERT INTO users(username, display_name, "
                    "password_hash, password_algo, is_active, "
                    "must_change_password, created_at, updated_at) "
                    "VALUES(?,?,?,'scrypt',1,?,?,?)",
                    (username, display_name or username,
                     db.hash_password(password, n=self.scrypt_n),
                     1 if must_change_password else 0, ahora, ahora))
                db.asignar_roles_db(conn, cursor.lastrowid, roles,
                                    granted_by=datos_actor["id"],
                                    momento=self._ahora())
                escribir = self._auditar(
                    conn, "roles", "usuario_creado", "ok",
                    "objetivo=%s rol=%s" % (
                        username, "+".join(db.roles_ui(roles))),
                    user_id=datos_actor["id"],
                    username=datos_actor["username"])
                conn.commit()
                usuario = db.usuario_publico(
                    conn, db.fila_usuario(conn, username))
            finally:
                conn.close()
            escribir()
            return usuario

    def crear_usuarios_prueba(self, actor=None):
        """primex=RUNNER, xentix=VIGÍA, cypherx=GHOST, sin tocar FIXER.

        Contraseñas temporales aleatorias fuertes, devueltas UNA vez
        en el resultado (solo para las cuentas creadas ahora) y con
        must_change_password=1. Si una cuenta ya existe no se
        sobrescribe nada —ni contraseña ni rol— y se reporta en
        ``existentes`` sin contraseña. Actor: sesión/actor con
        users.manage; sin sesión se acepta el llamador local (ver
        _resolver_actor), pero una sesión RUNNER/VIGÍA/GHOST es
        denegada y auditada. Requiere que ya exista un FIXER: las
        cuentas de prueba nunca nacen antes que el dueño ni como
        admin.
        """
        with self._lock:
            self._asegurar()
            conn = self._conectar()
            creados, existentes = [], []
            try:
                datos_actor = self._exigir(
                    conn, actor, "users.manage", permitir_local=True,
                    evento="crear_usuarios_prueba_denegado")
                if db.contar_fixers_activos(conn) == 0:
                    self._auditar_suelto(
                        "roles", "crear_usuarios_prueba_denegado",
                        "denied", "sin_fixer_activo",
                        user_id=datos_actor["id"],
                        username=datos_actor["username"])
                    raise PermisoDenegado(
                        "Primero debe existir el FIXER de la instalación.")
                ahora = db._ahora_iso(self._ahora())
                escritores = []
                for username, rol in USUARIOS_PRUEBA:
                    fila = db.fila_usuario(conn, username)
                    if fila is not None:
                        publico = db.usuario_publico(conn, fila)
                        existentes.append({
                            "username": username,
                            "roles": publico["roles"],
                            "rol_ui": publico["rol_ui"],
                            "rol_esperado_ui": db.rol_ui(rol),
                            "is_active": publico["is_active"],
                        })
                        continue
                    temporal = db.generar_password_temporal()
                    cursor = conn.execute(
                        "INSERT INTO users(username, display_name, "
                        "password_hash, password_algo, is_active, "
                        "must_change_password, created_at, updated_at) "
                        "VALUES(?,?,?,'scrypt',1,1,?,?)",
                        (username, username,
                         db.hash_password(temporal, n=self.scrypt_n),
                         ahora, ahora))
                    db.asignar_roles_db(conn, cursor.lastrowid, [rol],
                                        granted_by=datos_actor["id"],
                                        momento=self._ahora())
                    creados.append({
                        "username": username, "roles": [rol],
                        "rol_ui": db.rol_ui(rol),
                        "password_temporal": temporal,
                        "must_change_password": True,
                    })
                    escritores.append(self._auditar(
                        conn, "roles", "usuario_prueba_creado", "ok",
                        "objetivo=%s rol=%s must_change=1" % (
                            username, db.rol_ui(rol)),
                        user_id=datos_actor["id"],
                        username=datos_actor["username"]))
                escritores.append(self._auditar(
                    conn, "roles", "crear_usuarios_prueba", "ok",
                    "creados=%d existentes=%d actor_local=%s" % (
                        len(creados), len(existentes),
                        "si" if datos_actor["local"] else "no"),
                    user_id=datos_actor["id"],
                    username=datos_actor["username"]))
                conn.commit()
            finally:
                conn.close()
            for escribir in escritores:
                escribir()
            return {"creados": creados, "existentes": existentes}

    def eliminar_usuario(self, actor, username):
        """Borrado duro para la tarjeta; último FIXER y uno mismo, no.

        Se van roles, códigos de recuperación y nodos del usuario; la
        auditoría conserva el nombre (audit_events.username) con
        user_id a NULL. Para conservar historial, desactivar.
        """
        with self._lock:
            self._asegurar()
            conn = self._conectar()
            try:
                datos_actor = self._exigir(
                    conn, actor, "users.manage",
                    evento="eliminar_usuario_denegado")
                fila = db.fila_usuario(conn, username)
                if fila is None:
                    raise UsuarioNoExiste("Ese usuario no existe.")
                if fila["username"] == datos_actor["username"]:
                    self._auditar_suelto(
                        "roles", "eliminar_usuario_denegado", "denied",
                        "motivo=autoeliminacion",
                        user_id=datos_actor["id"],
                        username=datos_actor["username"])
                    raise PermisoDenegado(
                        "No puedes eliminar tu propia cuenta.")
                self._proteger_ultimo_fixer(conn, fila, "eliminar")
                publico = db.usuario_publico(conn, fila)
                conn.execute(
                    "DELETE FROM authorized_nodes WHERE user_id=? OR "
                    "username_key=?", (fila["id"], fila["username"]))
                conn.execute("DELETE FROM users WHERE id=?", (fila["id"],))
                escribir = self._auditar(
                    conn, "roles", "usuario_eliminado", "ok",
                    "objetivo=%s rol=%s" % (fila["username"],
                                            publico["rol_ui"]),
                    user_id=datos_actor["id"],
                    username=datos_actor["username"])
                conn.commit()
            finally:
                conn.close()
            escribir()
            return {"eliminado": publico["username"],
                    "roles": publico["roles"], "rol_ui": publico["rol_ui"]}

    def _cambiar_activo(self, actor, username, activo):
        with self._lock:
            self._asegurar()
            conn = self._conectar()
            try:
                datos_actor = self._exigir(
                    conn, actor, "users.manage",
                    evento="cambiar_activo_denegado")
                fila = db.fila_usuario(conn, username)
                if fila is None:
                    raise UsuarioNoExiste("Ese usuario no existe.")
                if not activo and fila["username"] == \
                        datos_actor["username"]:
                    raise PermisoDenegado(
                        "No puedes desactivar tu propia cuenta.")
                if not activo:
                    self._proteger_ultimo_fixer(conn, fila, "desactivar")
                conn.execute(
                    "UPDATE users SET is_active=?, updated_at=? WHERE id=?",
                    (1 if activo else 0, db._ahora_iso(self._ahora()),
                     fila["id"]))
                escribir = self._auditar(
                    conn, "roles",
                    "usuario_activado" if activo else "usuario_desactivado",
                    "ok", "objetivo=%s" % fila["username"],
                    user_id=datos_actor["id"],
                    username=datos_actor["username"])
                conn.commit()
                usuario = db.usuario_publico(
                    conn, db.fila_usuario(conn, username))
            finally:
                conn.close()
            escribir()
            return usuario

    def activar_usuario(self, actor, username):
        return self._cambiar_activo(actor, username, True)

    def desactivar_usuario(self, actor, username):
        return self._cambiar_activo(actor, username, False)

    def establecer_roles(self, actor, username, roles):
        """Sustituye roles (componibles) protegiendo al último FIXER."""
        with self._lock:
            self._asegurar()
            roles = db.normalizar_roles(roles)
            conn = self._conectar()
            try:
                datos_actor = self._exigir(
                    conn, actor, "roles.manage",
                    evento="establecer_roles_denegado")
                fila = db.fila_usuario(conn, username)
                if fila is None:
                    raise UsuarioNoExiste("Ese usuario no existe.")
                if "admin" not in roles:
                    self._proteger_ultimo_fixer(conn, fila,
                                                "quitar el rol FIXER a")
                if not roles:
                    raise ValidacionError(
                        "Un usuario necesita al menos un rol.")
                anteriores = db.roles_de_usuario(conn, fila["id"])
                db.asignar_roles_db(conn, fila["id"], roles,
                                    granted_by=datos_actor["id"],
                                    momento=self._ahora())
                if "admin" not in roles:
                    conn.execute(
                        "UPDATE recovery_codes SET revoked_at=? WHERE "
                        "user_id=? AND used_at IS NULL AND "
                        "revoked_at IS NULL",
                        (db._ahora_iso(self._ahora()), fila["id"]))
                escribir = self._auditar(
                    conn, "roles", "roles_actualizados", "ok",
                    "objetivo=%s antes=%s ahora=%s" % (
                        fila["username"],
                        "+".join(db.roles_ui(anteriores)) or "-",
                        "+".join(db.roles_ui(roles))),
                    user_id=datos_actor["id"],
                    username=datos_actor["username"])
                conn.commit()
                usuario = db.usuario_publico(
                    conn, db.fila_usuario(conn, username))
            finally:
                conn.close()
            escribir()
            return usuario

    def asignar_rol(self, actor, username, rol):
        conn = self._conectar()
        try:
            fila = db.fila_usuario(conn, username)
            if fila is None:
                raise UsuarioNoExiste("Ese usuario no existe.")
            actuales = db.roles_de_usuario(conn, fila["id"])
        finally:
            conn.close()
        return self.establecer_roles(actor, username, actuales + [rol])

    def quitar_rol(self, actor, username, rol):
        interno = db.normalizar_rol(rol)
        if interno is None:
            raise ValidacionError("Rol no reconocido: %s" % str(rol)[:40])
        conn = self._conectar()
        try:
            fila = db.fila_usuario(conn, username)
            if fila is None:
                raise UsuarioNoExiste("Ese usuario no existe.")
            actuales = [r for r in db.roles_de_usuario(conn, fila["id"])
                        if r != interno]
        finally:
            conn.close()
        return self.establecer_roles(actor, username, actuales)


    # -- contraseñas y recuperación -----------------------------------------
    def cambiar_password(self, username, password_actual, password_nueva):
        """Cambio propio probando la actual (legacy incluido)."""
        with self._lock:
            self._asegurar()
            username = db.normalizar_username(username)
            password_nueva = _validar_password(password_nueva, username)
            conn = self._conectar()
            try:
                fila = db.fila_usuario(conn, username)
                ok = False
                if fila is not None and fila["is_active"]:
                    ok, _ = db.verificar_password(
                        password_actual or "", fila["password_hash"],
                        fila["password_algo"], fila["password_salt"],
                        n_minimo=self.scrypt_n)
                if not ok:
                    escribir = self._auditar(
                        conn, "accesos", "cambio_password", "denied",
                        "credencial_actual_invalida",
                        user_id=fila["id"] if fila else None,
                        username=username, nivel="warn")
                    conn.commit()
                    escribir()
                    raise PermisoDenegado(MENSAJE_LOGIN_FALLO)
                conn.execute(
                    "UPDATE users SET password_hash=?, "
                    "password_algo='scrypt', password_salt=NULL, "
                    "must_change_password=0, failed_attempts=0, "
                    "locked_until=NULL, updated_at=? WHERE id=?",
                    (db.hash_password(password_nueva, n=self.scrypt_n),
                     db._ahora_iso(self._ahora()), fila["id"]))
                escribir = self._auditar(
                    conn, "roles", "password_cambiada", "ok",
                    "objetivo=%s" % username, user_id=fila["id"],
                    username=username)
                conn.commit()
            finally:
                conn.close()
            escribir()
            if sesion.usuario() == username:
                sesion.iniciar(username, roles=sesion.roles(),
                               permisos=sesion.permisos(),
                               user_id=sesion.user_id(),
                               display_name=sesion.display_name(),
                               must_change_password=False)
            return {"username": username, "must_change_password": False}

    def restablecer_password(self, actor, username, password_nueva,
                             must_change_password=True):
        with self._lock:
            self._asegurar()
            username = db.normalizar_username(username)
            password_nueva = _validar_password(password_nueva, username)
            conn = self._conectar()
            try:
                datos_actor = self._exigir(
                    conn, actor, "users.manage",
                    evento="restablecer_password_denegado")
                fila = db.fila_usuario(conn, username)
                if fila is None:
                    raise UsuarioNoExiste("Ese usuario no existe.")
                conn.execute(
                    "UPDATE users SET password_hash=?, "
                    "password_algo='scrypt', password_salt=NULL, "
                    "must_change_password=?, failed_attempts=0, "
                    "locked_until=NULL, updated_at=? WHERE id=?",
                    (db.hash_password(password_nueva, n=self.scrypt_n),
                     1 if must_change_password else 0,
                     db._ahora_iso(self._ahora()), fila["id"]))
                escribir = self._auditar(
                    conn, "roles", "password_restablecida", "ok",
                    "objetivo=%s must_change=%s" % (
                        username, "1" if must_change_password else "0"),
                    user_id=datos_actor["id"],
                    username=datos_actor["username"])
                conn.commit()
            finally:
                conn.close()
            escribir()
            return {"username": username,
                    "must_change_password": bool(must_change_password)}

    def generar_codigo_recuperacion(self, actor, username):
        """Nuevo código para un FIXER (revoca el anterior). Una sola vez."""
        with self._lock:
            self._asegurar()
            conn = self._conectar()
            try:
                datos_actor = self._exigir(
                    conn, actor, "users.manage",
                    evento="generar_codigo_denegado")
                fila = db.fila_usuario(conn, username)
                if fila is None:
                    raise UsuarioNoExiste("Ese usuario no existe.")
                if "admin" not in db.roles_de_usuario(conn, fila["id"]):
                    raise PermisoDenegado(
                        "El código de recuperación es solo para FIXER.")
                codigo = db.generar_codigo_recuperacion()
                ahora = db._ahora_iso(self._ahora())
                conn.execute(
                    "UPDATE recovery_codes SET revoked_at=? WHERE "
                    "user_id=? AND used_at IS NULL AND revoked_at IS NULL",
                    (ahora, fila["id"]))
                conn.execute(
                    "INSERT INTO recovery_codes(user_id, code_hash, "
                    "created_at) VALUES(?,?,?)",
                    (fila["id"], db.hash_codigo(codigo, n=self.scrypt_n),
                     ahora))
                escribir = self._auditar(
                    conn, "roles", "codigo_recuperacion_generado", "ok",
                    "objetivo=%s" % fila["username"],
                    user_id=datos_actor["id"],
                    username=datos_actor["username"])
                conn.commit()
            finally:
                conn.close()
            escribir()
            return {"username": fila["username"],
                    "codigo_recuperacion": codigo}

    def usar_codigo_recuperacion(self, username, codigo, password_nueva):
        """Restablece la contraseña del FIXER desde el login, sin correo.

        Código de un solo uso, guardado solo como hash; los fallos
        cuentan para el mismo lockout que el login. Al usarlo se
        desbloquea la cuenta y se fuerza must_change_password.
        """
        with self._lock:
            self._asegurar()
            username = db.normalizar_username(username)
            password_nueva = _validar_password(password_nueva, username)
            conn = self._conectar()
            try:
                fila = db.fila_usuario(conn, username)
                registro = None
                if fila is not None:
                    registro = conn.execute(
                        "SELECT * FROM recovery_codes WHERE user_id=? "
                        "AND used_at IS NULL AND revoked_at IS NULL "
                        "ORDER BY id DESC LIMIT 1", (fila["id"],)).fetchone()
                es_fixer = fila is not None and "admin" in \
                    db.roles_de_usuario(conn, fila["id"])
                bloqueado = False
                if fila is not None and fila["locked_until"]:
                    hasta = datetime.fromisoformat(fila["locked_until"])
                    if hasta.tzinfo is None:
                        hasta = hasta.replace(tzinfo=timezone.utc)
                    bloqueado = hasta > self._ahora()
                ok = bool(fila is not None and fila["is_active"]
                          and es_fixer and registro is not None
                          and not bloqueado
                          and db.verificar_codigo(codigo,
                                                  registro["code_hash"]))
                if not ok:
                    if fila is not None and not bloqueado:
                        self._fallo_login(conn, fila, username,
                                          "recuperacion_invalida")
                    else:
                        escribir = self._auditar(
                            conn, "accesos", "recuperacion", "denied",
                            "codigo_invalido_o_bloqueado",
                            user_id=fila["id"] if fila else None,
                            username=username, nivel="warn")
                        conn.commit()
                        escribir()
                    raise PermisoDenegado(
                        "Código de recuperación no válido.")
                ahora = db._ahora_iso(self._ahora())
                conn.execute(
                    "UPDATE recovery_codes SET used_at=? WHERE id=?",
                    (ahora, registro["id"]))
                conn.execute(
                    "UPDATE users SET password_hash=?, "
                    "password_algo='scrypt', password_salt=NULL, "
                    "must_change_password=1, failed_attempts=0, "
                    "locked_until=NULL, updated_at=? WHERE id=?",
                    (db.hash_password(password_nueva, n=self.scrypt_n),
                     ahora, fila["id"]))
                escribir = self._auditar(
                    conn, "accesos", "recuperacion", "ok",
                    "password_restablecida must_change=1",
                    user_id=fila["id"], username=username)
                conn.commit()
            finally:
                conn.close()
            escribir()
            return {"username": username, "must_change_password": True}

    # -- auditoría y nodos ----------------------------------------------------
    def listar_auditoria(self, actor, limite=100, categoria=None,
                         username=None):
        """audit.view total (FIXER) ve todo; alcance propio, solo lo suyo."""
        with self._lock:
            self._asegurar()
            conn = self._conectar()
            try:
                datos_actor = self._resolver_actor(conn, actor)
                alcance = datos_actor["permisos"].get("audit.view")
                if alcance is None:
                    raise PermisoDenegado(db.texto_requiere("audit.view"))
                if alcance != "total":
                    username = datos_actor["username"]
                consulta = ("SELECT ts, username, category, event, "
                            "result, detail FROM audit_events WHERE 1=1")
                parametros = []
                if categoria:
                    consulta += " AND category=?"
                    parametros.append(categoria)
                if username:
                    consulta += " AND username=? COLLATE NOCASE"
                    parametros.append(db.normalizar_username(username))
                consulta += " ORDER BY id DESC LIMIT ?"
                parametros.append(max(1, min(int(limite), 1000)))
                return [dict(f) for f in conn.execute(consulta, parametros)]
            finally:
                conn.close()

    def listar_nodos_autorizados(self, actor):
        with self._lock:
            self._asegurar()
            conn = self._conectar()
            try:
                datos_actor = self._resolver_actor(conn, actor)
                if datos_actor["permisos"].get("users.manage") != "total" \
                        and datos_actor["permisos"].get(
                            "hardware.detail") != "total":
                    raise PermisoDenegado(
                        db.texto_requiere("hardware.detail"))
                filas = conn.execute(
                    "SELECT node, username_key, source, created_at FROM "
                    "authorized_nodes ORDER BY username_key, node") \
                    .fetchall()
                return [{"node": f["node"],
                         "username": f["username_key"] or None,
                         "source": f["source"],
                         "created_at": f["created_at"]} for f in filas]
            finally:
                conn.close()

    def autorizar_nodo(self, actor, node, username=None):
        with self._lock:
            self._asegurar()
            conn = self._conectar()
            try:
                datos_actor = self._exigir(
                    conn, actor, "users.manage",
                    evento="autorizar_nodo_denegado")
                creado = db.insertar_nodo(
                    conn, node, username=username, source="manual",
                    momento=self._ahora())
                escribir = self._auditar(
                    conn, "roles", "nodo_autorizado",
                    "ok" if creado else "duplicado",
                    "nodo=%s objetivo=%s" % (
                        db.redactar(node)[:80], username or "global"),
                    user_id=datos_actor["id"],
                    username=datos_actor["username"])
                conn.commit()
            finally:
                conn.close()
            escribir()
            return {"node": str(node).strip(),
                    "username": db.normalizar_username(username)
                    if username else None, "creado": creado}

    def revocar_nodo(self, actor, node, username=None):
        with self._lock:
            self._asegurar()
            conn = self._conectar()
            try:
                datos_actor = self._exigir(
                    conn, actor, "users.manage",
                    evento="revocar_nodo_denegado")
                cursor = conn.execute(
                    "DELETE FROM authorized_nodes WHERE node=? AND "
                    "username_key=?",
                    (str(node).strip(),
                     db.normalizar_username(username) if username else ""))
                escribir = self._auditar(
                    conn, "roles", "nodo_revocado", "ok",
                    "nodo=%s objetivo=%s" % (
                        db.redactar(node)[:80], username or "global"),
                    user_id=datos_actor["id"],
                    username=datos_actor["username"])
                conn.commit()
                borrados = cursor.rowcount
            finally:
                conn.close()
            escribir()
            return {"node": str(node).strip(), "revocado": borrados > 0}


# ---------------------------------------------------------------------------
# Funciones de módulo para login/UI (una instancia por llamada)
# ---------------------------------------------------------------------------

def _manager(raiz=None):
    return AuthManager(raiz=raiz)


def inicializar(raiz=None):
    return _manager(raiz).inicializar()


def necesita_crear_fixer(raiz=None):
    return _manager(raiz).necesita_crear_fixer()


def crear_primer_fixer(username, password, display_name=None, raiz=None):
    return _manager(raiz).crear_primer_fixer(username, password,
                                             display_name)


def autenticar(username, password, raiz=None, iniciar_sesion=True):
    return _manager(raiz).autenticar(username, password,
                                     iniciar_sesion=iniciar_sesion)


def cerrar_sesion(raiz=None):
    return _manager(raiz).cerrar_sesion()


def listar_usuarios(actor, raiz=None):
    return _manager(raiz).listar_usuarios(actor)


def crear_usuario(actor, username, password, roles=("operator",),
                  display_name=None, must_change_password=False, raiz=None):
    return _manager(raiz).crear_usuario(
        actor, username, password, roles=roles,
        display_name=display_name,
        must_change_password=must_change_password)


def crear_usuarios_prueba(actor=None, raiz=None):
    """primex/xentix/cypherx con temporales de un solo vistazo."""
    return _manager(raiz).crear_usuarios_prueba(actor=actor)


def eliminar_usuario(actor, username, raiz=None):
    return _manager(raiz).eliminar_usuario(actor, username)


def activar_usuario(actor, username, raiz=None):
    return _manager(raiz).activar_usuario(actor, username)


def desactivar_usuario(actor, username, raiz=None):
    return _manager(raiz).desactivar_usuario(actor, username)


def establecer_roles(actor, username, roles, raiz=None):
    return _manager(raiz).establecer_roles(actor, username, roles)


def asignar_rol(actor, username, rol, raiz=None):
    return _manager(raiz).asignar_rol(actor, username, rol)


def quitar_rol(actor, username, rol, raiz=None):
    return _manager(raiz).quitar_rol(actor, username, rol)


def cambiar_password(username, password_actual, password_nueva, raiz=None):
    return _manager(raiz).cambiar_password(username, password_actual,
                                           password_nueva)


def restablecer_password(actor, username, password_nueva,
                         must_change_password=True, raiz=None):
    return _manager(raiz).restablecer_password(
        actor, username, password_nueva,
        must_change_password=must_change_password)


def generar_codigo_recuperacion(actor, username, raiz=None):
    return _manager(raiz).generar_codigo_recuperacion(actor, username)


def usar_codigo_recuperacion(username, codigo, password_nueva, raiz=None):
    return _manager(raiz).usar_codigo_recuperacion(
        username, codigo, password_nueva)


def listar_auditoria(actor, limite=100, categoria=None, username=None,
                     raiz=None):
    return _manager(raiz).listar_auditoria(
        actor, limite=limite, categoria=categoria, username=username)


def catalogo_roles():
    return db.catalogo_roles()


def catalogo_permisos():
    return db.catalogo_permisos()
