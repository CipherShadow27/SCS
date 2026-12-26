"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     cpx_kernel_scs.py
@Description:    Núcleo criptográfico militar de 
CypherX con telemetría de XentinelX.
============================================================
"""

import hashlib
import hmac
import logging
import os
import platform
import time
import pyotp
import qrcode
from PIL import Image, ImageDraw
import customtkinter as ctk


class CypherKernel:
    def __init__(self, xentinel_log="xentinel_audit.log", cerberus_lock="cerberus.lock"):
        self.xentinel_log = xentinel_log
        self.cerberus_lock = cerberus_lock
        self.fauces_max_intentos = 3
        self.cuarentena_segundos = 30
        self.intentos_hostiles = 0
        self.iteraciones_pbkdf2 = 310000

        # Inicializar registro táctico de XentinelX
        self.xentinel = logging.getLogger("XentinelWatcher")
        self.xentinel.setLevel(logging.INFO)
        if not self.xentinel.handlers:
            handler = logging.FileHandler(self.xentinel_log, encoding="utf-8")
            formatter = logging.Formatter(
                "[%(asctime)s] [XENTINEL//%(levelname)s] %(message)s", datefmt="%H:%M:%S"
            )
            handler.setFormatter(formatter)
            self.xentinel.addHandler(handler)

        # Credenciales desde variables de entorno (BigShadow Labs)
        self.bsl_salt = os.getenv("BSL_SALT", "Cerberus_TrinityOX_2026").encode("utf-8")
        self.operador_autorizado = os.getenv("BSL_OPERADOR", "root")
        self.hash_clave_maestra = os.getenv("BSL_CLAVE_HASH", self._forjar_hash("toor"))

        # Segunda cabeza de Cerberus: TOTP Offline
        self.totp_semilla = os.getenv("BSL_TOTP_SEED", "JBSWY3DPEHPK3PXP")
        self.totp_motor = pyotp.TOTP(self.totp_semilla)

        # Tercera cabeza: Llaves de anulación Fixer / One-Time Codes
        raw_fixer = os.getenv("BSL_FIXER_CODES", "FXR-8841-ALPHA,FXR-9920-BRAVO,FXR-4410-GAMMA")
        self.hashes_fixer = [self._forjar_hash(c.strip()) for c in raw_fixer.split(",") if c.strip()]

    def _forjar_hash(self, secreto: str) -> str:
        dk = hashlib.pbkdf2_hmac("sha256", secreto.encode("utf-8"), self.bsl_salt, self.iteraciones_pbkdf2)
        return dk.hex()

    def _verificar_tiempo_constante(self, entrada_plana: str, hash_objetivo: str) -> bool:
        hash_calculado = self._forjar_hash(entrada_plana)
        coincide = hmac.compare_digest(hash_calculado, hash_objetivo)
        del entrada_plana, hash_calculado
        return coincide

    def generar_qr_vinculacion(self) -> Image.Image:
        uri = self.totp_motor.provisioning_uri(
            name=self.operador_autorizado, issuer_name="BigShadowLabs_TrinityOX"
        )
        qr = qrcode.QRCode(box_size=6, border=2)
        qr.add_data(uri)
        qr.make(fit=True)
        return qr.make_image(fill_color="#00f0ff", back_color="#090a0f").convert("RGB")

    def _activar_sello_cuarentena(self, hasta_timestamp: float):
        with open(self.cerberus_lock, "w") as f:
            f.write(str(hasta_timestamp))

    def _levantar_cuarentena(self):
        self.intentos_hostiles = 0
        if os.path.exists(self.cerberus_lock):
            os.remove(self.cerberus_lock)

    def consultar_cuarentena(self) -> int:
        if not os.path.exists(self.cerberus_lock):
            return 0
        try:
            with open(self.cerberus_lock, "r") as f:
                limite = float(f.read().strip())
            restante = int(limite - time.time())
            if restante <= 0:
                self._levantar_cuarentena()
                return 0
            return restante
        except ValueError:
            return 0

    def validar_tres_cabezas(self, operador: str, clave: str, codigo_2fa: str) -> dict:
        """Evalúa las 3 cabezas de Cerberus: Identidad + Clave PBKDF2 + Token TOTP."""
        en_cuarentena = self.consultar_cuarentena()
        if en_cuarentena > 0:
            self.xentinel.warning(f"SONDEO DURANTE PERÍMETRO SELLADO | Objetivo: '{operador}'")
            return {"estado": "SELLADO", "segundos": en_cuarentena}

        cabeza_1_id = hmac.compare_digest(operador, self.operador_autorizado)
        cabeza_2_clave = self._verificar_tiempo_constante(clave, self.hash_clave_maestra)
        cabeza_3_totp = self.totp_motor.verify(codigo_2fa.strip(), valid_window=1)
        del clave

        if cabeza_1_id and cabeza_2_clave and cabeza_3_totp:
            self._levantar_cuarentena()
            nodo = platform.node()
            self.xentinel.info(f"PERÍMETRO ABIERTO // ACCESO CONCEDIDO | Operador: '{operador}' | Nodo: {nodo}")
            return {"estado": "CONCEDIDO"}

        # Análisis de vector de ataque para XentinelX
        if cabeza_1_id and cabeza_2_clave and not cabeza_3_totp:
            vector = "POSIBLE_SUPLANTACION_SIN_2FA"
        elif cabeza_1_id and not cabeza_2_clave:
            vector = "FUERZA_BRUTA_SOBRE_OPERADOR"
        else:
            vector = "INGENIERIA_SOCIAL_O_RECONOCIMIENTO"

        self.intentos_hostiles += 1
        restantes = self.fauces_max_intentos - self.intentos_hostiles

        if restantes <= 0:
            self._activar_sello_cuarentena(time.time() + self.cuarentena_segundos)
            self.xentinel.critical(
                f"CYPHERX: CONTRAMEDIDA ACTIVA ({self.cuarentena_segundos}s) | Vector: {vector} | Alias: '{operador}'"
            )
            return {"estado": "SELLADO", "segundos": self.cuarentena_segundos}
        else:
            self.xentinel.warning(
                f"ANOMALÍA DETECTADA [{vector}] | Alias: '{operador}' | Oportunidades: {restantes}"
            )
            return {"estado": "DENEGADO", "restantes": restantes}

    def protocolo_fixer_override(self, codigo_fixer: str, nueva_clave: str) -> bool:
        """Anulación de emergencia Fixer mediante código de respaldo de un solo uso."""
        if len(nueva_clave) < 6:
            self.xentinel.warning("FIXER_OVERRIDE ABORTADO | Entropía de nueva clave insuficiente")
            return False

        codigo_limpio = codigo_fixer.strip()
        for idx, hash_guardado in enumerate(self.hashes_fixer):
            if self._verificar_tiempo_constante(codigo_limpio, hash_guardado):
                self.hashes_fixer.pop(idx)  # Quema el código inmediatamente
                self.hash_clave_maestra = self._forjar_hash(nueva_clave)
                self._levantar_cuarentena()
                del nueva_clave, codigo_limpio
                self.xentinel.critical(
                    f"FIXER_OVERRIDE EJECUTADO | Clave rotada en RAM | Códigos restantes: {len(self.hashes_fixer)}"
                )
                return True

        self.xentinel.error("INTENTO DE INTRUSIÓN EN FIXER_OVERRIDE | Código inválido o quemado")
        return False
"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     cpx_kernel_scs.py
@Description: Núcleo criptográfico militar de CypherX con 
telemetría de XentinelX.
============================================================
"""

import hashlib
import hmac
import json
import logging
import os
import platform
import time
import pyotp
import qrcode
from PIL import Image
from pathlib import Path

class CypherKernel:
    """Núcleo criptográfico militar de CypherX con telemetría de XentinelX."""

    def __init__(
        self,
        xentinel_log: str = "logs/xentinel_audit.log",
        cerberus_lock: str = "data/cerberus.lock"
    ):
        # Crear automáticamente las carpetas si no existen en el entorno
        os.makedirs(os.path.dirname(xentinel_log), exist_ok=True)
        os.makedirs(os.path.dirname(cerberus_lock), exist_ok=True)

        self.xentinel_log = xentinel_log
        self.cerberus_lock = cerberus_lock
        self.fauces_max_intentos = 3
        self.cuarentena_segundos = 30
        self.intentos_hostiles = 0
        self.iteraciones_pbkdf2 = 310000

        # Inicializar registro táctico de XentinelX dentro de logs/
        self.xentinel = logging.getLogger("XentinelWatcher")
        self.xentinel.setLevel(logging.INFO)
        if not self.xentinel.handlers:
            handler = logging.FileHandler(self.xentinel_log, encoding="utf-8")
            formatter = logging.Formatter(
                "[%(asctime)s] [XENTINEL//%(levelname)s] %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
            )
            handler.setFormatter(formatter)
            self.xentinel.addHandler(handler)

        # Salt y carga de credenciales (Variables BSL_* o tu JSON local existente)
        self.bsl_salt = os.getenv("BSL_SALT", "Cerberus_TrinityOX_2026").encode("utf-8")
        self.operador_autorizado, self.hash_clave_maestra, self.es_hash_legado = self._cargar_credenciales_existentes()

        # Segunda cabeza de Cerberus: TOTP Offline
        self.totp_semilla = os.getenv("BSL_TOTP_SEED", "JBSWY3DPEHPK3PXP")
        self.totp_motor = pyotp.TOTP(self.totp_semilla)

        # Tercera cabeza: Llaves de anulación Fixer / One-Time Codes
        raw_fixer = os.getenv("BSL_FIXER_CODES", "FXR-8841-ALPHA,FXR-9920-BRAVO,FXR-4410-GAMMA")
        self.hashes_fixer = [self._forjar_hash(c.strip()) for c in raw_fixer.split(",") if c.strip()]

# Dentro de _cargar_credenciales_existentes(self) en core/ia/cpx_kernel_scs.py:
    def _cargar_credenciales_existentes(self) -> tuple[str, str, bool]:
        if os.getenv("BSL_OPERADOR") and os.getenv("BSL_CLAVE_HASH"):
            return os.getenv("BSL_OPERADOR"), os.getenv("BSL_CLAVE_HASH"), False

        # Raíz del proyecto SCS/ (sube 2 niveles desde core/ia/cpx_kernel_scs.py)
        raiz_scs = Path(__file__).resolve().parents[2]
        carpeta_locales = raiz_scs / "locales"

        # Escanea automáticamente cualquier .json dentro de SCS/locales/
    def _cargar_credenciales_existentes(self) -> tuple[str, str, bool]:
        if os.getenv("BSL_OPERADOR") and os.getenv("BSL_CLAVE_HASH"):
            return os.getenv("BSL_OPERADOR"), os.getenv("BSL_CLAVE_HASH"), False

        raiz_scs = Path(__file__).resolve().parents[2]
        carpeta_db = raiz_scs / "db"

        # 1. Buscar en las bases de datos SQLite de SCS/db/
        for nombre_db in ("users.db", "scs.db", "bigshadow.db"):
            ruta_db = carpeta_db / nombre_db
            if ruta_db.exists():
                try:
                    conn = sqlite3.connect(str(ruta_db))
                    cursor = conn.cursor()
                    # Obtener tablas existentes
                    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                    tablas = [t[0] for t in cursor.fetchall()]

                    for tabla in tablas:
                        cursor.execute(f"PRAGMA table_info({tabla});")
                        cols = [c[1].lower() for c in cursor.fetchall()]
                        col_user = next((c for c in cols if c in ("username", "user", "usuario", "operador", "alias")), None)
                        col_pass = next((c for c in cols if c in ("password_hash", "password", "hash", "clave", "passwd")), None)

                        if col_user and col_pass:
                            cursor.execute(f"SELECT {col_user}, {col_pass} FROM {tabla} LIMIT 1;")
                            fila = cursor.fetchone()
                            if fila and fila[0] and fila[1]:
                                conn.close()
                                self.xentinel.info(f"CREDENCIALES CARGADAS DESDE SQLITE: {nombre_db} -> {tabla}")
                                return str(fila[0]), str(fila[1]), True
                    conn.close()
                except Exception as e:
                    self.xentinel.error(f"ERROR LEYENDO {nombre_db}: {e}")

        # 2. Respaldo: leer data/users.json.migrado si aún contiene los datos
        ruta_migrado = raiz_scs / "data" / "users.json.migrado"
        if ruta_migrado.exists():
            try:
                with open(ruta_migrado, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list) and data:
                    data = data[0]
                user = data.get("username") or data.get("user") or data.get("usuario")
                pwd_hash = data.get("password_hash") or data.get("password") or data.get("hash")
                if user and pwd_hash:
                    self.xentinel.info("CREDENCIALES CARGADAS DESDE users.json.migrado")
                    return user, pwd_hash, True
            except Exception:
                pass

        return "root", self._forjar_hash("toor"), False


    def _forjar_hash(self, secreto: str) -> str:
        dk = hashlib.pbkdf2_hmac("sha256", secreto.encode("utf-8"), self.bsl_salt, self.iteraciones_pbkdf2)
        return dk.hex()

    def _verificar_tiempo_constante(self, entrada_plana: str, hash_objetivo: str) -> bool:
        if getattr(self, "es_hash_legado", False):
            # Soporta SHA-256 hex (64 caracteres) o texto plano de tu archivo local
            if len(hash_objetivo) == 64:
                hash_calc = hashlib.sha256(entrada_plana.encode("utf-8")).hexdigest()
                coincide = hmac.compare_digest(hash_calc, hash_objetivo)
            else:
                coincide = hmac.compare_digest(entrada_plana, hash_objetivo)
            del entrada_plana
            return coincide

        hash_calculado = self._forjar_hash(entrada_plana)
        coincide = hmac.compare_digest(hash_calculado, hash_objetivo)
        del entrada_plana, hash_calculado
        return coincide

    def _verificar_tiempo_constante(self, entrada_plana: str, hash_objetivo: str) -> bool:
        if getattr(self, "es_hash_legado", False):
            # Si tu BD antigua usaba SHA-256 simple (64 chars hex) o texto plano:
            if len(hash_objetivo) == 64:
                hash_calc = hashlib.sha256(entrada_plana.encode("utf-8")).hexdigest()
            return hmac.compare_digest(hash_calc, hash_objetivo)
        return hmac.compare_digest(entrada_plana, hash_objetivo)

    def generar_qr_vinculacion(self) -> Image.Image:
        uri = self.totp_motor.provisioning_uri(
            name=self.operador_autorizado, issuer_name="BigShadowLabs_TrinityOX"
        )
        qr = qrcode.QRCode(box_size=6, border=2)
        qr.add_data(uri)
        qr.make(fit=True)
        return qr.make_image(fill_color="#00f0ff", back_color="#090a0f").convert("RGB")

    def _activar_sello_cuarentena(self, hasta_timestamp: float):
        with open(self.cerberus_lock, "w") as f:
            f.write(str(hasta_timestamp))

    def _levantar_cuarentena(self):
        self.intentos_hostiles = 0
        if os.path.exists(self.cerberus_lock):
            os.remove(self.cerberus_lock)

    def consultar_cuarentena(self) -> int:
        if not os.path.exists(self.cerberus_lock):
            return 0
        try:
            with open(self.cerberus_lock, "r") as f:
                limite = float(f.read().strip())
            restante = int(limite - time.time())
            if restante <= 0:
                self._levantar_cuarentena()
                return 0
            return restante
        except ValueError:
            return 0

    def validar_tres_cabezas(self, operador: str, clave: str, codigo_2fa: str) -> dict:
        """Evalúa las 3 cabezas de Cerberus: Identidad + Clave PBKDF2 + Token TOTP."""
        en_cuarentena = self.consultar_cuarentena()
        if en_cuarentena > 0:
            self.xentinel.warning(f"SONDEO DURANTE PERÍMETRO SELLADO | Objetivo: '{operador}'")
            return {"estado": "SELLADO", "segundos": en_cuarentena}

        cabeza_1_id = hmac.compare_digest(operador, self.operador_autorizado)
        cabeza_2_clave = self._verificar_tiempo_constante(clave, self.hash_clave_maestra)
        cabeza_3_totp = self.totp_motor.verify(codigo_2fa.strip(), valid_window=1)
        del clave

        if cabeza_1_id and cabeza_2_clave and cabeza_3_totp:
            self._levantar_cuarentena()
            nodo = platform.node()
            self.xentinel.info(f"PERÍMETRO ABIERTO // ACCESO CONCEDIDO | Operador: '{operador}' | Nodo: {nodo}")
            return {"estado": "CONCEDIDO"}

        # Análisis de vector de ataque para XentinelX
        if cabeza_1_id and cabeza_2_clave and not cabeza_3_totp:
            vector = "POSIBLE_SUPLANTACION_SIN_2FA"
        elif cabeza_1_id and not cabeza_2_clave:
            vector = "FUERZA_BRUTA_SOBRE_OPERADOR"
        else:
            vector = "INGENIERIA_SOCIAL_O_RECONOCIMIENTO"

        self.intentos_hostiles += 1
        restantes = self.fauces_max_intentos - self.intentos_hostiles

        if restantes <= 0:
            self._activar_sello_cuarentena(time.time() + self.cuarentena_segundos)
            self.xentinel.critical(
                f"CYPHERX: CONTRAMEDIDA ACTIVA ({self.cuarentena_segundos}s) | Vector: {vector} | Alias: '{operador}'"
            )
            return {"estado": "SELLADO", "segundos": self.cuarentena_segundos}
        else:
            self.xentinel.warning(
                f"ANOMALÍA DETECTADA [{vector}] | Alias: '{operador}' | Oportunidades: {restantes}"
            )
            return {"estado": "DENEGADO", "restantes": restantes}

    def protocolo_fixer_override(self, codigo_fixer: str, nueva_clave: str) -> bool:
        """Anulación de emergencia Fixer mediante código de respaldo de un solo uso."""
        if len(nueva_clave) < 6:
            self.xentinel.warning("FIXER_OVERRIDE ABORTADO | Entropía de nueva clave insuficiente")
            return False

        codigo_limpio = codigo_fixer.strip()
        for idx, hash_guardado in enumerate(self.hashes_fixer):
            if self._verificar_tiempo_constante(codigo_limpio, hash_guardado):
                self.hashes_fixer.pop(idx)  # Quema el código inmediatamente
                self.hash_clave_maestra = self._forjar_hash(nueva_clave)
                self._levantar_cuarentena()
                del nueva_clave, codigo_limpio
                self.xentinel.critical(
                    f"FIXER_OVERRIDE EJECUTADO | Clave rotada en RAM | Códigos restantes: {len(self.hashes_fixer)}"
                )
                return True

        self.xentinel.error("INTENTO DE INTRUSIÓN EN FIXER_OVERRIDE | Código inválido o quemado")
        return False
